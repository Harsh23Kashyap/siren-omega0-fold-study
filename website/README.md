# website

The static site for this study: one case viewer over the 7 cohort images, with the PSNR record of the selected image, a second image to compare and a JSON case record to download.

```
npm ci
npm run build
npm run check
npm run preview
```

- `npm run build` runs build/project_data.py (reads only files that the validation hashed and writes public/data.json), then Vite, into dist/.
- `npm run check` runs build/check_projection.py against results/. Expected: `projection check PASS`.
- `python3 tools/check_export.py <case record>` checks a downloaded case record against data.json.
- `SITE_BASE` sets the base path at build time (default `./`). Preview binds 127.0.0.1.

UI-SPEC.md holds the design decisions, palette.json the colours, UNSLOP_REVIEW.md the design review.
