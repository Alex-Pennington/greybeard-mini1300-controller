# Capability survey — Mini1300

Survey date 2026-12-07. Sources are in [REFERENCES](REFERENCES.md).

## Published specifications

| Item | Value | Source |
|---|---|---|
| Frequency range | 0.1–1300 MHz, continuous | [1], [2], [3] |
| Impedance | 50 Ω | [2] |
| Connectors | N for SWR/S11; SMA for VNA S21 | [1], [2] |
| Display | 4.3" 480×272 capacitive touch TFT | [2], [3] |
| Modes | SWR (single, sweep, multi, tune), S11, S21, TDR, L/C, RF generator | [2] |
| SWR range | 1.0–1999 single point; 1.0–20.0 sweep | [3] |
| Storage | TF card | [1], [2], [3] |
| Power | USB 5 V / 1.5 A charging, or internal Li-ion | [1], [2], [3] |
| RF output level | not published | — |
| MCU | not published | — |

## PC interface

- The manual [1] says the unit can be connected to a computer "to view the memory", and lists a
  "USB HS Reader" item. That is card-reader access to the TF card, not device control.
- No document found gives a serial port, baud rate, command set or PC application.
- **Inference, not verified:** the feature set (4.3" STM32F7-class touch analyzer, TF card,
  USB HS card reader, S1P files) matches the EU1KY open-source analyzer family [4], [5]. If the
  Mini1300 firmware is EU1KY-derived, it may expose the remote control described in
  [PROTOCOL_CANDIDATE](PROTOCOL_CANDIDATE.md). Stock EU1KY starts at 0.5 MHz, while the
  Mini1300 claims 0.1 MHz, so its firmware is at least modified.

## Open questions for the bench

1. What USB device(s) appear when the unit is plugged in, on each screen (main menu, USB HS
   reader)? Vendor:product IDs, CDC ACM or mass storage only.
2. If a serial port appears: does `ver` get a reply at 38400 8N1, and what does it say?
3. Line terminator (CR or CRLF), record format, N or N+1 records, trailing `OK`.
4. Does `off` stop the generator? (Treated as unproven either way.)
5. Can TF-card S1P/screenshot files be read as a fallback data path with no RF command at all?
