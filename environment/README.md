# Environment

CPU only. Needs Python 3.11 and uv (https://docs.astral.sh/uv/). No GPU, no Docker, no downloads beyond the PyPI wheels; every image ships inside the scikit-image wheel.

Set up on a fresh machine, from the package folder:

```
cd environment
uv sync --frozen --python python3.11
cd ..
environment/.venv/bin/python -m pytest -q tests
```

`--frozen` installs exactly the versions in uv.lock (torch 2.15.0, numpy 2.4.6, scipy 1.17.1, pillow 13.0.0, scikit-image 0.26.0, pytest 9.2.0). The scripts import `prt.integrity` from the toolkit folder two levels above the package (`../../toolkit`); in a batch layout, keep the package and toolkit folders as siblings in the same way.

Runs, from the package folder:

```
environment/.venv/bin/python scripts/run_baseline.py --arm siren
environment/.venv/bin/python scripts/run_baseline.py --arm relu_pe
environment/.venv/bin/python scripts/run_extension.py
```

Each run refuses to overwrite an existing result. run_extension.py also refuses to start unless `results/freeze.json` exists and every sealed file still matches its hash.
