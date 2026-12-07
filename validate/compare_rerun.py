"""Compare the clean rerun with the first run by the PROTOCOL.md rerun tolerance (standard library only).

Rule: every step-500 PSNR within 0.1 dB of the first run, mean r within 0.02, call unchanged.
Exact equality of every PSNR value is reported alongside. Imports nothing from src/ or scripts/.

Usage: python3 -B validate/compare_rerun.py results/rerun-1      (writes results/rerun.json)
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_extension as v  # noqa: E402

TOL = {"final_psnr_db": 0.1, "mean_r": 0.02, "call": "unchanged"}
EXACT_FIELDS = ("arm", "image", "seed", "lr", "steps", "side", "threads", "torch", "python")


def main(rerun_rel="results/rerun-1", out_rel="results/rerun.json"):
    first, again = v.load("results/extension"), v.load(rerun_rel, with_summary=False)
    checks, rc2 = v.run_checks(again, compare_summary=False)
    _, rc1 = v.run_checks(first)
    run = json.load(open(os.path.join(v.PKG, rerun_rel, "run.json")))
    seal_lock = json.load(open(os.path.join(v.PKG, "results", "freeze.json")))["files"]["environment/uv.lock"]
    differences, compared = [], []
    for c in checks:
        if not c["ok"]:
            differences.append(f"rerun integrity check failed: {c['name']} ({c['detail']})")
    exact, worst_final, worst_curve = 0, 0.0, 0.0
    for k in sorted(first["fits"]):
        a, b = first["fits"][k], again["fits"].get(k)
        compared.append(f"{k}.final_psnr")
        if b is None:
            differences.append(f"{k}: missing in rerun")
            continue
        d = abs(a["final_psnr"] - b["final_psnr"])
        worst_final = max(worst_final, d)
        exact += a["final_psnr"] == b["final_psnr"]
        worst_curve = max([worst_curve] + [abs(x["psnr"] - y["psnr"]) for x, y in zip(a["curve"], b["curve"])])
        if not d <= TOL["final_psnr_db"]:
            differences.append(f"{k}.final_psnr differs by {d} dB")
        for f in EXACT_FIELDS:
            if a.get(f) != b.get(f):
                differences.append(f"{k}.{f}: {a.get(f)} vs {b.get(f)}")
    compared += [f"<fit>.{f} (exact)" for f in EXACT_FIELDS] + ["mean_r", "call", "mechanism_check.passed"]
    if rc2 is None:
        differences.append("endpoint not computable from the rerun files")
    else:
        if not abs(rc1["mean_r"] - rc2["mean_r"]) <= TOL["mean_r"]:
            differences.append(f"mean_r {rc1['mean_r']} vs {rc2['mean_r']}")
        if rc1["call"] != rc2["call"]:
            differences.append(f"call {rc1['call']} vs {rc2['call']}")
        if rc1["mechanism"]["passed"] != rc2["mechanism"]["passed"]:
            differences.append("mechanism check outcome changed")
    if run.get("files_left_in_nocache"):
        differences.append(f"files written to the empty cache prefix: {run['files_left_in_nocache']}")
    if run.get("uv_lock_sha256") != seal_lock or run.get("seal_problems"):
        differences.append("environment lockfile or seal differs from results/freeze.json")
    rec = {
        "label": "clean rerun",
        "environment": ("the sealed environment/.venv (Python 3.11.15, torch 2.15.0, uv.lock as sealed), no rebuild; "
                        "python -B with PYTHONDONTWRITEBYTECODE=1 and an empty PYTHONPYCACHEPREFIX, so no bytecode was read or "
                        "written; XDG_CACHE_HOME, TORCH_HOME and MPLCONFIGDIR pointed at empty folders"),
        "commands": ["cd ../../toolkit && PYTHONDONTWRITEBYTECODE=1 python3 -B -m prt heavy -- "
                     "./environment/.venv/bin/python -B "
                     "./scripts/rerun_extension.py results/rerun-1",
                     "python3 -B validate/compare_rerun.py results/rerun-1"],
        "rerun_dir": rerun_rel, "started": run.get("started"), "finished": run.get("finished"),
        "fits": f"{len(again['fits'])} of {len(first['fits'])}",
        "compared": compared,
        "excluded_fields": ["seconds (fit and receipt)", "progress at timestamps", "receipt cmd (adds -B, new output path)"],
        "tolerances": TOL,
        "matched": not differences,
        "differences": differences,
        "detail": {"final_psnr_bitwise_equal": f"{exact} of {len(first['fits'])}", "max_abs_final_psnr_diff_db": worst_final,
                   "max_abs_curve_psnr_diff_db": worst_curve,
                   "first": {"mean_r": rc1["mean_r"], "ci95": rc1["ci95"], "call": rc1["call"]},
                   "rerun": None if rc2 is None else {"mean_r": rc2["mean_r"], "ci95": rc2["ci95"], "call": rc2["call"],
                                                      "mechanism_abs_diff_db": rc2["mechanism"]["abs_diff_db"]},
                   "rerun_integrity_checks": f"{sum(c['ok'] for c in checks)} of {len(checks)} passed"},
    }
    assert all(math.isfinite(x) for x in (worst_final, worst_curve))
    with open(os.path.join(v.PKG, out_rel), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "differences": differences, **rec["detail"]}, indent=1))
    return 0 if rec["matched"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
