"""Primary endpoint and mechanism check from results/eval/runs.jsonl, as fixed in PROTOCOL.md."""
import json
import math
import os
import sys

import numpy as np
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt.integrity import check_seal, open_new


def wilson(k, n, z=1.96):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def verdict(lo, hi):
    if lo >= 0.8:
        return "ordering generalises"
    if hi <= 0.6:
        return "ordering is world-specific (hypothesis supported)"
    return "inconclusive"


def summarise(rows):
    wins = [r["sq_err"]["full"] < min(r["sq_err"]["naive"], r["sq_err"]["no_text"]) for r in rows]
    k, n = sum(wins), len(rows)
    lo, hi = wilson(k, n)
    rho, p = spearmanr([r["frac_hidden"] for r in rows], [math.log10(r["sq_err"]["full"]) for r in rows])
    means = {m: float(np.mean([r["sq_err"][m] for r in rows])) for m in ("naive", "no_text", "no_y", "full")}
    return {
        "primary": {"full_beats_both": k, "worlds": n, "proportion": k / n, "wilson95": [lo, hi],
                    "verdict": verdict(lo, hi)},
        "mechanism": {"spearman_frac_hidden_vs_log10_full_err": float(rho), "p_value": float(p),
                      "predicted": "rho > 0.3", "met": bool(rho > 0.3)},
        "secondary": {"mean_sq_err": means,
                      "median_sq_err": {m: float(np.median([r["sq_err"][m] for r in rows])) for m in means}},
    }


def main(runs_path, out_path):
    changed = check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    with open(runs_path) as f:
        rows = [json.loads(line) for line in f]
    if len(rows) != 100:
        sys.exit(f"expected 100 worlds, found {len(rows)}")
    with open_new(out_path) as f:
        json.dump(summarise(rows), f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
