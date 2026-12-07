"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
ARMS = ("siren", "siren_folded", "relu_pe")
IMAGES = ("astronaut", "brick", "cell", "chelsea", "coffee", "grass", "gravel")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def two(x):
    return f"{x:.2f}"


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    validated = {}
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
            validated[rel] = digest

    def load(rel):
        assert rel in validated, f"{rel} is not an input of a passed validation"
        return json.load(open(os.path.join(PKG, rel)))

    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    c3 = next(c for c in claims if c["id"] == "C3")["display_values"]
    c6 = next(c for c in claims if c["id"] == "C6")["display_values"]
    summary = load("results/extension/summary.json")
    assert sorted(summary["per_image"]) == sorted(IMAGES) and summary["n_excluded"] == 0

    cases = []
    for image in IMAGES:
        row = summary["per_image"][image]
        curves, files = {}, []
        arms = ARMS + (("siren_folded_x30",) if image == "astronaut" else ())
        for arm in arms:
            rel = f"results/extension/{arm}-{image}-s0.json"
            fit = load(rel)
            assert (fit["arm"], fit["image"], fit["seed"], fit["steps"], fit["side"]) == (arm, image, 0, 500, 128)
            assert fit["final_psnr"] == row[arm] and fit["curve"][-1]["step"] == 500
            curves[arm] = [[p["step"], p["psnr"]] for p in fit["curve"]]
            files.append(rel)
        display = {arm: two(row[arm]) for arm in arms}
        display["r"] = two(row["r"])
        for arm in ARMS:
            assert display[arm] in c3, f"{image} {arm} {display[arm]} not in claim C3"
        assert display["r"] in c3, f"{image} r {display['r']} not in claim C3"
        if image == "astronaut":
            assert display["siren_folded_x30"] in c6
        cases.append({"image": image, "psnr": {arm: row[arm] for arm in arms}, "r": row["r"], "display": display, "curves": curves, "files": files})

    mean_r = summary["mean_r"]
    default = min(cases, key=lambda c: abs(c["r"] - mean_r))["image"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "label", "text", "display_values")} for c in claims],
        "setting": {"side": 128, "seed": 0, "steps": 500, "lr": "1e-4"},
        "cohort": {"mean_r": mean_r, "ci95": summary["ci95"], "n_images": summary["n_images"], "call": summary["call"], "default_case": default},
        "cases": cases,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), "default case", default)


if __name__ == "__main__":
    main()
