"""Fit one image with one arm and write the PSNR curve to a new JSON file (refuses to overwrite)."""
import argparse
import json
import os
import platform
import sys
import time

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inr  # noqa: E402


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--arm", choices=inr.ARMS, required=True)
    p.add_argument("--image", default="camera")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--lr", type=float, default=1e-4)
    p.add_argument("--steps", type=int, default=500)
    p.add_argument("--side", type=int, default=inr.SIDE)
    p.add_argument("--threads", type=int, default=0)
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    if a.threads:
        torch.set_num_threads(a.threads)
    with open(a.out, "x") as f:
        target = inr.load_gray(a.image, a.side)
        model = inr.build(a.arm, a.seed, a.side)
        t0 = time.time()
        curve = inr.fit(model, target, a.lr, a.steps, param_groups=inr.param_groups(a.arm, model, a.lr))
        rec = {
            "arm": a.arm, "image": a.image, "seed": a.seed, "lr": a.lr, "steps": a.steps,
            "side": a.side, "seconds": round(time.time() - t0, 2), "threads": torch.get_num_threads(),
            "torch": torch.__version__, "python": platform.python_version(),
            "final_psnr": curve[-1]["psnr"], "curve": curve,
        }
        json.dump(rec, f, indent=1)
    print(json.dumps({k: rec[k] for k in ("arm", "image", "seed", "lr", "final_psnr", "seconds")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
