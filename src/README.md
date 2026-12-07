# src

- inr.py: the SIREN, folded SIREN and ReLU P.E. networks, a reimplementation of the image-fitting path of https://github.com/vsitzmann/siren (MIT, see THIRD_PARTY_NOTICES.md), CPU only.
- fit_one.py: fits one arm to one image for a fixed number of Adam steps and writes one result file with its PSNR curve.
- analysis.py: the kept share r per image, its mean, SD, 95 percent t-interval and the call, as PROTOCOL.md defines them.

These files are sealed in results/freeze.json; do not edit them. The runners in scripts/ call fit_one.py. To fit one image by hand, run `environment/.venv/bin/python src/fit_one.py --help` from the package folder.
