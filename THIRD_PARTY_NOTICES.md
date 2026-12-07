# Third-party notices

## SIREN code (MIT)

src/inr.py reimplements the image-fitting path of https://github.com/vsitzmann/siren at commit 4df34baee3f0f9c8f351630992c1fe1f69114b5f: the Siren class of explore_siren.ipynb and FCBlock, PosEncodingNeRF and init_weights_normal of modules.py. No upstream file is copied verbatim. The upstream license:

```
MIT License

Copyright (c) 2020 Vincent Sitzmann

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Images

The runs load images from the scikit-image data module. PROTOCOL.md lists the cohort and the rule that picked it: only images whose docstring says CC0 or public domain. The results and the site store PSNR values only, no image pixels. scikit-image itself is BSD-3-Clause.

## Design review method: Unslop (CC BY 4.0)

website/UI-SPEC.md and website/UNSLOP_REVIEW.md apply the audit and passes of Unslop by Damir Sokolovsky (https://github.com/heydamir/unslop, commit 620163e, https://x.com/heydamir), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). The review paraphrases its sign list; no Unslop file is copied.

## Site build tools

The site is built with Vite (MIT) and TypeScript (Apache-2.0), installed as development dependencies from npm. The built files in website/dist/ contain this package's own code plus the small module-preload helper that Vite adds (MIT). Fonts are not bundled; the page asks for Sukhumvit Set and PT Mono from the visitor's system.
