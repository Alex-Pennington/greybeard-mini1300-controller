# Standing instructions

- Read HANDOFF and all docs before coding. Work on a feature branch from main. No merge, release or deploy without approval.
- Offline host simulation only until the owner approves a bench gate. No real USB or serial ports, no hardware enumeration, no RF. Never flash the analyzer.
- Treat `frx` as active RF generation, never a read-only operation. No periodic scans, retries of sweeps, automatic switching or station control. Never assume a disconnect or `off` stops RF.
- The analyzer must never be exposed to transmitter power. Software alone cannot establish isolation.
- Preserve raw records and units. Reject malformed, nonfinite or out-of-range values; do not clamp or invent records. No fabricated test results.
- Keep private antenna profiles, frequency lists, raw field logs, hostnames and identifying data out of Git. Do not edit companion repositories. Standard library only; bounded data structures.
