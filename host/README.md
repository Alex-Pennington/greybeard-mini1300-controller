# Host package

`greybeard_mini1300`, Python 3.11+, standard library only. Run from this directory:

```sh
python3 -m greybeard_mini1300 sweep --simulate --center-hz 146000000 --span-hz 4000000 --points 4
```

Exit codes: 0 COMPLETE, 1 REFUSED, 2 usage error, 4 PARTIAL or FAILED.
