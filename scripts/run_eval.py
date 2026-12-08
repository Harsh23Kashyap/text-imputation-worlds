"""Sealed evaluation runner: 100 independent worlds (seeds 0 to 99) at 10,000 rows. Refuses to run if the
seal has changed and refuses to overwrite earlier results."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from md_sim import one_run
from prt.integrity import append_progress, check_seal, open_new

SEEDS = range(0, 100)
N_ROWS = 10_000


def main(out_dir):
    if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
        sys.exit("no seal: results/freeze.json missing")
    changed = check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    runs_path = os.path.join(out_dir, "runs.jsonl")
    with open_new(runs_path) as f:
        for seed in SEEDS:
            started = time.time()
            row = one_run(seed, N_ROWS)
            f.write(json.dumps(row) + "\n")
            f.flush()
            append_progress(os.path.join(out_dir, "progress.jsonl"),
                            {"seed": seed, "seconds": round(time.time() - started, 2)})


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "eval"))
