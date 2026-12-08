import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
from md_sim import gformula, one_run, p_y_given_ca, sample_world, DEFAULTS
import numpy as np
from analyze_eval import summarise, verdict, wilson


def test_same_seed_same_result():
    assert one_run(5, 400, vocab_size=200) == one_run(5, 400, vocab_size=200)


def test_different_seeds_differ():
    assert one_run(5, 400, vocab_size=200)["tau_sc"] != one_run(6, 400, vocab_size=200)["tau_sc"]


def test_gformula_on_known_table():
    table = {(0, 0): 0.5, (0, 1): 0.6, (1, 0): 0.7, (1, 1): 0.8}
    assert gformula(table, 0.4) == pytest.approx(0.1)


def test_large_sample_effect_near_truth():
    rng = np.random.default_rng(0)
    n = 200_000
    c = (rng.random(n) < 0.4).astype(np.int8)
    a = (rng.random(n) < 0.4 - 0.3 * c).astype(np.int8)
    y = (rng.random(n) < 0.5 + 0.2 * c + 0.1 * a).astype(np.int8)
    assert gformula(p_y_given_ca(c, a, y), c.mean()) == pytest.approx(0.1, abs=0.01)


def test_nonzero_word_effects_count():
    world = sample_world(np.random.default_rng(1), dict(DEFAULTS))
    assert (world["topic_effects"][0] != 0).sum() == 100


def test_wilson_and_verdict():
    lo, hi = wilson(40, 100)
    assert lo == pytest.approx(0.309, abs=0.002) and hi == pytest.approx(0.498, abs=0.002)
    assert verdict(0.81, 0.95) == "ordering generalises"
    assert verdict(0.3, 0.5).startswith("ordering is world-specific")
    assert verdict(0.5, 0.7) == "inconclusive"


def test_summarise_counts_strict_wins():
    rows = [{"frac_hidden": 0.1 * i, "sq_err": {"naive": 1.0, "no_text": 1.0, "no_y": 1.0, "full": 0.1 * (i + 1)}}
            for i in range(10)]
    s = summarise(rows)
    assert s["primary"]["full_beats_both"] == 9
    assert s["mechanism"]["met"]


def test_runner_refuses_existing_output(tmp_path):
    (tmp_path / "runs.jsonl").write_text("{}\n")
    proc = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_eval.py"), str(tmp_path)],
                          capture_output=True, text=True)
    assert proc.returncode != 0
    assert (tmp_path / "runs.jsonl").read_text() == "{}\n"
