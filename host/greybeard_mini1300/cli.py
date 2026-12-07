"""Command line.

  sweep   One kiosk sweep, JSON on stdout. --simulate uses the mock analyzer
          (no port, no RF). Without --simulate the run is refused until the
          Mini1300 interface is verified on the bench.
"""

import argparse
import sys

from .analyzer import LOADS
from .kiosk import EXIT_USAGE, dumps, exit_code, kiosk_sweep


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        sys.stderr.write(f"{self.prog}: error: {message}\n")
        raise SystemExit(EXIT_USAGE)


def _parser():
    p = _Parser(prog="greybeard_mini1300")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sweep", help="one kiosk sweep, JSON out")
    s.add_argument("--center-hz", type=int, required=True)
    s.add_argument("--span-hz", type=int, required=True)
    s.add_argument("--points", type=int, required=True, help="the N in frx<N>")
    s.add_argument("--reference-ohm", type=float, default=50.0)
    s.add_argument("--simulate", action="store_true")
    s.add_argument("--load", choices=sorted(LOADS), default="50")
    s.add_argument("--port", help="explicit serial path (real run; refused for now)")
    s.add_argument("--off-after-sweep", action="store_true",
                   help="send `off` once after a COMPLETE sweep; a reply is not RF-off evidence")
    return p


def main(argv=None, stdout=None):
    stdout = stdout or sys.stdout
    args = _parser().parse_args(argv)
    if args.simulate and args.port:
        sys.stderr.write("--simulate takes no --port\n")
        return EXIT_USAGE
    if not args.simulate and not args.port:
        sys.stderr.write("a real sweep needs --port; use --simulate otherwise\n")
        return EXIT_USAGE
    out = kiosk_sweep(center_hz=args.center_hz, span_hz=args.span_hz, points_arg=args.points,
                      reference_ohm=args.reference_ohm, simulate=args.simulate,
                      load=args.load, port=args.port, off_after_sweep=args.off_after_sweep)
    stdout.write(dumps(out) + "\n")
    return exit_code(out)
