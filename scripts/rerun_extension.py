"""Clean rerun of the sealed extension plan into a new directory, with bytecode and caches off.

Runs the same 22 fits as PROTOCOL.md (same order, arguments, interpreter and lockfile) through
src/fit_one.py in subprocesses. It computes no endpoint; validate/validate_extension.py compares.

Usage (through prt heavy): environment/.venv/bin/python -B scripts/rerun_extension.py results/rerun-1
"""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt.integrity import append_progress, check_seal, open_new, run_with_receipt, sha256_file  # noqa: E402

COHORT = ("astronaut", "brick", "cell", "chelsea", "coffee", "grass", "gravel")
ARMS = ("siren", "siren_folded", "relu_pe")
MECH = ("astronaut", "siren_folded_x30")
SIDE, STEPS, LR, SEED = 128, 500, 1e-4, 0


def main(rel_out):
    problems = check_seal(PKG)
    out_dir = os.path.join(PKG, rel_out)
    if problems:
        sys.exit("refusing to run: " + "; ".join(problems))
    os.mkdir(out_dir)
    # an empty pycache prefix plus -B means no bytecode is read or written, for site-packages too
    nocache = os.path.join(out_dir, "nocache")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=os.path.join(nocache, "pycache"),
               XDG_CACHE_HOME=os.path.join(nocache, "xdg"), TORCH_HOME=os.path.join(nocache, "torch"),
               MPLCONFIGDIR=os.path.join(nocache, "mpl"))
    os.makedirs(nocache)
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    runs = [(image, arm) for image in COHORT for arm in ARMS] + [MECH]
    codes = {}
    for image, arm in runs:
        stem = f"{arm}-{image}-s{SEED}"
        cmd = [sys.executable, "-B", os.path.join(PKG, "src", "fit_one.py"), "--arm", arm, "--image", image,
               "--seed", str(SEED), "--lr", str(LR), "--steps", str(STEPS), "--side", str(SIDE),
               "--out", os.path.join(out_dir, stem + ".json")]
        rec = run_with_receipt(cmd, os.path.join(out_dir, stem + ".receipt.json.gz"), cwd=PKG, timeout=3600, env=env)
        append_progress(os.path.join(out_dir, "progress.jsonl"), {"image": image, "arm": arm, "returncode": rec["returncode"],
                                                                 "seconds": rec["seconds"], "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
        codes[stem] = rec["returncode"]
    left = sorted(os.path.relpath(os.path.join(d, f), out_dir) for d, _, fs in os.walk(nocache) for f in fs)
    record = {"out_dir": rel_out, "started": started, "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
              "interpreter": os.path.relpath(sys.executable, PKG), "interpreter_flags": "-B",
              "dont_write_bytecode": sys.dont_write_bytecode,
              "env": {k: os.path.relpath(env[k], PKG) if os.path.isabs(env[k]) else env[k]
                      for k in ("PYTHONDONTWRITEBYTECODE", "PYTHONPYCACHEPREFIX", "XDG_CACHE_HOME", "TORCH_HOME", "MPLCONFIGDIR")},
              "uv_lock_sha256": sha256_file(os.path.join(PKG, "environment", "uv.lock")), "seal_problems": problems,
              "returncodes": codes, "files_left_in_nocache": left}
    with open_new(os.path.join(out_dir, "run.json"), "x") as f:
        json.dump(record, f, indent=1)
    return 0 if all(c == 0 for c in codes.values()) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "results/rerun-1"))
