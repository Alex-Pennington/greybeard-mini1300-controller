import unittest

import support  # noqa: F401
from greybeard_mini1300.allowlist import CommandRefused, check_command


class AllowList(unittest.TestCase):
    def test_admits_candidate_commands(self):
        for c in (b"ver\r\n", b"off\r\n", b"fq1300000000\r\n", b"sw100000\r\n", b"frx50\r\n"):
            self.assertEqual(check_command(c), c)

    def test_refuses_everything_else(self):
        for c in (b"on\r\n", b"am1\r\n", b"ph1\r\n", b"de1\r\n", b"VER\r\n", b"ver\n",
                  b"ver\r\nfrx1\r\n", b"fq\r\n", b"fq12345678901\r\n", b"frx-1\r\n",
                  b"fq1\x00\r\n", "ver\r\n", b""):
            with self.assertRaises(CommandRefused, msg=repr(c)):
                check_command(c)


if __name__ == "__main__":
    unittest.main()
