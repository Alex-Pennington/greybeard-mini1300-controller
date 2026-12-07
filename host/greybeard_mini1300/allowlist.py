"""Command allow-list at the write boundary.

Same pattern as greybeard-aa30zero-controller: every transport write passes
`check_command()` before any byte goes out. It admits exactly the candidate
RigExpert-style commands (docs/PROTOCOL_CANDIDATE.md):

    ver\\r\\n   off\\r\\n   fq<digits>\\r\\n   sw<digits>\\r\\n   frx<digits>\\r\\n

lower case, ASCII digits only (1 to 10 of them, since 1300 MHz needs 10),
one command per write, at most MAX_COMMAND_BYTES. Anything else, including
`on`, `am`, `ph`, `de`, upper case, an embedded CR or LF, a NUL or a
non-ASCII byte, raises CommandRefused.
"""

import re

MAX_COMMAND_BYTES = 16
_ALLOWED = re.compile(rb"(?:ver|off|(?:fq|sw|frx)[0-9]{1,10})\r\n")


class CommandRefused(Exception):
    """A write was refused by the allow-list; nothing was sent."""


def check_command(data):
    """Return `data` as bytes if it is one allowed command, else raise."""
    if not isinstance(data, (bytes, bytearray)):
        raise CommandRefused(f"refused write: not bytes ({type(data).__name__})")
    b = bytes(data)
    if len(b) > MAX_COMMAND_BYTES:
        raise CommandRefused(f"refused write: {len(b)} bytes exceeds {MAX_COMMAND_BYTES}")
    if _ALLOWED.fullmatch(b) is None:
        raise CommandRefused(f"refused write: {b[:MAX_COMMAND_BYTES]!r} is not an allowed command")
    return b
