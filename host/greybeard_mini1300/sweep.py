"""One bounded sweep transaction over any transport.

ver -> fq -> sw -> frx, each gated on its reply; `frx` is sent once and never
retried; records are collected until the expected count and a trailing `OK`,
or until the deadline. Mirrors the AA-30 tool's rules: RF state is UNKNOWN
once `frx` has been sent, a timeout or close never proves RF off, and old and
new sweeps are never joined.
"""

from dataclasses import dataclass, field

from .decoder import DecodeError, LineDecoder
from .records import RecordError, parse_record
from .transport import TransportError

RF_NOTICE = ("RF state UNKNOWN after frx: completion, timeout, `off` or port close does not "
             "prove RF off. Remove the analyzer's power to stop RF.")


@dataclass
class SweepResult:
    status: str = "NOT_RUN"           # COMPLETE, PARTIAL, FAILED, NOT_RUN
    reason: str = ""
    detail: str = ""
    ver: str = None
    frx_sent: bool = False
    records: list = field(default_factory=list)
    expected_count: int = 0
    post_sweep_off: str = None


def _await_line(transport, clock, decoder, deadline, poll_s):
    while clock.now() <= deadline:
        lines = decoder.feed(transport.read())
        if lines:
            return lines
        clock.wait(poll_s)
    return None


def run_sweep(transport, clock, request, *, terminator="CR", expected_ver_prefix=None,
              reply_timeout_s=2.0, sweep_timeout_s=60.0, poll_s=0.01, off_after_sweep=False):
    res = SweepResult(expected_count=request.expected_count)
    dec = LineDecoder(terminator=terminator)
    try:
        transport.open()
        transport.write(b"ver\r\n")
        lines = _await_line(transport, clock, dec, clock.now() + reply_timeout_s, poll_s)
        if not lines:
            res.status, res.reason = "FAILED", "NO_VER"
            return res
        res.ver = lines[0]
        if expected_ver_prefix and not res.ver.startswith(expected_ver_prefix):
            res.status, res.reason, res.detail = "FAILED", "UNKNOWN_DEVICE", res.ver
            return res
        fq, sw, frx = request.commands()
        for cmd in (fq, sw):
            transport.write(cmd)
            lines = _await_line(transport, clock, dec, clock.now() + reply_timeout_s, poll_s)
            if lines != ["OK"]:
                res.status, res.reason = "FAILED", "NO_ACK"
                res.detail = f"{cmd!r} got {lines!r}"
                return res
        transport.write(frx)
        res.frx_sent = True
        deadline = clock.now() + sweep_timeout_s
        got_ok = False
        while clock.now() <= deadline and not got_ok:
            for line in dec.feed(transport.read()):
                if line == "OK" and len(res.records) == res.expected_count:
                    got_ok = True
                    break
                if line in ("OK", "ERROR"):
                    res.status, res.reason = "PARTIAL", "EARLY_END"
                    res.detail = f"{line} after {len(res.records)} records"
                    return res
                if len(res.records) >= res.expected_count:
                    res.status, res.reason = "PARTIAL", "EXTRA_RECORD"
                    return res
                res.records.append(parse_record(line))
            if not got_ok:
                clock.wait(poll_s)
        if not got_ok:
            res.status, res.reason = "PARTIAL", "TIMEOUT"
            return res
        res.status, res.reason = "COMPLETE", "OK"
        if off_after_sweep:
            transport.write(b"off\r\n")
            lines = _await_line(transport, clock, dec, clock.now() + reply_timeout_s, poll_s)
            res.post_sweep_off = lines[0] if lines else "NO_REPLY"
        return res
    except RecordError as e:
        res.status, res.reason, res.detail = "PARTIAL", e.reason, e.detail
        return res
    except DecodeError as e:
        res.status, res.reason, res.detail = "PARTIAL" if res.frx_sent else "FAILED", "BAD_FRAMING", e.detail
        return res
    except TransportError as e:
        res.status = "PARTIAL" if res.frx_sent else "FAILED"
        res.reason, res.detail = "LINK_LOST", str(e)
        return res
    finally:
        transport.close()
