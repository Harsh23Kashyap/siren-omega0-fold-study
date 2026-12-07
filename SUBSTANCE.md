# Substance

## What an expert learns

In SIREN's 500-step image fit at learning rate 1e-4, moving omega_0 = 30 into the stored weights (the same function at initialization) leaves a mean of 0.144 of SIREN's PSNR gap over ReLU P.E. across 7 images (95 percent interval -0.054 to 0.342), and a 30 times larger step on the folded sine layers brings astronaut back to within 0.22 dB of SIREN, so most of the early lead in this setup depends on the effective step size that the forward-pass factor gives the sine layers.

## Strongest objection

The supplement already says the factor in all layers speeds up training, and the mechanism check shows that a folded SIREN given a 30 times larger step matches SIREN again. So the result speaks to the paper's equal-learning-rate comparison, not to what a sine network can reach in 500 steps: the comparison an expert would want, each arm at its own tuned learning rate, was not run, ReLU P.E. was not tuned either, and the fold also covers the first layer, so the first-layer frequency factor and the hidden-layer factor are not separated. The evidence is also narrow: 7 images at 128 by 128, one seed, a half-width of 0.198 against a 0.2 floor, and one image (cell, r 0.60) against the trend.

## Auditor verdict

Accept, written 2026-12-02 by a reviewer who did not build the study. 13 of 13 claims trace to their result files or protocol sections, a separately written validator passed 17 of 17 checks and rejected 10 of 10 planted corruptions, and a clean rerun gave bitwise-equal step-500 PSNR on 22 of 22 fits. The result holds for the setting it names: 500 Adam steps at learning rate 1e-4, 7 images at 128 by 128, seed 0. It measures how much of the Figure 1 lead at equal learning rate depends on the step size that omega_0 gives the sine layers, and it contradicts no number the paper reports. It says nothing about SIREN against ReLU P.E. when each arm has its own tuned learning rate, because that comparison was not run. The interval half-width of 0.198 meets the protocol's 0.2 floor with little room, and one of 7 images (cell, r 0.60) goes against the trend, so the estimate of 0.144 is coarse even though the call is clear.
