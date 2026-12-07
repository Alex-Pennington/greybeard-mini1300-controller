# Roadmap

1. M0 — scaffold (this commit): simulated sweep, allow-list, decoder, records, metrics, tests.
2. B01/B02 on the bench (owner approval): find out what the Mini1300 exposes over USB.
3. M1 — offline parity with the AA-30 tool: supervisor, JSON-lines protocol, export, profiles,
   fault injection.
4. Real driver: port the AA-30 `serial_adapter.py` (pre-open checks, approval token or standing
   approval, exclusive sweep lock, lazy pyserial) once B02 passes.
5. B03/B04, then kiosk integration.
