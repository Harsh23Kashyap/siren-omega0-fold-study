"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    summary = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if sorted(c["id"] for c in data["claims"]) != sorted(claims):
        problems.append("claim ids differ from claims.json")

    cohort = data["cohort"]
    for key in ("mean_r", "ci95", "n_images", "call"):
        if cohort[key] != summary[key]:
            problems.append(f"cohort {key} differs from summary.json")
    c3 = claims["C3"]["display_values"]
    seen = set()
    for case in data["cases"]:
        image = case["image"]
        seen.add(image)
        row = summary["per_image"].get(image)
        if row is None:
            problems.append(f"case {image} not in summary.json")
            continue
        if case["r"] != row["r"]:
            problems.append(f"{image}: r differs")
        for arm, value in case["psnr"].items():
            if value != row[arm]:
                problems.append(f"{image} {arm}: step-500 PSNR differs")
            if case["display"][arm] != f"{row[arm]:.2f}":
                problems.append(f"{image} {arm}: display differs")
        if case["display"]["r"] != f"{row['r']:.2f}" or case["display"]["r"] not in c3:
            problems.append(f"{image}: r display differs or is not in C3")
        for arm, points in case["curves"].items():
            fit = json.load(open(os.path.join(PKG, "results", "extension", f"{arm}-{image}-s0.json")))
            if points != [[p["step"], p["psnr"]] for p in fit["curve"]]:
                problems.append(f"{image} {arm}: curve differs from its fit file")
    if seen != set(summary["per_image"]):
        problems.append("case set differs from summary.json")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
