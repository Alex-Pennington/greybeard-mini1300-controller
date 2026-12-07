import unittest

import support  # noqa: F401
from greybeard_mini1300.decoder import DecodeError, LineDecoder


class CRDecoder(unittest.TestCase):
    def test_bare_cr_lines_split_across_reads(self):
        d = LineDecoder("CR")
        self.assertEqual(d.feed(b"14.0000"), [])
        self.assertEqual(d.feed(b"00,50.00,0.00\rOK\r"), ["14.000000,50.00,0.00", "OK"])

    def test_lf_after_cr_is_dropped(self):
        self.assertEqual(LineDecoder("CR").feed(b"OK\r\nOK\r"), ["OK", "OK"])

    def test_stray_lf_and_control_bytes_fail(self):
        with self.assertRaises(DecodeError):
            LineDecoder("CR").feed(b"O\nK\r")
        with self.assertRaises(DecodeError):
            LineDecoder("CR").feed(b"O\x01K\r")

    def test_bound(self):
        with self.assertRaises(DecodeError):
            LineDecoder("CR", max_line=4).feed(b"123456")


class CRLFDecoder(unittest.TestCase):
    def test_crlf(self):
        self.assertEqual(LineDecoder("CRLF").feed(b"OK\r\n"), ["OK"])
        with self.assertRaises(DecodeError):
            LineDecoder("CRLF").feed(b"OK\n")


if __name__ == "__main__":
    unittest.main()
