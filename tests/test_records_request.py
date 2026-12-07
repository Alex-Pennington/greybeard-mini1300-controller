import unittest

import support  # noqa: F401
from greybeard_mini1300.records import RecordError, parse_record
from greybeard_mini1300.request import RequestError, validate_request


class Records(unittest.TestCase):
    def test_parse_uhf_record(self):
        r = parse_record("1296.000000,48.12,-3.50")
        self.assertEqual(r.frequency_hz, 1_296_000_000)

    def test_rejects(self):
        for line in ("0.050000,50,0", "1300.000001,50,0", "14,50", "14,nan,0", "14,-1,0",
                     "14,50,0,1", "14.0000000001,50,0"):
            with self.assertRaises(RecordError, msg=line):
                parse_record(line)


class Requests(unittest.TestCase):
    def test_valid(self):
        r = validate_request(146_000_000, 4_000_000, 4)
        self.assertEqual((r.start_hz, r.end_hz, r.expected_count), (144_000_000, 148_000_000, 5))
        self.assertEqual(r.commands(), (b"fq146000000\r\n", b"sw4000000\r\n", b"frx4\r\n"))

    def test_bounds(self):
        for args in ((50_000, 10_000, 2), (1_299_000_000, 4_000_000, 2), (14_000_000, 3, 2),
                     (14_000_000, 0, 2), (14_000_000, 1000, 0), (14_000_000, 1000, 501),
                     (14.0, 1000, 2)):
            with self.assertRaises(RequestError, msg=args):
                validate_request(*args)


if __name__ == "__main__":
    unittest.main()
