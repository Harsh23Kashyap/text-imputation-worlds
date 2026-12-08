"""Development slice for the reimplementation: seeds 9001 to 9008. Never touches the evaluation seeds."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "toolkit"))
from md_sim import one_run
from prt.integrity import open_new

out = sys.argv[1]
n = int(sys.argv[2])
with open_new(out) as f:
    for seed in range(9001, 9009):
        f.write(json.dumps(one_run(seed, n)) + "\n")
