# Ideas

Quick depth, 2026-12-02. Each candidate targets the image-fitting result of Figure 1.

## Candidates

1. Step-size ablation of omega_0. Move omega_0 into the stored weights of every sine layer (same function at initialization), train with the paper's Adam learning rate, and measure how much of SIREN's 500-step PSNR gap over ReLU P.E. remains. Mechanism: Adam's per-parameter step is about the learning rate, so the factor 30 in the forward pass multiplies the effective step of every sine layer by 30. Cost: one extra 500-step run per image.
2. Equal tuning for the control. Give ReLU P.E. and SIREN the same learning-rate grid (1e-4, 3e-4, 1e-3, 3e-3) chosen on the development image, then compare at 500 steps. Mechanism: the same step-size argument seen from the baseline side. Cost: four runs per arm on the development image plus the cohort runs; a higher learning rate for ReLU P.E. may also diverge, which would need its own handling rule.
3. Seed spread of the Figure 1 gap. Five seeds per arm on one image, reporting the spread of the 500-step gap. A robustness check with little new mechanism.
4. Positional-encoding setting. The paper states L = 7 in the text and L = 4 in the Figure 6 caption, and the code picks L by a Nyquist rule (6 at 256 pixels). Fit ReLU P.E. with L = 4, 6 and 7 to see whether the stated inconsistency moves the baseline curve.

## Novelty check

Not searched (quick depth). No citing papers or later work were searched for any candidate. The closest paper already met is the SIREN paper itself: its supplement ("About omega_0") says the factor in all layers accelerates training, which is the effect candidate 1 measures; it does not, in the pages read, report the ablation. WIRE (CVPR 2023) was noted at selection as a later activation comparison and was not read, so whether it or other work ran this ablation is unknown.

## Chosen hypothesis

Candidate 1, because it tests a stated mechanism with one extra run per image and its two main outcomes point in opposite directions.

- Hypothesis: on 128 by 128 grayscale images fitted for 500 Adam steps at learning rate 1e-4, a SIREN whose omega_0 is folded into its stored weights keeps less than half of the standard SIREN's PSNR gap over ReLU P.E. Kept share r = (PSNR folded minus PSNR ReLU P.E.) / (PSNR SIREN minus PSNR ReLU P.E.), at step 500, per image.
- Mechanism link: folding leaves the function at initialization unchanged and changes only the effective Adam step of the sine layers, by a factor of 30. A mechanism check confirms this: the folded SIREN with a 30 times larger learning rate on its sine layers should reproduce the standard SIREN within 1 dB.
- Outcomes that can be told apart: r below 0.5 with the 95 percent interval below 0.5 means the step size carries most of the early gap; interval above 0.5 means the activation carries most of it; interval inside 0.35 to 0.65 around 0.5 is a tie; anything else is inconclusive at this cohort size.
