"""Sealed extension run for PROTOCOL.md. Refuses to start if the seal check fails or results/extension exists.

Usage (from the package folder, through prt heavy): python scripts/run_extension.py
"""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
sys.path.insert(0, os.path.join(PKG, "src"))
from prt.integrity import append_progress, check_seal, open_new, run_with_receipt  # noqa: E402

COHORT = ("astronaut", "brick", "cell", "chelsea", "coffee", "grass", "gravel")
ARMS = ("siren", "siren_folded", "relu_pe")
MECH_ARM = "siren_folded_x30"
SIDE, STEPS, LR, SEED = 128, 500, 1e-4, 0


def preflight(pkg):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal at results/freeze.json"]
    problems = check_seal(pkg)
    if os.path.exists(os.path.join(pkg, "results", "extension")):
        problems.append("results/extension already exists; first results are never overwritten")
    return problems


def plan():
    runs = [(image, arm) for image in COHORT for arm in ARMS]
    return runs + [(COHORT[0], MECH_ARM)]


def main(pkg=PKG):
    problems = preflight(pkg)
    if problems:
        sys.exit("refusing to run: " + "; ".join(problems))
    out_dir = os.path.join(pkg, "results", "extension")
    os.mkdir(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    finals, outputs, worst = {}, [], 0
    for image, arm in plan():
        stem = f"{arm}-{image}-s{SEED}"
        out = os.path.join(out_dir, stem + ".json")
        cmd = [sys.executable, os.path.join(pkg, "src", "fit_one.py"), "--arm", arm, "--image", image, "--seed", str(SEED),
               "--lr", str(LR), "--steps", str(STEPS), "--side", str(SIDE), "--out", out]
        rec = run_with_receipt(cmd, os.path.join(out_dir, stem + ".receipt.json.gz"), cwd=pkg, timeout=3600)
        append_progress(progress, {"image": image, "arm": arm, "returncode": rec["returncode"], "seconds": rec["seconds"],
                                   "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
        if rec["returncode"] != 0:
            worst = rec["returncode"] or 1
            continue
        finals.setdefault(image, {})[arm] = json.load(open(out))["final_psnr"]
        outputs.append(os.path.relpath(out, pkg))
    import analysis

    complete = {k: v for k, v in finals.items() if all(a in v for a in ARMS)}
    mech = (finals.get(COHORT[0], {}).get(MECH_ARM, float("nan")), finals.get(COHORT[0], {}).get("siren", float("nan")))
    summary = analysis.summarize(complete, mech)
    summary["missing_images"] = [c for c in COHORT if c not in complete]
    with open_new(os.path.join(out_dir, "summary.json"), "x") as f:
        json.dump(summary, f, indent=1)
    outputs.append("results/extension/summary.json")
    with open_new(os.path.join(pkg, "results", "extension-run.json"), "x") as f:
        json.dump({"ran": True, "exit_code": worst, "failure_kept": worst != 0, "outputs": outputs,
                   "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S")}, f, indent=1)
    print(json.dumps({k: summary.get(k) for k in ("mean_r", "ci95", "call", "mechanism_check")}))
    return worst


if __name__ == "__main__":
    sys.exit(main())
