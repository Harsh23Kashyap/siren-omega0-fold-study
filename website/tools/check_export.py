"""Accept or reject a case record downloaded from the site.

Usage: python3 website/tools/check_export.py <export.json>
Ties the record to the site's data.json by its sha256, checks the claim ids against claims.json, and recomputes
the kept share r from the three step-500 PSNR values. Exit 0 when the record is accepted, 1 otherwise.
"""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))


def load_data():
    for rel in ("dist", "public"):
        path = os.path.join(HERE, "..", rel, "data.json")
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json in website/dist or website/public")


def check_case(rec, cases, c3, label, problems):
    image = rec.get("image")
    case = cases.get(image)
    if case is None:
        problems.append(f"{label}: unknown image {image!r}")
        return
    if rec.get("psnr") != case["psnr"] or rec.get("display") != case["display"]:
        problems.append(f"{label}: values differ from data.json for {image}")
    p = rec.get("psnr", {})
    try:
        r = (p["siren_folded"] - p["relu_pe"]) / (p["siren"] - p["relu_pe"])
    except (KeyError, TypeError, ZeroDivisionError):
        problems.append(f"{label}: cannot recompute r")
        return
    if not math.isclose(r, rec.get("r", float("nan")), rel_tol=0, abs_tol=1e-12):
        problems.append(f"{label}: r does not match its three PSNR values")
    for key, shown in rec.get("display", {}).items():
        if key != "siren_folded_x30" and shown not in c3:
            problems.append(f"{label}: shown value {shown} for {key} is not in claim C3")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    export = json.load(open(sys.argv[1]))
    data = load_data()
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own sha256")
    if export.get("schema") != 1:
        problems.append("schema is not 1")
    if export.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the site's data.json")
    if export.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = export.get("claim_ids") or []
    if "C3" not in ids or any(i not in claims for i in ids):
        problems.append(f"claim ids {ids} must include C3 and exist in claims.json")

    cases = {c["image"]: c for c in data["cases"]}
    c3 = claims["C3"]["display_values"]
    check_case(export.get("case") or {}, cases, c3, "case", problems)
    if export.get("compare_with") is not None:
        check_case(export["compare_with"], cases, c3, "compare_with", problems)
        if export["compare_with"].get("image") == (export.get("case") or {}).get("image"):
            problems.append("compare_with repeats the selected image")
    if export.get("setting") != data["setting"]:
        problems.append("setting differs from data.json")

    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
