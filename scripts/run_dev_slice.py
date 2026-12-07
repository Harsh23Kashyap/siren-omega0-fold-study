"""Development-slice run before the seal: one baseline arm on the camera image at a chosen side, seed 0, 500 steps.

Writes results/dev-slice/<arm>-camera-<side>-s0.json (exclusive), a gzip receipt and one progress line.
Usage (from the package folder): python scripts/run_dev_slice.py --arm siren|relu_pe --side 128
"""
import argparse
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt.integrity import append_progress, run_with_receipt  # noqa: E402


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--arm", choices=("siren", "relu_pe"), required=True)
    p.add_argument("--side", type=int, required=True)
    a = p.parse_args(argv)
    out_dir = os.path.join(PKG, "results", "dev-slice")
    os.makedirs(out_dir, exist_ok=True)
    stem = f"{a.arm}-camera-{a.side}-s0"
    out = os.path.join(out_dir, stem + ".json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    src = [os.path.join(PKG, "src", n) for n in ("inr.py", "fit_one.py")]
    cmd = [sys.executable, src[1], "--arm", a.arm, "--image", "camera", "--seed", "0", "--lr", "1e-4",
           "--steps", "500", "--side", str(a.side), "--out", out]
    rec = run_with_receipt(cmd, os.path.join(out_dir, stem + ".receipt.json.gz"), cwd=PKG, timeout=3600, inputs=src)
    append_progress(os.path.join(out_dir, "progress.jsonl"),
                    {"arm": a.arm, "side": a.side, "returncode": rec["returncode"], "seconds": rec["seconds"],
                     "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
    print(rec["stdout"].strip() or rec["stderr"][-400:])
    return rec["returncode"] or 0


if __name__ == "__main__":
    sys.exit(main())
