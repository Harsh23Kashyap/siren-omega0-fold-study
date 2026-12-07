# Claims

Every sentence and number meant for the site or the email, with its evidence label and the files that back it. claims.json holds the same entries in machine form; paths are relative to the package.

## C1 (actual local execution)

With omega_0 folded into the stored weights and biases of every sine layer (the same function at initialization, learning rate 1e-4), SIREN kept a mean of 0.144 of its step-500 PSNR gap over ReLU P.E. across 7 of 7 cohort images, with 0 excluded (SD 0.214, 95 percent t-interval -0.054 to 0.342).

Evidence: `results/extension/summary.json#/mean_r`, `results/extension/summary.json#/sd_r`, `results/extension/summary.json#/ci95`, `results/extension/summary.json#/n_images`, `results/extension/summary.json#/n_excluded`, `PROTOCOL.md#primary-endpoint`.

## C2 (actual local execution)

The upper bound is under 0.5 and 6 of 7 images have a kept share under 0.5, so the pre-registered call is supported. In this setup, most of SIREN's 500-step lead over ReLU P.E. depends on the 30-fold effective step of its sine layers.

Evidence: `results/extension/summary.json#/call`, `results/extension/summary.json#/below_half`, `results/extension/summary.json#/ci95/1`, `PROTOCOL.md#analysis-plan`.

## C3 (actual local execution)

Step-500 PSNR in dB, as SIREN, folded SIREN, ReLU P.E. and r: astronaut 42.55, 24.27, 24.60, -0.02; brick 57.38, 27.21, 25.88, 0.04; cell 46.45, 39.04, 27.94, 0.60; chelsea 45.71, 31.57, 27.93, 0.21; coffee 42.10, 27.61, 25.45, 0.13; grass 60.78, 25.26, 24.48, 0.02; gravel 63.59, 25.05, 23.86, 0.03.

Evidence: `results/extension/summary.json#/per_image`.

## C4 (actual local execution)

The protocol assumed a between-image SD of 0.2 and set 0.2 as the precision floor for the interval half-width. The observed SD was 0.214, which gives a half-width of 0.198, just under the floor.

Evidence: `results/extension/summary.json#/sd_r`, `results/extension/summary.json#/ci95`, `PROTOCOL.md#analysis-plan`.

## C5 (actual local execution)

The standard SIREN beat ReLU P.E. at step 500 on 7 of 7 images, by 16.64 dB (coffee) to 39.73 dB (gravel). The folded SIREN stayed above ReLU P.E. on 6 of 7 images. On astronaut it finished 0.33 dB below (24.27 against 24.60 dB).

Evidence: `results/extension/summary.json#/per_image/coffee/gap_db`, `results/extension/summary.json#/per_image/gravel/gap_db`, `results/extension/summary.json#/per_image/astronaut`.

## C6 (actual local execution)

Mechanism check, astronaut only: the folded SIREN with learning rate 30 times 1e-4 on its sine layers (1e-4 on the output layer) reached 42.34 dB, against 42.55 dB for the standard SIREN. The two are 0.22 dB apart, inside the 1 dB limit set in advance.

Evidence: `results/extension/summary.json#/mechanism_check`, `results/extension/siren_folded_x30-astronaut-s0.json`.

## C7 (actual local execution)

Cell went the other way, with r 0.60: the folded SIREN reached 39.04 dB, against 46.45 dB for SIREN and 27.94 dB for ReLU P.E.

Evidence: `results/extension/summary.json#/per_image/cell`.

## C8 (actual local execution)

On the 256 by 256 CC0 camera image with seed 0, SIREN reached 36.37 dB and ReLU P.E. 24.48 dB at step 500. The gap of 11.89 dB sits inside the 6.25 to 18.75 dB tolerance written before the run from a reading of Figure 1 (about 12.5 dB).

Evidence: `results/baseline/siren-camera-s0.json`, `results/baseline/relu_pe-camera-s0.json`, `BASELINE_FIDELITY.md#verdict`.

## C9 (separately implemented local validation)

From the 22 raw fit files, a validator written separately from the experiment code recomputed every per-image r, the mean, SD, interval, call and counts. 17 of 17 checks passed and 10 of 10 planted corruptions were rejected.

Evidence: `results/extension-validation.json#/passed`, `results/extension-validation.json#/checks`, `results/extension-validation.json#/corruption_tests`, `validate/validate_extension.py`.

## C10 (clean rerun)

A clean rerun of the same 22 fits matched the first run: 22 of 22 step-500 PSNR values were bitwise equal, and the mean r and the call were unchanged.

Evidence: `results/rerun.json#/matched`, `results/rerun.json#/detail/final_psnr_bitwise_equal`, `results/rerun.json#/detail/rerun`.

## C11 (locally frozen)

The cohort ran at 128 by 128 pixels, a resolution the paper does not report, with one seed (0), one learning rate (1e-4) and 500 steps, on 7 scikit-image images that differ from the photograph in Figure 1. The result is not a reproduction of Figure 1.

Evidence: `PROTOCOL.md#validation-scope`, `PROTOCOL.md#evaluation-cohort`, `results/freeze.json`.

## C12 (actual local execution)

The supplement's "About omega_0" remark already says that the factor in all layers speeds up training because it "boosts gradients to the weight matrix W by the factor omega_0". This study measures how much of the 500-step gap that accounts for in this setup. It does not contradict a number the paper reports.

Evidence: `GAP.md#demonstrated`, `results/extension/summary.json#/mean_r`.

## C13 (unrun)

Not run: r at steps 100 and 250, seeds other than 0, learning rates other than 1e-4, the 256 by 256 cohort, the 15,000-iteration schedule, a ReLU P.E. with a tuned learning rate, a fold of the hidden layers only, and a comparison with each arm at its own tuned learning rate.

Evidence: `PROTOCOL.md#unrun`, `PROTOCOL.md#secondary-measures`.
