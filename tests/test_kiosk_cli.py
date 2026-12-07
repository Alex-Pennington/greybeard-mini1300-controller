import io
import json
import unittest

import support  # noqa: F401
from greybeard_mini1300.cli import main


class Kiosk(unittest.TestCase):
    def _cli(self, *argv):
        buf = io.StringIO()
        code = main(list(argv), stdout=buf)
        return code, json.loads(buf.getvalue())

    def test_simulated_sweep(self):
        code, out = self._cli("sweep", "--simulate", "--center-hz", "146000000",
                              "--span-hz", "4000000", "--points", "4")
        self.assertEqual(code, 0)
        self.assertEqual(out["rf_state"], "UNKNOWN")
        self.assertTrue(out["simulated"])
        self.assertEqual(len(out["records"]), 5)
        self.assertAlmostEqual(out["records"][0]["swr"], 1.0)

    def test_real_run_refused_until_bench_verified(self):
        code, out = self._cli("sweep", "--port", "/dev/null", "--center-hz", "146000000",
                              "--span-hz", "4000000", "--points", "4")
        self.assertEqual(code, 1)
        self.assertEqual(out["reason"], "INTERFACE_UNVERIFIED")
        self.assertFalse(out["frx_sent"])

    def test_bad_range_refused(self):
        code, out = self._cli("sweep", "--simulate", "--center-hz", "2000000000",
                              "--span-hz", "1000", "--points", "4")
        self.assertEqual((code, out["reason"]), (1, "BAD_RANGE"))


if __name__ == "__main__":
    unittest.main()
