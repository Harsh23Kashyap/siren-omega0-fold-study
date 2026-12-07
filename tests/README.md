# tests

test_study.py checks the positional-encoding rule, the omega_0 fold (same function at initialization), the PSNR formula, the kept share and decision rule, the run plan, and that the runners refuse to start without a seal or to overwrite results. Run from the package folder:

```
environment/.venv/bin/python -B -m pytest -q tests
```

Expected: 15 passed. The tests import `prt.integrity` from the research toolkit at `../../toolkit`.
