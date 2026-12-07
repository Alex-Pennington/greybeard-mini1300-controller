import unittest

import support  # noqa: F401
from greybeard_mini1300.analyzer import LOADS, SyntheticAnalyzer
from greybeard_mini1300.clock import FakeClock
from greybeard_mini1300.request import validate_request
from greybeard_mini1300.sweep import run_sweep
from greybeard_mini1300.transport import MockTransport


def _run(dev=None, **kw):
    clk = FakeClock()
    t = MockTransport(clk, dev or SyntheticAnalyzer(load=LOADS["50"]))
    req = validate_request(14_000_000, 1_000_000, 2)
    return run_sweep(t, clk, req, **kw), t


class Sweep(unittest.TestCase):
    def test_complete_n_plus_1(self):
        res, t = _run()
        self.assertEqual(res.status, "COMPLETE")
        self.assertEqual(len(res.records), 3)
        self.assertEqual(t.writes, [b"ver\r\n", b"fq14000000\r\n", b"sw1000000\r\n", b"frx2\r\n"])

    def test_frx_sent_once_and_no_off_by_default(self):
        _, t = _run()
        self.assertEqual(sum(w.startswith(b"frx") for w in t.writes), 1)
        self.assertNotIn(b"off\r\n", t.writes)

    def test_missing_trailing_ok_is_partial(self):
        res, _ = _run(SyntheticAnalyzer(trailing_ok=False), sweep_timeout_s=1.0)
        self.assertEqual((res.status, res.reason), ("PARTIAL", "TIMEOUT"))
        self.assertTrue(res.frx_sent)

    def test_wrong_ver_stops_before_frx(self):
        res, t = _run(expected_ver_prefix="AA-600")
        self.assertEqual(res.reason, "UNKNOWN_DEVICE")
        self.assertFalse(any(w.startswith(b"frx") for w in t.writes))

    def test_link_lost_mid_sweep(self):
        clk = FakeClock()
        t = MockTransport(clk, SyntheticAnalyzer(record_interval_s=1.0), disconnect_at=1.5)
        res = run_sweep(t, clk, validate_request(14_000_000, 1_000_000, 4))
        self.assertEqual((res.status, res.reason), ("PARTIAL", "LINK_LOST"))


if __name__ == "__main__":
    unittest.main()
