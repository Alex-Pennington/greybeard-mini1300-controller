# Greybeard Mini1300 controller

A host tool for single, manually triggered impedance sweeps on a Mini1300 antenna analyzer
(0.1–1300 MHz, 4.3" touch screen) from Ubuntu, for the greybeard-ale-public engineering kiosk.
It follows the pattern of
[greybeard-aa30zero-controller](https://github.com/Alex-Pennington/greybeard-aa30zero-controller).

- **Host:** Python 3.11+, standard library only.
- **Output:** one JSON object per sweep, with `"rf_state": "UNKNOWN"` on every result.

## Status

Scaffold. The simulated sweep path and its offline tests work. **Real runs are refused** because
the Mini1300's PC interface is not documented by the vendor and has not been checked on the bench
([CAPABILITY_SURVEY](docs/CAPABILITY_SURVEY.md), [BENCH_PLAN](docs/BENCH_PLAN.md)).

| Gate | Result |
|---|---|
| Offline tests | PASS, 19 tests |
| B01, read-only USB inventory | NOT RUN |
| B02, single `ver` | NOT RUN |
| B03, first sweep into a dummy load | NOT RUN |

## What is known about the interface

- The vendor documents USB for power and charging, and a "USB HS reader" mode that shows the
  TF card to a PC. No serial port, command set or PC software is documented.
- The hardware matches the EU1KY open-source analyzer family (STM32F746, 4.3" touch screen,
  USB HS card reader). EU1KY firmware has a serial remote control that emulates RigExpert
  analyzers: `ver`, `fq`, `sw`, `frx`, `off`, default 38400 baud, lines ended by a bare CR.
  That is the same command set the AA-30 tool speaks. **It is not confirmed that the Mini1300
  keeps it** ([PROTOCOL_CANDIDATE](docs/PROTOCOL_CANDIDATE.md)).

## Safety model (carried over from the AA-30 tool)

- RF state is UNKNOWN once `frx` has been sent. No reply, timeout or port close proves RF off.
- One sweep per request. `frx` is sent once, never at startup, never looped, scheduled or
  retried.
- Every write passes an allow-list: `ver`, `off`, `fq<digits>`, `sw<digits>`, `frx<digits>`.
  Anything else raises before a byte goes out.
- Bench and dummy load only. Never connect the analyzer to an antenna with a transmitter on it
  or nearby. Software cannot check this.
- Never flash the analyzer from this tool.

## Quick start

```sh
python3 -m unittest discover -s tests -v
cd host
python3 -m greybeard_mini1300 sweep --simulate \
    --center-hz 146000000 --span-hz 4000000 --points 4 --load rc
```

A run with `--port` and no `--simulate` returns `REFUSED` / `INTERFACE_UNVERIFIED`, exit 1.

## Layout

| Path | Contents | From the AA-30 tool |
|---|---|---|
| `host/greybeard_mini1300/allowlist.py` | write-boundary allow-list | adapted (10-digit Hz) |
| `transport.py`, `clock.py` | mock byte transport, fake clock | copied |
| `decoder.py` | strict line decoder, CR or CRLF per profile | adapted |
| `records.py`, `request.py` | `MHz,R,X` record parse, request bounds 0.1–1300 MHz | adapted |
| `metrics.py` | Γ, SWR, return loss | copied, 50 Ω reference |
| `analyzer.py` | synthetic analyzer for the candidate protocol | new |
| `sweep.py` | one bounded ver → fq → sw → frx transaction | new, simplified |
| `driver.py` | real serial driver | **stub, refuses** |
| `kiosk.py`, `cli.py` | one sweep per call, JSON out | adapted |
| `docs/` | survey, candidate protocol, bench plan, roadmap | new |

## Licence

None yet, the same as greybeard-aa30zero-controller. Add one before others build on this code.
