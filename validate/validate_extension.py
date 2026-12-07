"""Separately implemented validation of the sealed extension run (standard library only).

Reads the raw fit files, receipts and progress lines, recomputes the primary endpoint of PROTOCOL.md
(r = (P_folded - P_relu) / (P_siren - P_relu) per image, mean, 95 percent t-interval, call) and every
reported count, checks identities, the cohort split and hashes, then plants corruptions that must fail.
It imports nothing from src/ or scripts/.

Usage: python3 -B validate/validate_extension.py            (writes results/extension-validation.json)
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COHORT = ("astronaut", "brick", "cell", "chelsea", "coffee", "grass", "gravel")
DEV_SLICE = ("camera",)
ARMS = ("siren", "siren_folded", "relu_pe")
MECH = ("astronaut", "siren_folded_x30")
PLAN = [(i, a) for i in COHORT for a in ARMS] + [MECH]
SEED, LR, STEPS, SIDE = 0, 1e-4, 500, 128
CURVE_STEPS = list(range(0, STEPS + 1, 50))
# Stage-9 notes (CONTINUATION.md), as written there, rounded
REPORTED = {"mean_r": (0.144, 3), "sd_r": (0.214, 3), "ci_lo": (-0.054, 3), "ci_hi": (0.342, 3), "half_width": (0.198, 3),
            "x30": (42.34, 2), "x30_gap": (0.22, 2), "fits_ok": 22, "below_half": 6, "folded_above_relu": 6, "excluded": 0,
            "per_image": {"astronaut": (42.55, 24.27, 24.60, -0.02), "brick": (57.38, 27.21, 25.88, 0.04),
                          "cell": (46.45, 39.04, 27.94, 0.60), "chelsea": (45.71, 31.57, 27.93, 0.21),
                          "coffee": (42.10, 27.61, 25.45, 0.13), "grass": (60.78, 25.26, 24.48, 0.02),
                          "gravel": (63.59, 25.05, 23.86, 0.03)}}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def stem(image, arm):
    return f"{arm}-{image}-s{SEED}"


def load(run_dir, with_summary=True):
    d = os.path.join(PKG, run_dir)
    names = sorted(f for f in os.listdir(d) if f.endswith(f"-s{SEED}.json"))
    b = {"dir": run_dir, "fits": {}, "receipts": {}, "hashes": {}}
    for n in names:
        b["fits"][n[:-5]] = json.load(open(os.path.join(d, n)))
        b["hashes"][f"{run_dir}/{n}"] = sha256(os.path.join(d, n))
        rp = os.path.join(d, n[:-5] + ".receipt.json.gz")
        if os.path.exists(rp):
            b["receipts"][n[:-5]] = json.loads(gzip.open(rp).read())
            b["hashes"][f"{run_dir}/{n[:-5]}.receipt.json.gz"] = sha256(rp)
    b["progress"] = [json.loads(line) for line in open(os.path.join(d, "progress.jsonl")) if line.strip()]
    b["hashes"][f"{run_dir}/progress.jsonl"] = sha256(os.path.join(d, "progress.jsonl"))
    if with_summary:
        b["summary"] = json.load(open(os.path.join(d, "summary.json")))
        b["hashes"][f"{run_dir}/summary.json"] = sha256(os.path.join(d, "summary.json"))
        b["run"] = json.load(open(os.path.join(PKG, "results", "extension-run.json")))
        b["runner_bytes_sha256"] = sha256(os.path.join(PKG, "results", "extension-run.runner.json"))
        seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))
        b["seal_expected"] = dict(seal["files"])
        b["seal_actual"] = {p: sha256(os.path.join(PKG, p)) for p in seal["files"]}
    return b


def t_quantile(p, df):
    """Student t quantile by bisection on a Simpson-integrated density (no scipy)."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)

    def cdf(x, n=4000):
        h = x / n
        s = sum((1 if k in (0, n) else 4 if k % 2 else 2) * (1 + (k * h) ** 2 / df) ** (-(df + 1) / 2) for k in range(n + 1))
        return 0.5 + c * s * h / 3

    lo, hi = 0.0, 50.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cdf(mid) < p else (lo, mid)
    return (lo + hi) / 2


def recompute(fits):
    per, excluded = {}, []
    for image in COHORT:
        if not all(stem(image, a) in fits for a in ARMS):
            continue
        ps, pf, pr = (fits[stem(image, a)]["final_psnr"] for a in ARMS)
        gap = ps - pr
        if gap < 1.0:
            excluded.append(image)
            continue
        per[image] = {"siren": ps, "siren_folded": pf, "relu_pe": pr, "gap_db": gap, "r": (pf - pr) / gap}
    rs = [v["r"] for v in per.values()]
    n = len(rs)
    mean = sum(rs) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in rs) / (n - 1))
    half = t_quantile(0.975, n - 1) * sd / math.sqrt(n)
    lo, hi = mean - half, mean + half
    below, above = sum(x < 0.5 for x in rs), sum(x > 0.5 for x in rs)
    if len(excluded) > 1:
        call = "inconclusive"
    elif hi < 0.5 and below >= 6:
        call = "supported"
    elif lo > 0.5 and above >= 6:
        call = "refuted"
    elif lo >= 0.35 and hi <= 0.65:
        call = "tie"
    else:
        call = "inconclusive"
    mech_stem, sir = stem(*MECH), stem(MECH[0], "siren")
    x30 = fits[mech_stem]["final_psnr"] if mech_stem in fits else float("nan")
    diff = abs(x30 - fits[sir]["final_psnr"]) if sir in fits else float("nan")
    return {"per_image": per, "excluded": excluded, "n_images": n, "mean_r": mean, "sd_r": sd, "half_width": half,
            "ci95": [lo, hi], "below_half": below, "above_half": above, "folded_above_relu": sum(x > 0 for x in rs),
            "call": call, "mechanism": {"x30_psnr": x30, "abs_diff_db": diff, "passed": diff <= 1.0}}


def flag(cmd, name):
    return cmd[cmd.index(name) + 1] if name in cmd else None


def run_checks(b, compare_summary=True):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    expected = {stem(i, a) for i, a in PLAN}
    got = set(b["fits"])
    check("membership: exactly the 22 planned fit files", got == expected,
          f"{len(got)} files; missing {sorted(expected - got)}; extra {sorted(got - expected)}")
    images = {k.split("-")[1] for k in got}
    check("split: cohort is the 7 registered images, no development-slice image",
          images == set(COHORT) and not images & set(DEV_SLICE), f"images {sorted(images)}")
    bad_id, bad_curve, bad_receipt = [], [], []
    for k, rec in b["fits"].items():
        arm, image = k.split("-")[0], k.split("-")[1]
        if (rec.get("arm"), rec.get("image"), rec.get("seed"), rec.get("lr"), rec.get("steps"), rec.get("side")) != (arm, image, SEED, LR, STEPS, SIDE):
            bad_id.append(k)
        curve = rec.get("curve", [])
        vals = [c.get("psnr") for c in curve]
        if ([c.get("step") for c in curve] != CURVE_STEPS or not all(isinstance(v, float) and math.isfinite(v) and v >= 0 for v in vals)
                or rec.get("final_psnr") != vals[-1]):
            bad_curve.append(k)
        r = b["receipts"].get(k)
        if r is None:
            bad_receipt.append(k + " (no receipt)")
            continue
        cmd = r["cmd"]
        try:
            out = json.loads(r["stdout"].strip().splitlines()[-1])
        except (ValueError, IndexError):
            out = {}
        if (r["returncode"] != 0 or r["timed_out"] or flag(cmd, "--arm") != arm or flag(cmd, "--image") != image
                or flag(cmd, "--seed") != str(SEED) or float(flag(cmd, "--lr") or "nan") != LR
                or flag(cmd, "--steps") != str(STEPS) or flag(cmd, "--side") != str(SIDE)
                or os.path.basename(flag(cmd, "--out") or "") != k + ".json"
                or out.get("final_psnr") != rec.get("final_psnr") or out.get("arm") != arm or out.get("image") != image):
            bad_receipt.append(k)
    check("identity: arm, image, seed, lr, steps and side in each file match its name and PROTOCOL.md", not bad_id, f"bad {bad_id}")
    check("curves: steps 0 to 500 every 50, finite PSNR >= 0 (clip to [0, 1], data range 1), final_psnr is the step-500 point",
          not bad_curve, f"bad {bad_curve}")
    check("receipts: exit 0, arguments match the file, printed final_psnr equals the file value", not bad_receipt, f"bad {bad_receipt}")
    order = [(p.get("image"), p.get("arm")) for p in b["progress"]]
    check("order: progress lines follow the plan order, one per fit, all exit 0",
          order == PLAN and all(p.get("returncode") == 0 for p in b["progress"]), f"{len(order)} lines")
    rc = recompute(b["fits"]) if got == expected else None
    check("recompute: endpoint computable from raw files", rc is not None)
    if rc is None:
        return checks, None
    check("exclusion rule: no image has a SIREN gap under 1 dB", not rc["excluded"], f"excluded {rc['excluded']}")
    if compare_summary:
        s = b["summary"]
        diffs = []
        for image, v in rc["per_image"].items():
            for key, val in v.items():
                if abs(s["per_image"].get(image, {}).get(key, float("nan")) - val) > 1e-12 or not math.isfinite(s["per_image"].get(image, {}).get(key, float("nan"))):
                    diffs.append(f"{image}.{key}")
        if set(s["per_image"]) != set(rc["per_image"]):
            diffs.append("per_image keys")
        if abs(s["per_image"].get(MECH[0], {}).get(MECH[1], float("nan")) - rc["mechanism"]["x30_psnr"]) > 1e-12:
            diffs.append("astronaut.siren_folded_x30")
        check("summary per-image PSNR, gap and r equal the recomputed values (1e-12)", not diffs, f"differ {diffs}")
        stat_ok = (abs(s["mean_r"] - rc["mean_r"]) < 1e-12 and abs(s["sd_r"] - rc["sd_r"]) < 1e-12
                   and all(abs(a - c) < 1e-6 for a, c in zip(s["ci95"], rc["ci95"])))
        check("summary mean r, SD and 95 percent t-interval match (t quantile computed here without scipy, 1e-6)", stat_ok,
              f"mean {rc['mean_r']:.6f} sd {rc['sd_r']:.6f} ci [{rc['ci95'][0]:.6f}, {rc['ci95'][1]:.6f}]")
        counts_ok = (s["n_images"], s["n_excluded"], s["below_half"], s["above_half"], s.get("missing_images")) == (
            rc["n_images"], len(rc["excluded"]), rc["below_half"], rc["above_half"], [])
        check("summary counts: n images, excluded, below and above one half, missing", counts_ok,
              f"n {rc['n_images']}, excluded {len(rc['excluded'])}, below {rc['below_half']}, above {rc['above_half']}")
        check("summary call equals the call rules applied in protocol order", s["call"] == rc["call"], f"call {rc['call']}")
        m = s["mechanism_check"]
        check("mechanism check: |x30 - siren| on astronaut within 1 dB, matches summary",
              m["passed"] == rc["mechanism"]["passed"] and abs(m["abs_diff_db"] - rc["mechanism"]["abs_diff_db"]) < 1e-12,
              f"diff {rc['mechanism']['abs_diff_db']:.4f} dB")
        run = b["run"]
        listed = sorted(run.get("outputs", []))
        want = sorted([f"{b['dir']}/{k}.json" for k in expected] + [f"{b['dir']}/summary.json"])
        check("run record: lists the 23 outputs, 22 receipts, exit 0", listed == want and run.get("receipts") == 22 and run.get("exit_code") == 0,
              f"{len(listed)} outputs listed")
        check("hash: runner's original record bytes match the sha256 kept in extension-run.json",
              run.get("runner_record", {}).get("sha256") == b["runner_bytes_sha256"])
        changed = [p for p, h in b["seal_expected"].items() if b["seal_actual"].get(p) != h]
        check("hash: the 8 sealed files still match results/freeze.json", not changed and len(b["seal_expected"]) == 8, f"changed {changed}")
        rep, bad = REPORTED, []
        for image, (ps, pf, pr, r) in rep["per_image"].items():
            v = rc["per_image"].get(image)
            if v is None or (round(v["siren"], 2), round(v["siren_folded"], 2), round(v["relu_pe"], 2), round(v["r"], 2)) != (ps, pf, pr, r):
                bad.append(image)
        for key, val in (("mean_r", rc["mean_r"]), ("sd_r", rc["sd_r"]), ("ci_lo", rc["ci95"][0]), ("ci_hi", rc["ci95"][1]),
                         ("half_width", rc["half_width"]), ("x30", rc["mechanism"]["x30_psnr"])):
            if round(val, rep[key][1]) != rep[key][0]:
                bad.append(key)
        if round(rc["mechanism"]["abs_diff_db"], 2) != rep["x30_gap"][0]:
            bad.append("x30_gap")
        if (sum(p.get("returncode") == 0 for p in b["progress"]), rc["below_half"], rc["folded_above_relu"], len(rc["excluded"])) != (
                rep["fits_ok"], rep["below_half"], rep["folded_above_relu"], rep["excluded"]):
            bad.append("counts")
        check("reported numbers in the stage-9 notes match the recompute at their printed rounding", not bad, f"differ {bad}")
    return checks, rc


def failed(b):
    return [c["name"] for c in run_checks(b)[0] if not c["ok"]]


def corruptions(clean):
    tests = []

    def plant(name, fn):
        b = copy.deepcopy(clean)
        fn(b)
        caught = failed(b)
        tests.append({"name": name, "rejected": bool(caught), "failed_checks": caught})

    def swap_progress(b):
        b["progress"][0], b["progress"][1] = b["progress"][1], b["progress"][0]

    def reorder_scores(b):
        a, c = b["fits"][stem("chelsea", "siren")], b["fits"][stem("coffee", "siren")]
        a["final_psnr"], c["final_psnr"] = c["final_psnr"], a["final_psnr"]
        a["curve"][-1]["psnr"], c["curve"][-1]["psnr"] = c["curve"][-1]["psnr"], a["curve"][-1]["psnr"]

    def score_change(b):
        rec = b["fits"][stem("cell", "siren_folded")]
        rec["final_psnr"] += 0.5
        rec["curve"][-1]["psnr"] = rec["final_psnr"]

    def drop_image(b):
        for a in ARMS:
            del b["fits"][stem("gravel", a)]

    def add_dev_image(b):
        for a in ARMS:
            rec = copy.deepcopy(b["fits"][stem("astronaut", a)])
            rec["image"] = "camera"
            b["fits"][stem("camera", a)] = rec
            b["receipts"][stem("camera", a)] = b["receipts"][stem("astronaut", a)]

    def flip_arm_labels(b):
        s, r = stem("brick", "siren"), stem("brick", "relu_pe")
        b["fits"][s], b["fits"][r] = b["fits"][r], b["fits"][s]

    def flip_label_field(b):
        b["fits"][stem("grass", "siren_folded")]["arm"] = "siren"

    def flip_call(b):
        b["summary"]["call"] = "refuted"

    def nan_curve(b):
        b["fits"][stem("coffee", "relu_pe")]["curve"][5]["psnr"] = float("nan")

    def seal_tamper(b):
        b["seal_actual"]["src/analysis.py"] = "0" * 64

    plant("reorder: swap the first two progress lines", swap_progress)
    plant("reorder: swap SIREN step-500 scores between chelsea and coffee", reorder_scores)
    plant("score change: folded SIREN on cell +0.5 dB in the result file", score_change)
    plant("membership change: drop gravel (all three arms)", drop_image)
    plant("membership change: add the development image camera", add_dev_image)
    plant("label flip: swap the siren and relu_pe files on brick", flip_arm_labels)
    plant("label flip: grass siren_folded file relabelled siren", flip_label_field)
    plant("label flip: summary call supported changed to refuted", flip_call)
    plant("NaN planted in one curve point", nan_curve)
    plant("hash: one sealed file's digest altered", seal_tamper)
    return tests


def main(out_rel="results/extension-validation.json"):
    clean = load("results/extension")
    checks, rc = run_checks(clean)
    tests = corruptions(clean)
    record = {
        "validator": "validate/validate_extension.py", "label": "separately implemented local validation",
        "inputs": dict(sorted({**clean["hashes"], "results/extension-run.json": sha256(os.path.join(PKG, "results", "extension-run.json")),
                               "results/freeze.json": sha256(os.path.join(PKG, "results", "freeze.json"))}.items())),
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks, "corruption_tests": tests,
        "recomputed": None if rc is None else {
            "primary_endpoint": rc["mean_r"], "ci95": rc["ci95"], "sd_r": rc["sd_r"], "half_width": rc["half_width"],
            "t_quantile_0975_df6": t_quantile(0.975, 6), "n_images": rc["n_images"], "n_excluded": len(rc["excluded"]),
            "below_half": rc["below_half"], "above_half": rc["above_half"], "folded_above_relu": rc["folded_above_relu"],
            "call": rc["call"], "mechanism_check": rc["mechanism"], "r_per_image": {k: v["r"] for k, v in rc["per_image"].items()}},
        "not_checked": ["PSNR from pixels: the fit files store PSNR values, not predictions, so the clip-to-[0, 1], data-range-1 "
                        "PSNR is checked only for range and for agreement between file, curve and receipt",
                        "secondary measures r at steps 100 and 250"],
    }
    with open(os.path.join(PKG, out_rel), "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}",
                      "mean_r": rc and rc["mean_r"], "call": rc and rc["call"]}, indent=1))
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
