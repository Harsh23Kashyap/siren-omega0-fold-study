# validate

Standard library only; nothing here imports src/ or scripts/.

- validate_extension.py [output path]: recomputes every per-image r, the mean, SD, interval, call and counts from the raw fit files in results/extension/, checks identities, plan order, receipts and seal hashes, and rejects 10 planted corruptions. Expected: `"passed": true`.
- compare_rerun.py [rerun folder] [output path]: compares a rerun folder with results/extension/ by the PROTOCOL.md rule (every step-500 PSNR within 0.1 dB, mean r within 0.02, call unchanged). Expected for results/rerun-1: `"matched": true`.

Both refuse to overwrite an existing output file, so pass a new path, for example `"$(mktemp -d)/extension-validation.json"`.
