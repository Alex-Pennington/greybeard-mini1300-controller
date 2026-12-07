# Bench plan

All gates need the owner's approval before they run. Dummy load on the N connector, no
antenna, no transmitter nearby.

| Gate | Action | RF | Pass |
|---|---|---|---|
| B01 | Plug the unit in on the main menu, then on the USB HS reader screen. Record `lsusb`, `dmesg` and `/dev/serial/by-id` read-only. Open no port. | none | USB identity recorded for both screens |
| B02 | If a CDC ACM port exists: open it at 38400 8N1, send `ver` once, close. | none expected | a reply line is recorded |
| B03 | `fq`/`sw`/`frx2` once into the dummy load. | ACTIVE | N+1 records then `OK`, framing recorded |
| B04 | `off` once after a complete sweep. | — | reply recorded; not RF-off evidence |

If B01 shows mass storage only, the serial path is closed and the fallback is reading S1P files
from the TF card (no RF command from the host).
