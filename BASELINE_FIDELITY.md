# Baseline fidelity

Reported, Ours and Tolerance were written on 2026-12-02 before the 500-step baseline ran. Before that, two 10-step timing runs (one per arm) were made on the same image; they are logged in results/exposure-ledger.md.

## Reported

- Source: Figure 1 of arXiv 2006.09661v1 (page 3), the zoomed panel of PSNR against iterations 0 to 500, image fitting of the grayscale cameraman photograph.
- Read off the plot (the paper gives no table for this experiment): at 500 iterations SIREN is near 31 dB and ReLU P.E. near 18 to 19 dB, a gap of about 12 to 13 dB. Midpoint used below: 12.5 dB.
- Ordering at 500 iterations: SIREN above ReLU P.E.
- One curve per architecture, no seeds or spread reported.

## Ours

| Setting | Paper or upstream code | This baseline |
|---|---|---|
| Image | cameraman photograph shipped with scikit-image 0.16.2 (pinned in environment.yml) | the CC0 replacement `camera` image of scikit-image 0.26.0, a different photograph |
| Resolution | 256 by 256 in explore_siren.ipynb; 512 by 512 in train_img.py; caption states neither | 256 by 256, PIL bilinear resize of the 512 by 512 image |
| Pixel range | Normalize(0.5, 0.5), so [-1, 1] | same |
| SIREN | notebook `Siren`: 4 sine layers of 256 (omega_0 = 30 in every sine layer), linear output | reimplemented in src/inr.py with the same initialization bounds |
| ReLU P.E. | `SingleBVPNet(type='relu', mode='nerf')`, Kaiming normal weights, Nyquist rule for L | same; L = 6 at 256 pixels (the text says L = 7, the Figure 6 caption says L = 4) |
| Optimizer | Adam, lr 1e-4, all pixels every step | same, 500 steps |
| PSNR | utils.write_psnr: map to [0, 1], clip the prediction, data range 1 | same formula |
| Hardware | GPU | Apple M4 Pro CPU, torch 2.15.0, float32, shared with other jobs |
| Seeds | one run, seed not stated | one run, seed 0 |

## Tolerance

Stated before running:

1. Ordering: SIREN PSNR at step 500 is above ReLU P.E. PSNR at step 500. If not, the baseline fails.
2. Gap: PSNR(SIREN) minus PSNR(ReLU P.E.) at step 500 lies between 6.25 and 18.75 dB, that is the 12.5 dB plot reading plus or minus 50 percent. The band is wide because the photograph differs and the reading comes from a plot.
3. Absolute PSNR is not compared, because the ground-truth photograph differs.

## Verdict

Filled in 2026-12-02 after both runs finished (label: actual local execution, development slice only).

| Arm | PSNR at step 500 | Seconds for 500 steps | Result file |
|---|---|---|---|
| SIREN | 36.37 dB | 131.4 | results/baseline/siren-camera-s0.json |
| ReLU P.E. | 24.48 dB | 113.7 | results/baseline/relu_pe-camera-s0.json |

- Ordering: SIREN above ReLU P.E. at step 500. Within tolerance (check 1).
- Gap: 11.89 dB, inside the 6.25 to 18.75 dB band and 0.6 dB below the 12.5 dB plot reading. Within tolerance (check 2).
- Absolute values are higher than the plot readings (about 31 and 18 to 19 dB). They are not compared, because the photograph differs (check 3).
- Verdict: within tolerance. The pipeline shows the paper's ordering and a gap of the reported size at 500 steps, on one image and one seed. It says nothing about spread across seeds or images.
- Provenance caveat: src/inr.py and src/fit_one.py were edited while the SIREN run was in progress, to add a `--side` option (default 256) and the `siren_folded_x30` arm. The receipts hash the files after each run finished, so the hashes they record (inr.py 23523b5f, fit_one.py aeb9b5fc) are of the edited files. The ReLU P.E. run started after the edit and used them. The SIREN run used the earlier version; by reading the edit, the siren path at side 256 (image loading, initialization order, training loop) is unchanged, but that earlier version was not hashed.
