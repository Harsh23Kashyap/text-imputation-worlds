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
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    runs = [json.loads(l) for l in open(os.path.join(PKG, "results", "eval", "runs.jsonl"))]
    if len(runs) != len(data["worlds"]):
        problems.append("world count differs from runs.jsonl")
    for r, w in zip(runs, data["worlds"]):
        for k in ("seed", "n", "tau_sc", "frac_hidden", "frac_clipped"):
            if r[k] != w[k]:
                problems.append(f"world {r['seed']} field {k} differs")
        for k in ("sq_err", "estimates"):
            if any(r[k][m] != w[k][m] for m in w[k]):
                problems.append(f"world {r['seed']} field {k} differs")
        won = r["sq_err"]["full"] < r["sq_err"]["naive"] and r["sq_err"]["full"] < r["sq_err"]["no_text"]
        if won != w["full_beats_both"]:
            problems.append(f"world {r['seed']} win flag differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
