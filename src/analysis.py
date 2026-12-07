"""Pre-registered analysis for PROTOCOL.md: retained share r per image, 95% t-interval, decision rule."""
import math

from scipy import stats

MIN_GAP_DB = 1.0
MECH_TOL_DB = 1.0
TIE = (0.35, 0.65)


def retained_share(p_siren, p_folded, p_relu):
    """Share of SIREN's step-500 PSNR gap over ReLU P.E. that the folded SIREN keeps; None when the gap is under MIN_GAP_DB."""
    gap = p_siren - p_relu
    if gap < MIN_GAP_DB:
        return None
    return (p_folded - p_relu) / gap


def t_interval(values, conf=0.95):
    n = len(values)
    mean = sum(values) / n
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1))
    half = stats.t.ppf(0.5 + conf / 2, n - 1) * sd / math.sqrt(n)
    return mean, sd, mean - half, mean + half


def decide(lo, hi, below, above, n_images, n_excluded):
    """below and above count images with r under and over 0.5."""
    if n_excluded > 1 or n_images - n_excluded < 6:
        return "inconclusive"
    if hi < 0.5:
        return "supported" if below >= 6 else "inconclusive"
    if lo > 0.5:
        return "refuted" if above >= 6 else "inconclusive"
    if TIE[0] <= lo and hi <= TIE[1]:
        return "tie"
    return "inconclusive"


def summarize(finals, mech):
    """finals: {image: {arm: step-500 PSNR}}; mech: (PSNR of siren_folded_x30, PSNR of siren) on the first image."""
    per_image, shares = {}, []
    for image, f in finals.items():
        r = retained_share(f["siren"], f["siren_folded"], f["relu_pe"])
        per_image[image] = {**f, "gap_db": f["siren"] - f["relu_pe"], "r": r}
        if r is not None:
            shares.append(r)
    n_excluded = len(finals) - len(shares)
    out = {"per_image": per_image, "n_images": len(finals), "n_excluded": n_excluded}
    if len(shares) >= 2:
        mean, sd, lo, hi = t_interval(shares)
        below = sum(r < 0.5 for r in shares)
        out.update(mean_r=mean, sd_r=sd, ci95=[lo, hi], below_half=below, above_half=len(shares) - below,
                   call=decide(lo, hi, below, len(shares) - below, len(finals), n_excluded))
    else:
        out["call"] = "inconclusive"
    diff = abs(mech[0] - mech[1])
    out["mechanism_check"] = {"x30_psnr": mech[0], "siren_psnr": mech[1], "abs_diff_db": diff, "passed": diff <= MECH_TOL_DB}
    return out
