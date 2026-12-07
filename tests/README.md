# Tests

Offline only: MockTransport, FakeClock and the synthetic analyzer. No test opens a port or
touches the network. From the repo root:

```sh
python3 -m unittest discover -s tests -v
```

Expected: `Ran 19 tests`, `OK`.
