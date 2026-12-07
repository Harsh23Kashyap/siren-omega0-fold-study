# Findings

Paper: Implicit Neural Representations with Periodic Activation Functions (SIREN), by Sitzmann, Martel, Bergman, Lindell and Wetzstein, NeurIPS 2020, arXiv 2006.09661v1.

Question: in the image-fitting comparison of Figure 1, every network trains with Adam at learning rate 1e-4, but the released SIREN code multiplies every sine layer by omega_0 = 30 in the forward pass, so the effective Adam step of its sine layers is 30 times larger than the baselines' step. How much of SIREN's 500-step lead over ReLU with positional encoding (ReLU P.E.) is left when that factor is moved into the stored weights?

## Primary result

Label: actual local execution, 2026-12-02, under the protocol sealed before any cohort image was loaded (PROTOCOL.md, results/freeze.json).

With omega_0 folded into the stored weights and biases of every sine layer (the same function at initialization, learning rate 1e-4), SIREN kept a mean of 0.144 of its step-500 PSNR gap over ReLU P.E. across 7 of 7 cohort images, with 0 excluded (SD 0.214, 95 percent t-interval -0.054 to 0.342). The upper bound is under 0.5 and 6 of 7 images have a kept share under 0.5, so the pre-registered call is supported. In this setup, most of SIREN's 500-step lead over ReLU P.E. depends on the 30-fold effective step of its sine layers.

The kept share for one image is r = (P_folded minus P_relu) / (P_siren minus P_relu), where P is the PSNR at step 500 computed as in the upstream code (prediction clipped to [0, 1], data range 1).

| Image | SIREN (dB) | Folded SIREN (dB) | ReLU P.E. (dB) | r |
|---|---|---|---|---|
| astronaut | 42.55 | 24.27 | 24.60 | -0.02 |
| brick | 57.38 | 27.21 | 25.88 | 0.04 |
| cell | 46.45 | 39.04 | 27.94 | 0.60 |
| chelsea | 45.71 | 31.57 | 27.93 | 0.21 |
| coffee | 42.10 | 27.61 | 25.45 | 0.13 |
| grass | 60.78 | 25.26 | 24.48 | 0.02 |
| gravel | 63.59 | 25.05 | 23.86 | 0.03 |

Source: results/extension/summary.json, built from the 22 result files in results/extension/.

Precision: the protocol assumed a between-image SD of 0.2 and set 0.2 as the precision floor for the interval half-width. The observed SD was 0.214, which gives a half-width of 0.198, just under the floor. A slightly larger spread would have made the call inconclusive.

## Control

ReLU P.E. had the same images, steps, optimizer and learning rate as both SIREN arms. The standard SIREN beat it at step 500 on 7 of 7 images, by 16.64 dB (coffee) to 39.73 dB (gravel). The folded SIREN stayed above ReLU P.E. on 6 of 7 images. On astronaut it finished 0.33 dB below (24.27 against 24.60 dB).

Mechanism check, astronaut only: the folded SIREN with learning rate 30 times 1e-4 on its sine layers (1e-4 on the output layer) reached 42.34 dB, against 42.55 dB for the standard SIREN. The two are 0.22 dB apart, inside the 1 dB limit set in advance, so the protocol reads the drop on folding as a step-size effect.

Baseline, run before the extension on the development image only: on the 256 by 256 CC0 camera image with seed 0, SIREN reached 36.37 dB and ReLU P.E. 24.48 dB at step 500. The gap of 11.89 dB sits inside the 6.25 to 18.75 dB tolerance written before the run from a reading of Figure 1 (about 12.5 dB). Absolute PSNR is not compared with the paper because the photograph differs (BASELINE_FIDELITY.md).

## Checks on the result

- Separately implemented local validation: validate/validate_extension.py uses the standard library only and imports nothing from src/ or scripts/. From the 22 raw fit files it recomputed every per-image r, the mean, SD, interval, call and counts. 17 of 17 checks passed and 10 of 10 planted corruptions were rejected (results/extension-validation.json).
- Clean rerun: the same 22 fits, run again into a new folder with empty caches, matched the first run. 22 of 22 step-500 PSNR values were bitwise equal, and the mean r and the call were unchanged (results/rerun.json).

## What failed or went against the hypothesis

- No fit failed. 22 of 22 exited 0 with no NaN, and no image was excluded.
- Cell went the other way, with r 0.60: the folded SIREN reached 39.04 dB, against 46.45 dB for SIREN and 27.94 dB for ReLU P.E. The 6-of-7 rule allows one image over 0.5, so the call stands, but the effect is not uniform across images.
- The paper's photograph could not be used. scikit-image replaced it in version 0.18, so every image here differs from the one in Figure 1.
- Provenance caveat, baseline only: the model and fit scripts were edited while the baseline SIREN run was in progress. Reading the edit shows the SIREN path unchanged, but the version that run used was not hashed. The extension and the rerun ran from the sealed files.

## Limits

- The cohort ran at 128 by 128 pixels, a resolution the paper does not report, with one seed (0), one learning rate (1e-4) and 500 steps. The result is not a reproduction of Figure 1. It says nothing about the 15,000-iteration results, derivative quality or the paper's other tasks.
- The 7 images are scikit-image images picked by a fixed rule: CC0 or public domain in the docstring, alphabetical order, camera removed. The independent unit is the image.
- The folded arm removes the factor from every sine layer, the first one included. It does not separate the first-layer frequency factor from the hidden-layer factor that the supplement describes as a training speed-up.
- ReLU P.E. was not tuned. At 500 iterations the Figure 1 plot puts RBF-ReLU (about 22 dB) above ReLU P.E. (about 18 to 19 dB), so ReLU P.E. is not the strongest 500-step baseline.
- The supplement's "About omega_0" remark already says that the factor in all layers speeds up training because it "boosts gradients to the weight matrix W by the factor omega_0". This study measures how much of the 500-step gap that accounts for in this setup. It does not contradict a number the paper reports.
- The validator worked from the stored PSNR values. It did not recompute PSNR from pixels, because the fit files hold no predictions.

## Unrun

- r at steps 100 and 250 from the stored curves, a secondary measure in PROTOCOL.md. No script computes it yet.
- Seeds other than 0, learning rates other than 1e-4, the 256 by 256 cohort and the 15,000-iteration schedule.
- A ReLU P.E. with a tuned learning rate, a fold of the hidden layers only, and a comparison with each arm at its own tuned learning rate.
