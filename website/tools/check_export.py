"""Check a world-pair export against the site's data.json: hash, claim ids, and every exported value."""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json next to the site")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if digest != data["data_sha256"]:
        problems.append("data.json does not match its own hash")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export was made from different data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim ids missing or unknown")
    if exp.get("kind") != "world-pair" or len(exp.get("worlds", [])) != 2:
        problems.append("export is not a world pair")
    by_seed = {w["seed"]: w for w in data["worlds"]}
    for w in exp.get("worlds", []):
        src = by_seed.get(w.get("seed"))
        if src is None:
            problems.append(f"world {w.get('seed')} not in data")
            continue
        for k in ("n", "tau_sc", "frac_hidden", "sq_err", "full_beats_both"):
            if w.get(k) != src[k]:
                problems.append(f"world {src['seed']} field {k} differs")
        err = w.get("sq_err", {})
        if err and w.get("full_beats_both") != (err["full"] < err["naive"] and err["full"] < err["no_text"]):
            problems.append(f"world {src['seed']} win flag does not follow from its errors")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
