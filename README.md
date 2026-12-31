# SIREN image fitting with omega_0 folded into the weights

An independent study of "Implicit Neural Representations with Periodic Activation Functions" (Sitzmann, Martel, Bergman, Lindell and Wetzstein, NeurIPS 2020, arXiv 2006.09661); not affiliated with or endorsed by its authors.

- [Live study and interactive explorer](https://harsh23kashyap.github.io/siren-omega0-fold-study/)
- [GitHub repository](https://github.com/Harsh23Kashyap/siren-omega0-fold-study)

Built by Harsh Kashyap.

## The question

In the image-fitting comparison of Figure 1, every network trains with Adam at learning rate 1e-4. The released SIREN code multiplies every sine layer by omega_0 = 30 in the forward pass, so the sine layers take a 30 times larger effective Adam step than the baselines. This study asks how much of SIREN's 500-step lead over ReLU with positional encoding (ReLU P.E.) is left when that factor is moved into the stored weights, which leaves the function at initialization unchanged.

## The finding

Label: actual local execution, under a protocol sealed before any cohort image was loaded (PROTOCOL.md, results/freeze.json).

- With omega_0 folded into the weights and biases of every sine layer, SIREN kept a mean of 0.144 of its step-500 PSNR gap over ReLU P.E. across 7 of 7 cohort images, with 0 excluded (SD 0.214, 95 percent t-interval -0.054 to 0.342). The upper bound is under 0.5 and 6 of 7 images have a kept share under 0.5, so the pre-registered call is supported.
- Control: the standard SIREN beat ReLU P.E. at step 500 on 7 of 7 images, by 16.64 dB (coffee) to 39.73 dB (gravel). The folded SIREN stayed above ReLU P.E. on 6 of 7 images.
- Mechanism check, astronaut only: the folded SIREN with a 30 times larger learning rate on its sine layers reached 42.34 dB, against 42.55 dB for the standard SIREN, 0.22 dB apart, inside the 1 dB limit set in advance.
- One image went the other way: cell kept 0.60 of the gap.
- Precision: the half-width of the interval is 0.198, just under the 0.2 floor set in advance.

FINDINGS.md has the per-image table, and CLAIMS.md lists every claim with its evidence label and source file.

## What was reproduced, extended and built

- Reproduced (development slice only): SIREN against ReLU P.E. on the 256 by 256 CC0 camera image, seed 0, 500 steps. SIREN reached 36.37 dB and ReLU P.E. 24.48 dB; the 11.89 dB gap sits inside the 6.25 to 18.75 dB tolerance written before the run. Absolute PSNR is not compared with the paper, because scikit-image replaced the paper's photograph in version 0.18 (BASELINE_FIDELITY.md).
- Extended and measured: 22 fits (3 arms on each of 7 images at 128 by 128, plus the mechanism check), one seed, 500 steps.
- Checked: a validator written separately from the experiment code recomputed every number from the raw fit files (17 of 17 checks passed, 10 of 10 planted corruptions rejected), and a clean rerun matched the first run (22 of 22 step-500 PSNR values bitwise equal).
- Built: a static site in website/ with one case viewer over the 7 cohort images. It draws the PSNR record of the selected image for each arm, compares it with a second image and downloads a JSON case record with provenance.

## Install and run

CPU only. Needs Python 3.11, uv and, for the site, Node.js with npm. From the package folder:

```
cd environment && uv sync --frozen --python python3.11 && cd ..
environment/.venv/bin/python -B -m pytest -q tests
python3 -B validate/validate_extension.py "$(mktemp -d)/extension-validation.json"
python3 -B validate/compare_rerun.py results/rerun-1 "$(mktemp -d)/rerun.json"
```

The two validators use the Python standard library only and read the saved outputs in results/. The pytest run expects 15 passed.

Rerun the 22 fits into a new folder (about 17 minutes on the laptop used here):

```
environment/.venv/bin/python -B scripts/rerun_extension.py results/rerun-2
python3 -B validate/compare_rerun.py results/rerun-2 "$(mktemp -d)/rerun-2.json"
```

The runners in scripts/ and the tests in tests/ import `prt.integrity` from a research toolkit expected at `../../toolkit`, which this repository does not include; src/, validate/ and the site checks do not need it. Each runner refuses to overwrite an existing result folder.

Build and preview the site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`npm run build` writes website/dist/. `npm run preview` serves it on 127.0.0.1. Set `SITE_BASE` to the path the host serves the site under before building (the default is `./`).

## Evidence labels

- actual local execution: the baseline, the 22 extension fits and the mechanism check.
- separately implemented local validation: validate/validate_extension.py.
- clean rerun: results/rerun-1 and results/rerun.json.
- locally frozen: PROTOCOL.md and the sealed code, hashed in results/freeze.json.
- locally QA checked: the site, in qa/qa-report.json.
- unrun: everything listed under Unrun in FINDINGS.md.

## Limits

- The cohort ran at 128 by 128 pixels, a resolution the paper does not report, with one seed, one learning rate (1e-4) and 500 steps. This is not a reproduction of Figure 1 and says nothing about the 15,000-iteration results or the paper's other tasks.
- Each arm used the same learning rate. A comparison with each arm at its own tuned learning rate was not run, and ReLU P.E. was not tuned.
- The fold covers every sine layer, the first one included, so the first-layer frequency factor and the hidden-layer factor are not separated.
- The supplement's "About omega_0" remark already says the factor speeds up training. This study measures how much of the 500-step gap that accounts for in this setup; it does not contradict a number the paper reports.
- The validator checked the stored PSNR values, not PSNR recomputed from pixels.

## Licenses and credits

- Our code: MIT (LICENSE).
- src/inr.py reimplements the image-fitting path of https://github.com/vsitzmann/siren (MIT, Copyright (c) 2020 Vincent Sitzmann); the notice is in THIRD_PARTY_NOTICES.md.
- Images: the scikit-image data module, only images whose docstring states CC0 or public domain. Results and the site store PSNR values, no pixels. DATA_AND_LICENSES.md lists each source.
- The design review follows Unslop by Damir Sokolovsky (CC BY 4.0).

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
