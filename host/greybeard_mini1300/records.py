"""Strict parse of one sweep record: `<MHz>,<R ohm>,<X ohm>`.

Pattern taken from greybeard-aa30zero-controller: keep the native strings,
convert MHz to integer Hz with Decimal only when exact, reject nonfinite,
malformed or out-of-range values, never clamp.

Frequency bounds are the Mini1300's published range, 0.1-1300 MHz
(docs/CAPABILITY_SURVEY.md). The R and X bounds are PROVISIONAL: the vendor
publishes none, so the AA-30 values are reused until a bench record says
otherwise.
"""

import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

MIN_HZ = 100_000
MAX_HZ = 1_300_000_000
R_MIN, R_MAX = Decimal(0), Decimal(10000)          # provisional
X_MIN, X_MAX = Decimal(-10000), Decimal(10000)     # provisional

_FREQ_RE = re.compile(r"\A\d{1,4}(?:\.\d{1,9})?\Z")
_NUM_RE = re.compile(r"\A-?\d{1,6}(?:\.\d{1,9})?\Z")


class RecordError(Exception):
    def __init__(self, reason, detail):
        super().__init__(f"{reason}: {detail}")
        self.reason = reason
        self.detail = detail


@dataclass(frozen=True)
class Record:
    raw_line: str
    raw_frequency_mhz: str
    raw_resistance: str
    raw_reactance: str
    frequency_hz: int
    resistance: Decimal
    reactance: Decimal

    def as_dict(self):
        return {
            "raw_line": self.raw_line,
            "raw_frequency_mhz": self.raw_frequency_mhz,
            "frequency_hz": self.frequency_hz,
            "resistance_ohm": self.raw_resistance,
            "reactance_ohm": self.raw_reactance,
        }


def _dec(text, what):
    try:
        d = Decimal(text)
    except InvalidOperation:
        raise RecordError("BAD_RECORD", f"{what} is not a decimal")
    if not d.is_finite():
        raise RecordError("BAD_RECORD", f"{what} is not finite")
    return d


def parse_record(line):
    fields = line.split(",")
    if len(fields) != 3:
        raise RecordError("BAD_RECORD", f"expected 3 fields, got {len(fields)}")
    f_txt, r_txt, x_txt = fields
    if not _FREQ_RE.match(f_txt):
        raise RecordError("BAD_RECORD", f"frequency field {f_txt!r} is malformed")
    for name, txt in (("resistance", r_txt), ("reactance", x_txt)):
        if not _NUM_RE.match(txt):
            raise RecordError("BAD_RECORD", f"{name} field {txt!r} is malformed")
    hz = _dec(f_txt, "frequency").scaleb(6)
    if hz != hz.to_integral_value():
        raise RecordError("BAD_RECORD", f"frequency {f_txt} is finer than 1 Hz")
    hz = int(hz)
    if not MIN_HZ <= hz <= MAX_HZ:
        raise RecordError("BAD_RECORD", f"frequency {hz} Hz outside {MIN_HZ}-{MAX_HZ} Hz")
    r = _dec(r_txt, "resistance")
    x = _dec(x_txt, "reactance")
    if not R_MIN <= r <= R_MAX:
        raise RecordError("BAD_RECORD", f"resistance {r_txt} outside {R_MIN}-{R_MAX} ohm")
    if not X_MIN <= x <= X_MAX:
        raise RecordError("BAD_RECORD", f"reactance {x_txt} outside +-{X_MAX} ohm")
    return Record(line, f_txt, r_txt, x_txt, hz, r, x)
