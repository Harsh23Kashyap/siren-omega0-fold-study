# Data and licenses

## Data

All images come from the scikit-image data module (installed with scikit-image 0.26.0 from uv.lock); nothing is downloaded separately. PROTOCOL.md gives the selection rule: only bundled 2-D images whose docstring states CC0 or public domain.

- Development slice: camera (`skimage.data.camera()`), docstring "No copyright restrictions. CC0 by the photographer (Lav Varshney)". scikit-image replaced the earlier photograph in version 0.18, so this is not the image in the paper's Figure 1.
- Evaluation cohort: astronaut, brick, cell, chelsea, coffee, grass, gravel (7 images), each with a CC0 or public-domain statement in its scikit-image docstring.
- What this package stores: PSNR values, training curves at 11 checkpoints per fit and run receipts. No image pixels are stored in results/ or on the site.

## Paper

Implicit Neural Representations with Periodic Activation Functions, arXiv 2006.09661v1 (https://arxiv.org/abs/2006.09661). The PDF and LaTeX source were read locally and are not redistributed. Figure numbers and plot readings are cited, not copied.

## Code

- This package's code (src/, scripts/, tests/, validate/, website/): MIT, see LICENSE.
- src/inr.py reimplements the image-fitting path of https://github.com/vsitzmann/siren at commit 4df34baee3f0f9c8f351630992c1fe1f69114b5f, which is MIT licensed (Copyright (c) 2020 Vincent Sitzmann). No upstream file is copied verbatim. The notice is in THIRD_PARTY_NOTICES.md.

## Dependencies (installed, not redistributed)

License fields as read from the installed package metadata in environment/.venv:

- torch 2.15.0: Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND ISC AND MIT AND Zlib
- numpy 2.4.6: BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0
- scipy 1.17.1: BSD-style license text (Enthought and SciPy Developers copyright)
- pillow 13.0.0: MIT-CMU
- scikit-image 0.26.0: BSD-3-Clause, as THIRD_PARTY_NOTICES.md records
- pytest 9.2.0: MIT
- Site build: Vite (MIT) and TypeScript (Apache-2.0), development dependencies from npm.
