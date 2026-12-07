# Exposure ledger

Every look at data before the protocol seal, newest last.

| Date | Data | Arms | What was seen | Why |
|---|---|---|---|---|
| 2026-12-02 | camera, 256 by 256, seed 0 | siren, relu_pe | PSNR at steps 0 and 10 (results/dev-timing/) | step-time measurement |
| 2026-12-02 | camera, 256 by 256, seed 0 | siren, relu_pe | PSNR every 50 steps to step 500 (results/baseline/) | baseline fidelity, development slice |
| 2026-12-02 | camera, 128 by 128, seed 0 | siren, relu_pe | PSNR every 50 steps to step 500 (results/dev-slice/) | discriminating-power check at the cohort resolution |
| 2026-12-02 | synthetic 32 by 32 sine pattern, seed 1 | siren, siren_folded, siren_folded_x30 | PSNR after 5 steps, inside tests/test_study.py | unit test of the fold; not image data |

The camera image is the development slice. It is excluded from the evaluation cohort. No cohort image has been loaded or fitted. The folded arms have run only on the synthetic test pattern.
