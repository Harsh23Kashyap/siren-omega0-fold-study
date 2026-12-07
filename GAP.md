# Gap

Paper: Implicit Neural Representations with Periodic Activation Functions (SIREN), arXiv 2006.09661v1. Written 2026-12-02 at quick depth from the pages listed in READ_COVERAGE.json, plus the supplement subsection "About omega_0" (supplement_remarks.tex, lines 13 to 19 of the LaTeX source), read at this stage because it bears on the weakness below.

## Demonstrated

- Figure 1 (page 3) fits one grayscale cameraman photograph with five 5-layer MLPs (ReLU, Tanh, ReLU P.E., RBF-ReLU, SIREN), all trained with Adam at learning rate 1e-4 on every pixel at every step. Read off the zoomed plot, at 500 iterations SIREN is near 31 dB and ReLU P.E. near 18 to 19 dB; at 15,000 iterations about 50 dB against 39 to 40 dB.
- Data: the cameraman photograph shipped with scikit-image 0.16.2, which scikit-image has since replaced. One run per architecture, no seed or spread.
- Assumptions: one learning rate for every architecture, chosen by "random experimentation in the range of [1e-6, 1e-4]" and "not rigorously optimized" (supplement 6.4, page 26); omega_0 = 30.
- In the released code every sine layer computes sin(30 * (W x + b)) with hidden weights drawn 30 times smaller than the paper's U(-sqrt(6/n), sqrt(6/n)). The supplement says this factor in all layers is a deliberate choice that speeds up training, because it "boosts gradients to the weight matrix W by the factor omega_0".

## Reproducible here

- The 256 by 256, 500-step image fit for SIREN and ReLU P.E. on CPU: SIREN took 131 s for 500 steps on this laptop (results/baseline/siren-camera-s0.json).
- Images: the CC0 replacement camera photograph and other images bundled with scikit-image 0.26.0 whose docstrings state CC0 or public domain.
- Not reproducible here: the original photograph (no longer shipped), and the 15,000-iteration schedule for many images (about 66 minutes per SIREN run at the measured rate).

## Weakness

Figure 1 compares architectures at one Adam learning rate, but the SIREN in the code does not take the same step as the baselines. Both start with hidden weights of the same spread: SIREN's effective weights 30W have standard deviation sqrt(2/n), as do ReLU P.E.'s Kaiming normal weights (0.088 at n = 256). Adam moves each stored parameter by roughly the learning rate per step whatever the gradient scale, so SIREN's effective hidden weights move by about 30 times the learning rate while ReLU P.E.'s move by the learning rate. The 500-step ranking therefore mixes two causes: the sine activation and a 30-fold larger effective step. The supplement names the speed-up but, in the pages read, reports no run that removes it, and no baseline receives an equal step. With one run per curve, the size of either cause is unknown.

## Prior work

- The paper itself: the supplement's "About omega_0" states that the factor speeds training. In the pages read, no ablation separates it from the activation. The rest of the supplement was searched only for hyperparameters, so an ablation elsewhere in it cannot be ruled out.
- Later work: not searched (quick depth). The closest paper met so far is WIRE (CVPR 2023), noted at selection as a later activation comparison; it was not read.

## Outcomes

- Useful: the folded SIREN (same function at initialization, omega_0 moved into the stored weights, so no 30-fold step) keeps less than half of SIREN's 500-step gap over ReLU P.E. That would mean most of the early ranking in Figure 1 comes from the effective step size. Also useful: it keeps more than half, which would mean the sine activation carries most of the advantage even at an equal step.
- Tie: the 95 percent interval of the kept share lies within 0.35 to 0.65 and contains 0.5.
- Failure: the mechanism check fails (the folded SIREN with a 30 times larger step on its sine layers does not reproduce SIREN within 1 dB), so folding changed more than the step size; or SIREN does not beat ReLU P.E. by at least 1 dB on two or more cohort images, so the share is undefined.
