# Candidate protocol (EU1KY RigExpert emulation)

**Status: candidate only.** Read from the EU1KY AA v3 source [4]
(`Src/analyzer/window/mainwnd.c`, "emulates RigExpert AA-170"). Not observed on a Mini1300.

| Item | EU1KY behaviour |
|---|---|
| Port | virtual COM (ST-Link on the dev board) or a UART on the shield; selectable |
| Speed | 38400 default; 9600–115200 selectable |
| Active | only while the main-menu window is shown |
| Input | command ends at CR or LF; lower-cased; trimmed |
| `ver` | `AA-600 401` |
| `fq<Hz>` | set centre; `ERROR` below band minimum, else `OK` |
| `sw<Hz>` | set span; `OK` |
| `frx<N>` | N+1 lines `MHz,R,X` (`%.6f,%.2f,%.2f`), then `OK`; `ERROR` if N = 0 |
| `off` | sets generator frequency to 0, `OK` |
| `on`, `am`, `ph`, `de` | exist; not used by this tool and refused by the allow-list |
| Line end | bare CR |
| Unknown | `ERROR` |

Differences from the AA-30.ZERO tool: CR line endings (AA-30: CRLF), frequencies up to
10 digits, and `ver` reply text. The decoder takes the terminator from the profile; nothing is
guessed at run time.
