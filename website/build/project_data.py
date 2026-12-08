"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


METHODS = ("naive", "no_text", "no_y", "full")


def load_worlds():
    worlds = []
    with open(os.path.join(PKG, "results", "eval", "runs.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            worlds.append({
                "seed": r["seed"], "n": r["n"], "tau_sc": r["tau_sc"],
                "sq_err": {m: r["sq_err"][m] for m in METHODS},
                "estimates": {m: r["estimates"][m] for m in METHODS},
                "frac_hidden": r["frac_hidden"], "frac_clipped": r["frac_clipped"],
                "full_beats_both": r["sq_err"]["full"] < r["sq_err"]["naive"] and r["sq_err"]["full"] < r["sq_err"]["no_text"],
            })
    summary = json.load(open(os.path.join(PKG, "results", "eval", "summary.json")))
    assert sum(w["full_beats_both"] for w in worlds) == summary["primary"]["full_beats_both"], "win count differs from summary"
    return worlds


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["worlds"] = load_worlds()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
