"""Development-slice baseline: one arm, camera image, seed 0, 256 by 256, 500 Adam steps at lr 1e-4.

Writes results/baseline/<arm>-camera-s0.json (exclusive), a gzip receipt and one progress line.
Usage (from the package folder): python scripts/run_baseline.py --arm siren|relu_pe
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
    a = p.parse_args(argv)
    out_dir = os.path.join(PKG, "results", "baseline")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{a.arm}-camera-s0.json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    cmd = [sys.executable, os.path.join(PKG, "src", "fit_one.py"), "--arm", a.arm, "--image", "camera",
           "--seed", "0", "--lr", "1e-4", "--steps", "500", "--out", out]
    rec = run_with_receipt(cmd, os.path.join(out_dir, f"{a.arm}-camera-s0.receipt.json.gz"), cwd=PKG, timeout=3600,
                           inputs=[os.path.join(PKG, "src", "inr.py"), os.path.join(PKG, "src", "fit_one.py")])
    append_progress(os.path.join(out_dir, "progress.jsonl"),
                    {"arm": a.arm, "returncode": rec["returncode"], "seconds": rec["seconds"], "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
    print(rec["stdout"].strip() or rec["stderr"][-400:])
    return rec["returncode"] or 0


if __name__ == "__main__":
    sys.exit(main())
