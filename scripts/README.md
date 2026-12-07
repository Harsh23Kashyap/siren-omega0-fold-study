# scripts

Runners, each launched from the package folder with the locked environment (see environment/README.md):

- run_baseline.py --arm siren|relu_pe: the 256 by 256 camera baseline, 500 steps, into results/baseline/.
- run_dev_slice.py --arm siren|relu_pe --side 128: the development-slice check at the cohort resolution, into results/dev-slice/.
- run_extension.py: the sealed extension, 22 fits in plan order, into results/extension/. It refuses to start if results/freeze.json is missing or a sealed file changed.
- rerun_extension.py <output folder>: the same 22 fits into a new folder, for the clean rerun (results/rerun-1/).

Each runner refuses to overwrite an existing result. They import `prt.integrity` from the research toolkit at `../../toolkit` (receipts, progress lines, seal checks); that toolkit is not part of the public repository.
