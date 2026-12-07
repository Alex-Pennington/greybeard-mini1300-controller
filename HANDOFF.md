# Coding-agent assignment — M1

Repo: Alex-Pennington/greybeard-mini1300-controller. Read AGENTS.md and all docs.

M1 (offline): grow the scaffold toward the AA-30 tool's coverage. Add the supervisor state
machine, JSON-lines protocol, CSV and metadata export, profile objects (CR vs CRLF, N vs N+1,
trailing `OK` or not), injected faults (split bytes, late records, reset, timeout) and a test
matrix. Use greybeard-aa30zero-controller as the reference design, adapted to 0.1–1300 MHz.

Do not write the real serial driver until bench gates B01 and B02 have records in
docs/BENCH_RECORD.md. Acceptance: `python3 -m unittest discover -s tests -v` exits zero with no
hardware or network dependency.
