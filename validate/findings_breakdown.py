"""Pairwise win counts and a split by hidden fraction, read from results/eval/runs.jsonl (standard library only)."""
import json, statistics, sys

rows = [json.loads(l) for l in open(sys.argv[1])]
def beats_both(r):
    e = r["sq_err"]
    return e["full"] < e["naive"] and e["full"] < e["no_text"]
fh = [r["frac_hidden"] for r in rows]
med = statistics.median(fh)
low = [r for r in rows if r["frac_hidden"] <= med]
high = [r for r in rows if r["frac_hidden"] > med]
out = {
    "worlds": len(rows),
    "full_beats_naive": sum(r["sq_err"]["full"] < r["sq_err"]["naive"] for r in rows),
    "full_beats_no_text": sum(r["sq_err"]["full"] < r["sq_err"]["no_text"] for r in rows),
    "no_y_beats_both": sum(r["sq_err"]["no_y"] < r["sq_err"]["naive"] and r["sq_err"]["no_y"] < r["sq_err"]["no_text"] for r in rows),
    "frac_hidden_min": min(fh), "frac_hidden_max": max(fh), "frac_hidden_median": med,
    "low_hidden": {"worlds": len(low), "full_beats_both": sum(map(beats_both, low))},
    "high_hidden": {"worlds": len(high), "full_beats_both": sum(map(beats_both, high))},
}
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(json.dumps(out, indent=1))
