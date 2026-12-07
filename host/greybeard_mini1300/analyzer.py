"""Synthetic analyzer for offline tests and --simulate.

It answers the CANDIDATE protocol in docs/PROTOCOL_CANDIDATE.md (the
RigExpert-style command set that EU1KY-family firmware emulates): `ver`,
`fq<Hz>`, `sw<Hz>`, `frx<N>` giving N+1 `MHz,R,X` records then `OK`, and
`off`. Lines end in a bare CR. This models a guess about the Mini1300, not a
measured unit; nothing here is hardware evidence.
"""

SIM_VER = "SIM-MINI1300 0"


def resistive(ohms):
    return lambda hz: (float(ohms), 0.0)


def series_rc(r, c_farads):
    import math
    return lambda hz: (float(r), -1.0 / (2 * math.pi * hz * c_farads))


LOADS = {
    "50": resistive(50),
    "75": resistive(75),
    "25": resistive(25),
    "rc": series_rc(50, 100e-12),
}


class SyntheticAnalyzer:
    def __init__(self, load=None, ver=SIM_VER, eol=b"\r", reply_delay_s=0.01,
                 record_interval_s=0.02, trailing_ok=True):
        self.load = load or LOADS["50"]
        self.ver = ver
        self.eol = eol
        self.reply_delay_s = reply_delay_s
        self.record_interval_s = record_interval_s
        self.trailing_ok = trailing_ok
        self.center_hz = 10_000_000
        self.span_hz = 100_000
        self.rf_on = False

    def _line(self, text):
        return text.encode("ascii") + self.eol

    def receive(self, data, now):
        cmd = data.decode("ascii").strip().lower()
        t = now + self.reply_delay_s
        if cmd == "ver":
            return [(t, self._line(self.ver))]
        if cmd == "off":
            self.rf_on = False
            return [(t, self._line("OK"))]
        if cmd.startswith("frx"):
            n = int(cmd[3:])
            if n == 0:
                return [(t, self._line("ERROR"))]
            self.rf_on = True
            f = max(10, self.center_hz - self.span_hz // 2)
            step = self.span_hz // n
            out = []
            for i in range(n + 1):
                r, x = self.load(f)
                out.append((t + i * self.record_interval_s,
                            self._line(f"{f / 1e6:.6f},{r:.2f},{x:.2f}")))
                f += step
            if self.trailing_ok:
                out.append((t + (n + 1) * self.record_interval_s, self._line("OK")))
            return out
        if cmd.startswith("fq"):
            self.center_hz = int(cmd[2:])
            return [(t, self._line("OK"))]
        if cmd.startswith("sw"):
            self.span_hz = int(cmd[2:])
            return [(t, self._line("OK"))]
        return [(t, self._line("ERROR"))]
