"""Greybeard Mini1300 host reference model (M1 scaffold).

Standard library only. Nothing in this package enumerates ports, schedules
sweeps or retries. The real serial driver is a stub that refuses until the
Mini1300's PC interface is confirmed on the bench (docs/BENCH_PLAN.md).
"""

SCHEMA_VERSION = 1
