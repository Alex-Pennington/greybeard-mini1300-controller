"""Kiosk-facing sweep: one sweep per invocation, JSON out.

Same contract as the AA-30 tool's kiosk: every output carries
`"rf_state": "UNKNOWN"`, a `status`, the request and the records. `--simulate`
runs against MockTransport and the synthetic analyzer on a fake clock. A real
run goes to driver.py, which refuses until the interface is verified.
"""

import json

from . import SCHEMA_VERSION
from .analyzer import LOADS, SyntheticAnalyzer
from .clock import FakeClock
from .driver import Refused, run_real_sweep
from .metrics import compute
from .request import RequestError, validate_request
from .sweep import RF_NOTICE, run_sweep
from .transport import MockTransport

EXIT_COMPLETE, EXIT_REFUSED, EXIT_USAGE, EXIT_BAD_DATA = 0, 1, 2, 4
SCHEMA = f"greybeard-mini1300/kiosk-sweep/{SCHEMA_VERSION}"
NOT_SENT_NOTICE = "frx was not sent by this run. RF state is UNKNOWN while the analyzer is powered."


def dumps(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def refused(reason, detail, *, simulated, request=None):
    return {"schema": SCHEMA, "ok": False, "status": "REFUSED", "reason": reason,
            "detail": detail, "simulated": simulated, "frx_sent": False,
            "rf_state": "UNKNOWN", "notice": NOT_SENT_NOTICE,
            "request": request.as_dict() if request else None, "records": []}


def build_output(result, request, *, simulated, trace):
    z0 = request.reference_ohm
    rows = []
    for rec in result.records:
        row = rec.as_dict()
        row.update(compute(rec.resistance, rec.reactance, z0))
        rows.append(row)
    return {
        "schema": SCHEMA, "ok": result.status == "COMPLETE", "status": result.status,
        "reason": result.reason, "detail": result.detail, "simulated": simulated,
        "ver": result.ver, "frx_sent": result.frx_sent, "rf_state": "UNKNOWN",
        "notice": RF_NOTICE if result.frx_sent else NOT_SENT_NOTICE,
        "post_sweep_off": result.post_sweep_off, "request": request.as_dict(),
        "validity": {"simulated": simulated, "calibrated": False,
                     "count_expected": result.expected_count,
                     "count_received": len(result.records),
                     "complete": result.status == "COMPLETE"},
        "records": rows, "trace": trace,
    }


def exit_code(out):
    if out["status"] == "COMPLETE":
        return EXIT_COMPLETE
    if out["status"] in ("REFUSED", "NOT_RUN"):
        return EXIT_REFUSED
    return EXIT_BAD_DATA


def kiosk_sweep(*, center_hz, span_hz, points_arg, reference_ohm=50.0, simulate=False,
                load="50", port=None, off_after_sweep=False, clock=None):
    try:
        request = validate_request(center_hz, span_hz, points_arg, reference_ohm)
    except RequestError as e:
        return refused(e.reason, e.detail, simulated=simulate)
    if not simulate:
        try:
            run_real_sweep(port, request, off_after_sweep=off_after_sweep)
        except Refused as e:
            return refused(e.reason, e.detail, simulated=False, request=request)
    if load not in LOADS:
        return refused("BAD_RANGE", f"unknown load {load!r}", simulated=True, request=request)
    clk = clock or FakeClock()
    transport = MockTransport(clk, SyntheticAnalyzer(load=LOADS[load]))
    result = run_sweep(transport, clk, request, terminator="CR",
                       off_after_sweep=off_after_sweep)
    return build_output(result, request, simulated=True, trace=transport.trace)
