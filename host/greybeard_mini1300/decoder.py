"""Strict ASCII line decoder.

The AA-30.ZERO ends every line in CR LF. EU1KY-family firmware ends lines in a
bare CR (docs/PROTOCOL_CANDIDATE.md). The terminator is therefore a profile
setting, not a guess: "CRLF" or "CR". With "CR", an LF straight after a CR is
tolerated and dropped; any other LF is an error. The body must be printable
ASCII (0x20-0x7E) and at most `max_line` bytes. The buffer is bounded.
"""

TERMINATORS = ("CRLF", "CR")


class DecodeError(Exception):
    def __init__(self, detail, partial_lines=()):
        super().__init__(detail)
        self.detail = detail
        self.partial_lines = list(partial_lines)


class LineDecoder:
    def __init__(self, terminator="CR", max_line=256):
        if terminator not in TERMINATORS:
            raise ValueError(f"terminator must be one of {TERMINATORS}")
        if max_line < 1:
            raise ValueError("max_line must be positive")
        self.terminator = terminator
        self.max_line = max_line
        self._buf = bytearray()
        self._after_cr = False

    def pending(self):
        return len(self._buf)

    def _body(self, raw, out):
        if len(raw) > self.max_line:
            raise DecodeError(f"line of {len(raw)} bytes exceeds bound {self.max_line}", out)
        for b in raw:
            if not 0x20 <= b <= 0x7E:
                raise DecodeError(f"byte 0x{b:02x} is not printable ASCII", out)
        return raw.decode("ascii")

    def feed(self, data):
        out = []
        if self.terminator == "CRLF":
            self._buf.extend(data)
            while True:
                i = self._buf.find(b"\n")
                if i < 0:
                    break
                raw = bytes(self._buf[:i + 1])
                del self._buf[:i + 1]
                if not raw.endswith(b"\r\n"):
                    raise DecodeError("line ends in bare LF", out)
                out.append(self._body(raw[:-2], out))
            if len(self._buf) > self.max_line + 1:
                raise DecodeError("unterminated line exceeds bound", out)
            return out
        for b in bytes(data):
            if b == 0x0A:
                if self._after_cr and not self._buf:
                    self._after_cr = False
                    continue
                raise DecodeError("LF not straight after CR", out)
            self._after_cr = False
            if b == 0x0D:
                out.append(self._body(bytes(self._buf), out))
                self._buf.clear()
                self._after_cr = True
                continue
            self._buf.append(b)
            if len(self._buf) > self.max_line:
                raise DecodeError("unterminated line exceeds bound", out)
        return out
