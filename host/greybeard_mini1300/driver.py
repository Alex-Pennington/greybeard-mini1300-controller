"""Real-device driver: STUB.

The Mini1300's PC interface is not documented by the vendor
(docs/CAPABILITY_SURVEY.md). Until bench gates B01 and B02
(docs/BENCH_PLAN.md) record what the unit exposes over USB, this driver
refuses every real run. It opens nothing, enumerates nothing and sends
nothing. When B02 passes, the AA-30 tool's serial_adapter.py (pre-open checks,
approval, exclusive lock, pyserial imported lazily) is the pattern to port.
"""


class Refused(Exception):
    def __init__(self, reason, detail):
        super().__init__(f"{reason}: {detail}")
        self.reason = reason
        self.detail = detail


INTERFACE_UNVERIFIED = ("the Mini1300 PC interface is not verified on the bench "
                        "(docs/BENCH_PLAN.md B01/B02); real runs are refused")


def run_real_sweep(port, request, **_):
    raise Refused("INTERFACE_UNVERIFIED", INTERFACE_UNVERIFIED)
