# Protocol: how much of SIREN's early lead is the omega_0 step size?

Registered 2026-12-02, before any cohort image was loaded. Sealed with `python3 -m prt seal` together with the runner, analysis, model code, tests and lockfiles; results/freeze.json holds the hashes.

## Status at registration

UNRUN; locally frozen. The extension has not run on any cohort image. Development-slice runs (camera image only) are listed in results/exposure-ledger.md.

## Question

In the image-fitting comparison of Figure 1 (arXiv 2006.09661v1), every network trains with Adam at learning rate 1e-4, but SIREN's code multiplies every sine layer by omega_0 = 30 in the forward pass, which makes its effective Adam step 30 times larger than the baselines'. How much of SIREN's 500-step PSNR lead over ReLU with positional encoding (ReLU P.E.) remains when that factor is moved into the stored weights?

## Hypothesis

A SIREN with omega_0 folded into the stored weights and biases of every sine layer (same function at initialization, Adam learning rate 1e-4) keeps less than half of the standard SIREN's step-500 PSNR gap over ReLU P.E. Mechanism: Adam's per-parameter step is about the learning rate regardless of gradient scale, so folding shrinks the effective step of the sine layers 30-fold and changes nothing else.

## Data

- Grayscale images bundled with scikit-image 0.26.0 (hashes and license statements in FEASIBILITY.md). Color images are converted with PIL mode "L", center-cropped to a square, resized to 128 by 128 with PIL bilinear, and mapped to [-1, 1]. Coordinates: a 128 by 128 grid on [-1, 1] squared.
- Development slice, used before the seal: the camera image only.

## Evaluation cohort

Fixed now: astronaut, brick, cell, chelsea, coffee, grass, gravel (n = 7). Rule: the bundled 2-D images whose scikit-image docstring states CC0 or public domain, in alphabetical order, first seven after removing camera (the development slice). The rule was applied to the 16 bundled images whose docstrings were read; horse, hubble_deep_field, retina, rocket and text also qualify and come later alphabetically. The independent unit is the image. One seed (0) per image and arm.

## Methods

Three arms per image, each 500 full-batch Adam steps on the mean squared error over all 16,384 pixels, learning rate 1e-4, float32 on CPU, seed 0 (src/inr.py, src/fit_one.py):

- `siren`: the notebook SIREN of the upstream code, 4 sine layers of 256 and a linear output; sin(30 * (W x + b)) in every sine layer; first-layer weights U(-1/2, 1/2), hidden and output weights U(-sqrt(6/256)/30, sqrt(6/256)/30).
- `siren_folded`: the same network after multiplying every sine layer's weights and biases by 30 and removing the factor from the forward pass. The function at initialization is the same up to float rounding (checked in tests/test_study.py).
- `relu_pe`: ReLU P.E. as in upstream `SingleBVPNet(type='relu', mode='nerf')`: coordinates plus sin and cos of 2^i pi c for i < L, with L = 5 from the code's Nyquist rule at 128 pixels, 4 ReLU layers of 256, linear output, Kaiming normal weights.

Mechanism check, on astronaut only: `siren_folded_x30`, the folded network with learning rate 30 * 1e-4 on its sine layers and 1e-4 on its output layer. Adam is invariant to this rescaling up to its eps term, so it should reproduce `siren`.

Runner: `scripts/run_extension.py` checks the seal, refuses to start if results/extension exists, runs the 22 fits in the order of `plan()`, keeps one gzip receipt and one progress line per fit, then writes results/extension/summary.json and results/extension-run.json.

## Control

ReLU P.E. at the paper's learning rate, the strongest baseline in Figure 1 at 15,000 iterations, given the same data, steps, optimizer and learning rate as both SIREN arms. At 500 iterations the plot puts RBF-ReLU (about 22 dB) above ReLU P.E. (about 18 to 19 dB), so ReLU P.E. is not the strongest 500-step baseline; it is kept because it is the baseline validated in BASELINE_FIDELITY.md. The standard SIREN is the second reference: the folded arm is compared against both on the same image. Not included: a ReLU P.E. with a tuned learning rate (IDEAS.md, candidate 2).

## Primary endpoint

Kept share r = (P_folded minus P_relu) / (P_siren minus P_relu) per image, where P is PSNR at step 500 computed as in upstream utils.write_psnr (prediction clipped to [0, 1], data range 1). Numerical target: the mean of r over the cohort, with its 95 percent t-interval, compared with 0.5.

## Analysis plan

- Independent unit: the image (n = 7). No clustering: one run per image and arm.
- Exclusion: an image whose gap P_siren minus P_relu is under 1 dB has undefined r and is excluded and reported. More than one exclusion makes the call inconclusive.
- Method: mean of r and a 95 percent t-interval with n minus 1 degrees of freedom (src/analysis.py).
- Calls, in this order: supported if the upper bound is under 0.5 and at least 6 of the 7 images have r under 0.5; refuted if the lower bound is over 0.5 and at least 6 images have r over 0.5; tie if the interval lies within the equivalence margin 0.35 to 0.65; otherwise inconclusive.
- Discordant-pair floor: the 6-of-7 rule above. With 7 images, 7 of 7 on one side has a two-sided sign-test p of 0.016 and 6 of 7 has 0.125, so the floor guards against a mean pulled by one image rather than serving as a significance test.
- Minimum detectable effect and sample size: the between-image standard deviation of r cannot be estimated from one development image, so the plan uses an assumed value of 0.2. With n = 7 the 95 percent half-width is 2.447 * 0.2 / sqrt(7) = 0.185, under the precision floor of 0.2; n = 6 gives 0.210, over it. So 7 is the smallest cohort that clears the floor, and the design can resolve a mean r below 0.315 or above 0.685. If the observed standard deviation is larger, the interval widens and the call becomes inconclusive; the cohort is not enlarged after the fact.
- Discriminating power on the development slice (camera, seed 0, results/dev-slice/): at the cohort resolution of 128 by 128, SIREN reached 42.61 dB and ReLU P.E. 26.26 dB at step 500, a gap of 16.35 dB (11.89 dB at 256 by 256, BASELINE_FIDELITY.md). The design shows the paper's ordering at the cohort resolution, and a 0.5 dB error in any one PSNR moves r by about 0.5 / 16.35 = 0.03, well inside the 0.15 between 0.5 and either edge of the tie margin. No design change was needed.
- Seeds: 0 only. Seed spread is a secondary question and is not estimated.
- Mechanism check: passes if the step-500 PSNR of `siren_folded_x30` is within 1 dB of `siren` on astronaut. If it fails, the primary call is still reported but is not read as a step-size effect.

## Secondary measures

- PSNR curves every 50 steps for every arm and image, and r at steps 100 and 250.
- Number of images on which the folded SIREN still beats ReLU P.E. at step 500 (r above 0).
- Seconds per fit and threads used, from each result file.

## Costs

Measured on the development slice at 128 by 128 (results/dev-slice/, two fits running at the same time under shared load, 10 threads each): SIREN 81.0 s and ReLU P.E. 62.6 s for 500 steps. The folded arms do the same arithmetic as SIREN, so a cohort image costs about 81 + 81 + 63 = 225 s, and the 22 fits about 7 * 225 + 81 = 1,656 s, roughly 28 minutes plus a few seconds of start-up per fit. The actual time depends on the load from other jobs. Disk: under 1 MB of results.

## Rerun tolerance

A clean rerun on this laptop with the same environment matches if every step-500 PSNR is within 0.1 dB of the first run, the mean of r is within 0.02, and the call is unchanged.

## Failure handling

- A fit that exits non-zero or produces NaN keeps its log, receipt and partial file. It is rerun once with the same seed in a new run directory under an AMENDMENT-1.md; if it fails again, the image is reported as failed and counts as an exclusion.
- If the seal check fails, the runner refuses to start; any change to a sealed file needs an AMENDMENT file and a new seal, and the first seal stays in place.
- No result file is overwritten or edited; corrections go in a new run directory.

## Validation scope

- The pipeline was checked against the paper only at 256 by 256 on the camera image, one seed: ordering and gap within the tolerance set in BASELINE_FIDELITY.md. The cohort runs at 128 by 128 to fit the time budget, a resolution the paper does not report, so the cohort results are not a reproduction of Figure 1.
- One seed, one learning rate, 500 steps, seven images. Nothing here speaks to the 15,000-iteration results, to SIREN's derivative quality, or to other tasks in the paper.

## Unrun

- The extension itself: `cd toolkit && python3 -m prt heavy -- <package>/environment/.venv/bin/python <package>/scripts/run_extension.py` (all 22 fits).
- The clean rerun of the extension.
- Seeds other than 0, learning rates other than 1e-4, the 256 by 256 cohort, and candidate ideas 2 to 4 of IDEAS.md.
