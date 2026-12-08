"""Independent validator for the sealed evaluation (results/eval/).

Written from PROTOCOL.md and the paper's error definition (squared distance from the
same-sample full-data estimate). Standard library only; it does not import src/ or scripts/.

Usage: python3 validate/validate_eval.py [eval_dir] [out_json]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METHODS = ("naive", "no_text", "no_y", "full")
N_WORLDS = 100
N_ROWS = 10_000
REL_TOL = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def load_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def wilson(k, n, z=1.96):
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return centre - half, centre + half


def ranks(xs):
    """Average ranks, ties shared."""
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    out = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for t in range(i, j + 1):
            out[order[t]] = (i + j) / 2 + 1
        i = j + 1
    return out


def pearson(a, b):
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den


def close(a, b, rel=REL_TOL):
    return math.isclose(a, b, rel_tol=rel, abs_tol=1e-15)


def content_checks(rows, progress, summary):
    """Every check that depends on the data itself (no file hashes)."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    seeds = [r.get("seed") for r in rows]
    add("world count is 100", len(rows) == N_WORLDS, f"{len(rows)} rows")
    add("seeds are exactly 0 to 99 in order", seeds == list(range(N_WORLDS)), f"first 5: {seeds[:5]}")
    add("seeds unique", len(set(seeds)) == len(seeds), f"{len(set(seeds))} unique of {len(seeds)}")
    add("every world has 10,000 rows", all(r.get("n") == N_ROWS for r in rows))
    add("progress log seeds match runs", [p.get("seed") for p in progress] == seeds,
        f"{len(progress)} progress lines")

    bad_identity, bad_range, nonfinite = [], [], []
    for r in rows:
        for m in METHODS:
            se, est = r["sq_err"][m], r["estimates"][m]
            if not (math.isfinite(se) and math.isfinite(est)):
                nonfinite.append((r["seed"], m))
                continue
            if se < 0 or not close(se, (est - r["tau_sc"]) ** 2):
                bad_identity.append((r["seed"], m))
        fh, fc = r["frac_hidden"], r["frac_clipped"]
        if not (0 <= fh <= 1 and 0 <= fc <= 1) or abs(fh * N_ROWS - round(fh * N_ROWS)) > 1e-6:
            bad_range.append(r["seed"])
    add("all estimates and errors finite", not nonfinite, f"{len(nonfinite)} non-finite of {len(rows) * 4}")
    add("sq_err equals (estimate - tau_sc)^2 for every method", not bad_identity,
        f"{len(bad_identity)} mismatches of {len(rows) * 4}; first: {bad_identity[:3]}")
    add("hidden and clipped fractions in [0, 1], hidden a multiple of 1/10,000", not bad_range,
        f"bad seeds: {bad_range[:5]}")

    wins = [r["sq_err"]["full"] < r["sq_err"]["naive"] and r["sq_err"]["full"] < r["sq_err"]["no_text"]
            for r in rows]
    k, n = sum(wins), len(rows)
    lo, hi = wilson(k, n) if n else (float("nan"), float("nan"))
    verdict = ("ordering generalises" if lo >= 0.8 else
               "ordering is world-specific (hypothesis supported)" if hi <= 0.6 else "inconclusive")
    fh = [r["frac_hidden"] for r in rows]
    lf = [math.log10(r["sq_err"]["full"]) if r["sq_err"]["full"] > 0 else float("-inf") for r in rows]
    rho = pearson(ranks(fh), ranks(lf)) if n > 2 else float("nan")
    means = {m: statistics.fmean(r["sq_err"][m] for r in rows) for m in METHODS}
    medians = {m: statistics.median(r["sq_err"][m] for r in rows) for m in METHODS}

    sp = summary["primary"]
    add("win count matches summary", k == sp["full_beats_both"], f"recomputed {k}, reported {sp['full_beats_both']}")
    add("world denominator matches summary", n == sp["worlds"], f"recomputed {n}, reported {sp['worlds']}")
    add("proportion matches summary", close(k / n, sp["proportion"]), f"{k / n}")
    add("Wilson 95% interval matches summary",
        close(lo, sp["wilson95"][0], 1e-9) and close(hi, sp["wilson95"][1], 1e-9), f"[{lo:.6f}, {hi:.6f}]")
    add("verdict follows the protocol rule", verdict == sp["verdict"], verdict)
    sm = summary["mechanism"]
    add("Spearman rho matches summary", close(rho, sm["spearman_frac_hidden_vs_log10_full_err"], 1e-9),
        f"recomputed {rho:.6f}")
    add("mechanism prediction flag (rho > 0.3) matches", (rho > 0.3) == sm["met"])
    ss = summary["secondary"]
    add("mean squared errors match summary", all(close(means[m], ss["mean_sq_err"][m]) for m in METHODS))
    add("median squared errors match summary", all(close(medians[m], ss["median_sq_err"][m]) for m in METHODS))
    recomputed = {"primary_endpoint": k / n, "full_beats_both": k, "worlds": n, "wilson95": [lo, hi],
                  "verdict": verdict, "spearman_rho": rho, "mean_sq_err": means, "median_sq_err": medians,
                  "world_counts": {"naive_beats_full": sum(r["sq_err"]["naive"] < r["sq_err"]["full"] for r in rows),
                                   "no_text_beats_full": sum(r["sq_err"]["no_text"] < r["sq_err"]["full"] for r in rows)}}
    return checks, recomputed


def seal_checks(eval_dir):
    checks = []
    freeze = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    changed = [p for p, h in freeze["files"].items() if sha256(os.path.join(PKG, p)) != h]
    checks.append({"name": "sealed files unchanged since freeze", "ok": not changed, "detail": f"changed: {changed}"})
    rec = os.path.join(eval_dir, "receipt-run_eval.json.gz")
    if os.path.exists(rec):
        r = json.load(gzip.open(rec))
        mism = [p for p, h in r.get("input_sha256", {}).items()
                if os.path.relpath(p, PKG) in freeze["files"] and freeze["files"][os.path.relpath(p, PKG)] != h]
        checks.append({"name": "run receipt inputs match sealed hashes, exit 0",
                       "ok": not mism and r.get("returncode") == 0 and not r.get("timed_out"),
                       "detail": f"returncode {r.get('returncode')}, mismatched {mism}"})
    return checks


def corruptions(rows):
    out = {}
    r = copy.deepcopy(rows); r[0], r[1] = r[1], r[0]
    out["reorder: swap worlds 0 and 1"] = r
    r = copy.deepcopy(rows)
    i = next(j for j, x in enumerate(r) if x["sq_err"]["full"] >= min(x["sq_err"]["naive"], x["sq_err"]["no_text"]))
    r[i]["sq_err"]["full"] = r[i]["sq_err"]["full"] * 1e-3
    out[f"score change: shrink full sq_err in world {r[i]['seed']}"] = r
    r = copy.deepcopy(rows); r[-1] = copy.deepcopy(r[0])
    out["membership change: replace world 99 with a copy of world 0"] = r
    r = copy.deepcopy(rows)
    i = next(j for j, x in enumerate(r) if x["sq_err"]["full"] < min(x["sq_err"]["naive"], x["sq_err"]["no_text"]))
    for key in ("sq_err", "estimates"):
        r[i][key]["full"], r[i][key]["naive"] = r[i][key]["naive"], r[i][key]["full"]
    out[f"label flip: swap full and naive in world {r[i]['seed']} (identity kept)"] = r
    r = copy.deepcopy(rows); r = r[:-1]
    out["membership change: drop world 99"] = r
    return out


def main(eval_dir, out_path):
    runs_p, sum_p, prog_p = (os.path.join(eval_dir, f) for f in ("runs.jsonl", "summary.json", "progress.jsonl"))
    rows, progress, summary = load_jsonl(runs_p), load_jsonl(prog_p), json.load(open(sum_p))
    checks, recomputed = content_checks(rows, progress, summary)
    checks += seal_checks(eval_dir)
    tests = []
    for name, bad in corruptions(rows).items():
        c, _ = content_checks(bad, progress, summary)
        failed = [x["name"] for x in c if not x["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    bad_summary = copy.deepcopy(summary); bad_summary["primary"]["full_beats_both"] += 1
    c, _ = content_checks(rows, progress, bad_summary)
    failed = [x["name"] for x in c if not x["ok"]]
    tests.append({"name": "summary win count raised by 1", "rejected": bool(failed), "failed_checks": failed})
    passed = all(x["ok"] for x in checks) and all(t["rejected"] for t in tests)
    rel = lambda p: os.path.relpath(p, PKG)
    record = {"validator": "validate/validate_eval.py",
              "inputs": {rel(p): sha256(p) for p in (runs_p, sum_p, prog_p)},
              "passed": passed, "checks": checks, "corruption_tests": tests, "recomputed": recomputed}
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    with open(out_path, "w") as f:
        json.dump(record, f, indent=1)
    print(f"passed={passed}; checks {sum(x['ok'] for x in checks)}/{len(checks)}; "
          f"corruptions rejected {sum(t['rejected'] for t in tests)}/{len(tests)}; "
          f"wins {recomputed['full_beats_both']}/{recomputed['worlds']}")
    return 0 if passed else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(a[0] if a else os.path.join(PKG, "results", "eval"),
                  a[1] if len(a) > 1 else os.path.join(PKG, "results", "extension-validation.json")))
