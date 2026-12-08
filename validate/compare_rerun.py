"""Compare the clean rerun with the sealed run by the PROTOCOL.md rule: per-world squared errors
identical to 6 significant figures, and the win count identical. Standard library only.

Usage: python3 validate/compare_rerun.py <sealed_dir> <rerun_dir> <out_json> <commands_json>
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METHODS = ("naive", "no_text", "no_y", "full")


def sig6(x):
    return float(f"{x:.6g}")


def load(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def wins(rows):
    return sum(r["sq_err"]["full"] < min(r["sq_err"]["naive"], r["sq_err"]["no_text"]) for r in rows)


def main(sealed_dir, rerun_dir, out_path, commands):
    a, b = load(os.path.join(sealed_dir, "runs.jsonl")), load(os.path.join(rerun_dir, "runs.jsonl"))
    diffs = []
    if [r["seed"] for r in a] != [r["seed"] for r in b]:
        diffs.append({"field": "seed list", "sealed": len(a), "rerun": len(b)})
    exact = 0
    for ra, rb in zip(a, b):
        for m in METHODS:
            if ra["sq_err"][m] == rb["sq_err"][m]:
                exact += 1
            if sig6(ra["sq_err"][m]) != sig6(rb["sq_err"][m]):
                diffs.append({"field": f"seed {ra['seed']} sq_err.{m}", "sealed": ra["sq_err"][m], "rerun": rb["sq_err"][m]})
        for f in ("tau_sc", "frac_hidden", "frac_clipped"):
            if sig6(ra[f]) != sig6(rb[f]):
                diffs.append({"field": f"seed {ra['seed']} {f}", "sealed": ra[f], "rerun": rb[f]})
    if wins(a) != wins(b):
        diffs.append({"field": "win count", "sealed": wins(a), "rerun": wins(b)})
    sa, sb = (json.load(open(os.path.join(d, "summary.json"))) for d in (sealed_dir, rerun_dir))
    if sa["primary"] != sb["primary"]:
        diffs.append({"field": "summary.primary", "sealed": sa["primary"], "rerun": sb["primary"]})
    if sig6(sa["mechanism"]["spearman_frac_hidden_vs_log10_full_err"]) != sig6(sb["mechanism"]["spearman_frac_hidden_vs_log10_full_err"]):
        diffs.append({"field": "summary.mechanism.spearman", "sealed": sa["mechanism"], "rerun": sb["mechanism"]})
    rel = lambda p: os.path.relpath(p, PKG)
    rec = {"label": "clean rerun",
           "environment": "same locked venv (environment/.venv from uv.lock, Python 3.12, numpy 2.2.6, "
                          "scikit-learn 1.6.1), no new build; PYTHONDONTWRITEBYTECODE=1, python -B -s, PYTHONNOUSERSITE=1",
           "commands": commands,
           "sealed_dir": rel(sealed_dir), "rerun_dir": rel(rerun_dir),
           "compared": ["runs.jsonl[*].seed", "runs.jsonl[*].sq_err.{naive,no_text,no_y,full}",
                        "runs.jsonl[*].tau_sc", "runs.jsonl[*].frac_hidden", "runs.jsonl[*].frac_clipped",
                        "win count", "summary.primary", "summary.mechanism.spearman_frac_hidden_vs_log10_full_err"],
           "excluded_fields": ["progress.jsonl seconds (timings)", "receipt seconds and stderr"],
           "tolerances": {"sq_err, tau_sc, fractions": "equal to 6 significant figures", "win count": "exact",
                          "summary.primary": "exact"},
           "worlds_compared": min(len(a), len(b)),
           "bit_identical_sq_err": f"{exact} of {4 * min(len(a), len(b))}",
           "matched": not diffs, "differences": diffs}
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    with open(out_path, "w") as f:
        json.dump(rec, f, indent=1)
    print(f"matched={rec['matched']}; differences {len(diffs)}; bit-identical {rec['bit_identical_sq_err']}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], json.loads(sys.argv[4]))
