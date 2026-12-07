# Feasibility

Checked 2026-12-02 on an Apple M4 Pro laptop (14 cores, CPU only), shared with other jobs: load average 327 at 02:17 local time.

## Tool versions

| Tool | Version | Source |
|---|---|---|
| Python | 3.11.15 | Homebrew python@3.11 |
| uv | 0.11.31 | Homebrew |
| torch | 2.15.0 (CPU, macOS arm64 wheel) | PyPI, pinned in environment/pyproject.toml |
| numpy | 2.4.6 | PyPI, pinned |
| scipy | 1.17.1 | PyPI, pinned |
| pillow | 13.0.0 | PyPI, pinned |
| scikit-image | 0.26.0 | PyPI, resolved by uv and fixed in environment/uv.lock |
| pytest | 9.2.0 | PyPI, pinned |

## Install commands used

From the package folder:

```
cd environment
UV_CACHE_DIR=../../../cache/uv uv lock --python python3.11
UV_CACHE_DIR=../../../cache/uv uv sync --frozen --python python3.11
```

Lockfile: environment/uv.lock, sha256 34394949581c43c4869720c6c60918d50bbabfd5966545fe1e65e5bd8eec8bfc. Project file: environment/pyproject.toml, sha256 40d6fb996dfbc408605a9f8f76b5e740f3ed4674d23632caf07ef740b1516ac3. No GPU, no compiled extension, no model weights, nothing larger than 100 MB inside the package (the environment lives in environment/.venv).

## Pinned inputs

All images ship inside the scikit-image 0.26.0 wheel (skimage/data/). License statements are quoted from the scikit-image docstrings.

| Image | Role | sha256 of the PNG | License statement |
|---|---|---|---|
| camera | development slice | b0793d2adda0fa6ae899c03989482bff9a42d3d5690fc7e3648f2795d730c23a | "No copyright restrictions. CC0 by the photographer (Lav Varshney)" |
| astronaut | evaluation cohort | 88431cd9653ccd539741b555fb0a46b61558b301d4110412b5bc28b5e3ea6cb5 | "No known copyright restrictions, released into the public domain." |
| brick | evaluation cohort | 7966caf324f6ba843118d98f7a07746d22f6a343430add0233eca5f6eaaa8fcf | CC0 (CC0Textures, Bricks25) |
| cell | evaluation cohort | 8d23a7fb81f7cc877cd09f330357fc7f595651306e84e17252f6e0a1b3f61515 | "This image is CC0, dedicated to the public domain." |
| chelsea | evaluation cohort | 596aa1e7cb875eb79f437e310381d26b338a81c2da23439704a73c4651e8c4bb | "No copyright restrictions. CC0 by the photographer (Stefan van der Walt)." |
| coffee | evaluation cohort | cc02f8ca188b167c775a7101b5d767d1e71792cf762c33d6fa15a4599b5a8de7 | "No copyright restrictions. CC0 by the photographer (Rachel Michetti)." |
| grass | evaluation cohort | b6b6022426b38936c43a4ac09635cd78af074e90f42ffa8227ac8b7452d39f89 | CC0 (CC0Textures) |
| gravel | evaluation cohort | c48615b451bf1e606fbd72c0aa9f8cc0f068ab7111ef7d93bb9b0f2586440c12 | CC0 (CC0Textures, Gravel04) |

Upstream code read, not copied: https://github.com/vsitzmann/siren at 4df34baee3f0f9c8f351630992c1fe1f69114b5f (MIT). src/inr.py reimplements its image-fitting path.

## Preflight results

- Tests: `environment/.venv/bin/python -m pytest -q tests`, 15 passed in 45.1 s.
- Timing pilot, 10 steps at 256 by 256 on the camera image: SIREN 15.1 s, ReLU P.E. 6.0 s, both with 10 threads under the load above. The 500-step runs that followed were faster per step, so the pilot overstated the cost.
- Baseline, 500 steps at 256 by 256: SIREN 131.4 s (0.26 s per step), ReLU P.E. 113.7 s (0.23 s per step), 10 threads (BASELINE_FIDELITY.md).
- Development runs at the cohort resolution, 500 steps at 128 by 128 on the camera image, run at the same time: SIREN 81.0 s (42.61 dB at step 500), ReLU P.E. 62.6 s (26.26 dB). Halving the side cut the time by 38 and 45 percent, not by three quarters. PROTOCOL.md, Costs, uses these numbers.
