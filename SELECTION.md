# Paper selection

Checked 2026-12-02. Rule for this package: shortlist at most two candidates and take the first one that passes the feasibility gate (CPU-only Apple laptop, free tools, pip code, public data, primary experiment plus its clean rerun in about 30 minutes). Candidate 1 passed, so no second candidate was assessed.

## Candidate 1: Implicit Neural Representations with Periodic Activation Functions (SIREN)

- Venue and year: NeurIPS 2020 (https://proceedings.neurips.cc/paper_files/paper/2020/hash/53c04118df112c13a8c34b38343b9c10-Abstract.html); arXiv 2006.09661v1, 17 June 2020.
- Authors: Vincent Sitzmann, Julien N. P. Martel, Alexander W. Bergman, David B. Lindell, Gordon Wetzstein. Wetzstein is the last (senior) author. The arXiv author block gives Stanford email addresses for all five authors, and OpenAlex lists Stanford University as the affiliation of all five.
- Open-access URL: https://arxiv.org/abs/2006.09661
- Code: https://github.com/vsitzmann/siren at commit 4df34baee3f0f9c8f351630992c1fe1f69114b5f (2020-07-28). License: MIT, "Copyright (c) 2020 Vincent Sitzmann", read from the LICENSE file.
- Data: the grayscale `camera` image shipped with scikit-image (`skimage.data.camera()`, 512 by 512). The current scikit-image docstring says "No copyright restrictions. CC0 by the photographer (Lav Varshney)" and notes that the image "was replaced due to copyright restrictions" in version 0.18. The repository pins scikit-image 0.16.2 in environment.yml, so the paper's Figure 1 used the earlier photograph, which scikit-image no longer ships. A run today fits a different photograph: absolute PSNR values will not match the paper, while the ranking of architectures and the size of the gaps can be compared.

### Feasibility gate

- Authorship: pass. Wetzstein is senior author; all authors were at Stanford.
- Access: pass. The PDF and the LaTeX source are public on arXiv.
- Artifact: pass. The image-fitting path is plain PyTorch: the short `Siren` implementation in `explore_siren.ipynb` (code cells 1 to 13) and the baselines in `modules.py` (`FCBlock`, `SingleBVPNet`, `PosEncodingNeRF`). No compiled extension is on this path. The repository's conda file targets Python 3.6 with CUDA 10.1, so the run needs a fresh pip environment (torch, torchvision, scikit-image, matplotlib) and the `.cuda()` calls replaced with CPU placement.
- Data: pass, with the image caveat above. The CC0 image installs with scikit-image; nothing to download separately.
- Compute fit: pass on an estimate, not a measurement. A 256 by 256 image gives 65,536 coordinates. One forward and backward pass of the 5-layer, 256-wide network over all of them is about 8e10 floating-point operations. At an assumed 100 to 300 GFLOP/s on the laptop CPU, that is 0.3 to 0.8 s per step, or about 2 to 7 minutes for 500 Adam steps per architecture. SIREN plus one baseline (ReLU with positional encoding) then takes at most about 14 minutes per run, under 30 minutes with the clean rerun. A third architecture fits only if the measured step time is near the low end. The paper's full schedule (512 by 512, 15,000 iterations) does not fit.
- Scale: pass. The authors' own notebook fits the 256 by 256 image for 500 steps (code cells 11 and 13). The zoomed panel of Figure 1 covers the first 500 iterations and already separates the architectures. Read off that plot, at 500 iterations SIREN is near 31 dB, RBF-ReLU near 22 dB, ReLU and ReLU P.E. near 18 to 19 dB, and Tanh near 15 dB. The paper reports no table for this experiment, so these are plot readings.

### Substance scores

- Scientific value, 24 of 30: the sine activation and its initialization scheme are the paper's core contribution, and image fitting is the paper's first test of them.
- Centrality, 23 of 25: Figure 1 is the paper's headline comparison, it is the first result in the paper, and neural fields is the first of three research areas featured on the lab home page.
- Headroom, 12 of 20: Figure 1 shows one curve per architecture with no seeds or spread, the supplement says hyperparameters "were not rigorously optimized", and the positional-encoding setting is stated two ways (see READ_COVERAGE.json, open questions). The method is old and widely followed up (for example WIRE at CVPR 2023), so a new angle must be narrow.
- Scale invariance, 12 of 15: the gap shows within 500 iterations at 256 by 256 in the authors' own setup; whether the gap at 500 steps predicts the gap at 15,000 is untested.
- Application and fit, 9 of 10: a small CPU experiment on a public image, in the professor's neural-representation area.
- Total: 80 of 100.

## Chosen paper

Chosen paper: Implicit Neural Representations with Periodic Activation Functions (Sitzmann, Martel, Bergman, Lindell, Wetzstein; NeurIPS 2020). Result to reproduce: the image-fitting comparison of Figure 1, SIREN against ReLU with positional encoding (other baselines only if the measured step time allows), on the 256 by 256 CC0 camera image for 500 Adam steps at learning rate 1e-4. It won because it was the first candidate checked and passed every gate check, with MIT-licensed pip-installable code, public data and a CPU-sized run.
