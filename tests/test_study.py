import json
import math
import os
import sys

import pytest
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import analysis  # noqa: E402
import inr  # noqa: E402
import run_extension  # noqa: E402


def test_positional_encoding_follows_the_nyquist_rule():
    assert inr.PosEncoding(256).num_frequencies == 6
    assert inr.PosEncoding(256).out_dim == 26
    assert inr.PosEncoding(128).num_frequencies == 5


def test_fold_keeps_the_function_at_initialization():
    coords = inr.grid_coords(32)
    siren = inr.build("siren", 3)
    folded = inr.build("siren_folded", 3)
    assert torch.max(torch.abs(siren(coords) - folded(coords))).item() < 1e-4


def test_folded_with_30x_step_tracks_siren():
    target = torch.sin(3 * inr.grid_coords(32)).sum(dim=-1).reshape(32, 32) / 2
    curves = {}
    for arm in ("siren", "siren_folded_x30", "siren_folded"):
        model = inr.build(arm, 1, side=32)
        curves[arm] = inr.fit(model, target, 1e-4, 5, record_every=5, param_groups=inr.param_groups(arm, model, 1e-4))
    assert abs(curves["siren"][-1]["psnr"] - curves["siren_folded_x30"][-1]["psnr"]) < 0.05
    assert curves["siren_folded"][-1]["psnr"] < curves["siren"][-1]["psnr"]


def test_psnr_matches_the_upstream_formula():
    target = torch.zeros(16, 16)
    assert inr.psnr(target + 0.2, target) == pytest.approx(20.0, abs=1e-4)
    assert inr.psnr(torch.full((4, 4), 5.0), torch.full((4, 4), 0.6)) == pytest.approx(10 * math.log10(25), abs=1e-4)


def test_retained_share_and_gap_floor():
    assert analysis.retained_share(30.0, 20.0, 18.0) == pytest.approx(2 / 12)
    assert analysis.retained_share(18.5, 18.0, 18.0) is None


@pytest.mark.parametrize("lo,hi,below,above,expected", [
    (0.1, 0.4, 7, 0, "supported"),
    (0.1, 0.4, 5, 2, "inconclusive"),
    (0.6, 0.9, 0, 7, "refuted"),
    (0.4, 0.6, 3, 4, "tie"),
    (0.2, 0.8, 3, 4, "inconclusive"),
])
def test_decision_rule(lo, hi, below, above, expected):
    assert analysis.decide(lo, hi, below, above, 7, 0) == expected


def test_two_excluded_images_make_the_call_inconclusive():
    assert analysis.decide(0.1, 0.2, 5, 0, 7, 2) == "inconclusive"


def test_runner_refuses_without_a_seal(tmp_path):
    assert run_extension.preflight(str(tmp_path)) == ["no seal at results/freeze.json"]


def test_runner_refuses_a_changed_file_or_existing_results(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("sealed text\n")
    from prt.integrity import seal
    seal(str(tmp_path), ["PROTOCOL.md"])
    assert run_extension.preflight(str(tmp_path)) == []
    (tmp_path / "results" / "extension").mkdir()
    assert any("already exists" in p for p in run_extension.preflight(str(tmp_path)))
    (tmp_path / "PROTOCOL.md").write_text("edited\n")
    assert "changed: PROTOCOL.md" in run_extension.preflight(str(tmp_path))
    with pytest.raises(SystemExit):
        run_extension.main(str(tmp_path))


def test_plan_covers_every_cohort_image_and_the_mechanism_check():
    runs = run_extension.plan()
    assert len(runs) == 7 * 3 + 1
    assert "camera" not in {image for image, _ in runs}
    assert runs[-1] == ("astronaut", "siren_folded_x30")


def test_fit_one_refuses_to_overwrite(tmp_path):
    import fit_one
    out = tmp_path / "r.json"
    out.write_text(json.dumps({}))
    with pytest.raises(FileExistsError):
        fit_one.main(["--arm", "relu_pe", "--steps", "1", "--side", "32", "--out", str(out)])
