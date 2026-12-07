"""Sweep request validation.

Center and span are integer Hz; endpoints are center -/+ span/2 and must lie
inside the published 0.1-1300 MHz range. Odd and zero spans are rejected, as
in the AA-30 tool. N+1 records are expected for frx<N> under the candidate
profile (docs/PROTOCOL_CANDIDATE.md).
"""

import math
from dataclasses import dataclass

from .records import MAX_HZ, MIN_HZ

MAX_POINTS_ARG = 500   # bounded data structures; raise only with a bench record


class RequestError(Exception):
    def __init__(self, reason, detail):
        super().__init__(f"{reason}: {detail}")
        self.reason = reason
        self.detail = detail


def _strict_int(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise RequestError("BAD_RANGE", f"{name} must be an integer")
    return value


def validate_reference(z0):
    if isinstance(z0, bool) or not isinstance(z0, (int, float)):
        raise RequestError("BAD_RANGE", "reference_ohm must be a number")
    z0 = float(z0)
    if not math.isfinite(z0) or z0 <= 0:
        raise RequestError("BAD_RANGE", "reference_ohm must be finite and positive")
    return z0


@dataclass(frozen=True)
class SweepRequest:
    center_hz: int
    span_hz: int
    points_arg: int
    reference_ohm: float

    @property
    def start_hz(self):
        return self.center_hz - self.span_hz // 2

    @property
    def end_hz(self):
        return self.center_hz + self.span_hz // 2

    @property
    def expected_count(self):
        return self.points_arg + 1

    def commands(self):
        return (f"fq{self.center_hz}\r\n".encode("ascii"),
                f"sw{self.span_hz}\r\n".encode("ascii"),
                f"frx{self.points_arg}\r\n".encode("ascii"))

    def as_dict(self):
        return {"center_hz": self.center_hz, "span_hz": self.span_hz,
                "points_arg": self.points_arg, "reference_ohm": self.reference_ohm,
                "start_hz": self.start_hz, "end_hz": self.end_hz,
                "expected_count": self.expected_count}


def validate_request(center_hz, span_hz, points_arg, reference_ohm=50.0):
    center = _strict_int(center_hz, "center_hz")
    span = _strict_int(span_hz, "span_hz")
    points = _strict_int(points_arg, "points_arg")
    z0 = validate_reference(reference_ohm)
    if not MIN_HZ <= center <= MAX_HZ:
        raise RequestError("BAD_RANGE", f"center {center} Hz outside {MIN_HZ}-{MAX_HZ}")
    if span <= 0:
        raise RequestError("BAD_RANGE", "span must be positive")
    if span % 2:
        raise RequestError("BAD_RANGE", "odd span gives half-Hz endpoints")
    start, end = center - span // 2, center + span // 2
    if start < MIN_HZ or end > MAX_HZ:
        raise RequestError("BAD_RANGE", f"endpoints {start}-{end} Hz outside {MIN_HZ}-{MAX_HZ}")
    if not 1 <= points <= MAX_POINTS_ARG:
        raise RequestError("BAD_RANGE", f"points_arg must be 1-{MAX_POINTS_ARG}")
    return SweepRequest(center, span, points, z0)
