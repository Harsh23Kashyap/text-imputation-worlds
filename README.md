# Text-aware imputation across fresh synthetic worlds

An independent study of Wood-Doughty, Shpitser and Dredze, "Challenges of Using Text Classifiers for Causal Inference" (EMNLP 2018, https://aclanthology.org/D18-1488/). It reimplements the paper's synthetic missing-treatment experiment (Figure 5(a), Appendix D) and asks whether its ordering of methods holds when each run draws a new world from the same distribution.

## Question

In Figure 5(a), full imputation (confounder, text and outcome) has a lower error than complete-case analysis (naive) and imputation without text (no text). Does that ordering hold across independently drawn worlds?

## Finding

Across 100 synthetic worlds (seeds 0 to 99, 10,000 rows each), full imputation beat both naive and no text in 46 of 100 worlds (Wilson 95% interval 0.366 to 0.557). The rule sealed before the run says an upper bound at or below 0.6 means the ordering depends on the world drawn, so it does here.

Controls, on the same rows and missingness mask in each world: full beat naive alone in 50 of 100 worlds and no text alone in 54 of 100. Mean squared error: naive 4.3e-4, no text 2.8e-4, no y 9.8e-4, full 8.4e-4. Full has the lowest median (5.2e-5) but a higher mean than both baselines.

Main limit: the paper's curves describe one fixed world, and our reimplementation cannot rebuild that world. This is a difference in setup. It does not show that the paper's figure is wrong.

## What was reproduced, extended and measured

- Reproduced: the authors' released code, run unmodified at 10,000 rows, gives naive 6.4e-4, no text 4.6e-4, no y 1.2e-4, full 9.1e-5. That is the paper's direction with a 5 to 7 times gap instead of the roughly 100 times read from the figure, so a partial match. The released code reseeds with 42 at the start of every repeat, so its 10 repeats use one world.
- Extended: a separate numpy and scikit-learn reimplementation (`src/md_sim.py`) run on 100 fresh worlds under a sealed protocol (`PROTOCOL.md`, `results/freeze.json`).
- Measured: the share of hidden treatments ranged from 2.2% to 98.7% across worlds. Its Spearman correlation with log10 of full's error was 0.735 (the protocol predicted above 0.3).
- The site (`website/`) lets a reader pick any of the 100 worlds, compare two worlds and export a pair with provenance.

## Install and run

Needs uv and Python 3.12. From this folder:

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
python3 validate/validate_eval.py results/eval "$(mktemp -d)/validation.json"
environment/.venv/bin/python scripts/run_eval.py "$(mktemp -d)/rerun"
```

The validator uses the standard library only. The full run takes about 2 minutes on a laptop CPU and refuses to write into an existing results folder. To compare a rerun with the sealed run, see `validate/compare_rerun.py`.

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the base path (default `./`).

## Evidence labels

Each claim in `CLAIMS.md` and `claims.json` carries one label: actual local execution, locally frozen, released-output replay, authored diagnostic, separately implemented local validation, clean rerun or locally QA checked. A validator recomputed the primary result from raw outputs (19 of 19 checks, 6 of 6 planted corruptions rejected), and a clean rerun matched 400 of 400 per-world errors.

## Limits

- Synthetic data only, at one size (10,000 rows). The paper's Yelp experiment was not run.
- Topic effect sd 0.2 as in the released code, not the 0.5 given in Appendix D.
- Imputation is logistic regression with near-zero regularisation (C = 1e8). A regularised model may change the counts.
- Figure 5(a) values were read by eye from the plot. Later work was not searched.
- scikit-learn printed overflow warnings during fitting; all 400 squared errors are finite.

## Licenses and credits

Our code is MIT (`LICENSE`). The paper is CC BY 4.0 via the ACL Anthology. The authors' code has no license and is not included here. See `THIRD_PARTY_NOTICES.md` and `DATA_AND_LICENSES.md`.

Built by Harsh Kashyap.

An independent study of "Challenges of Using Text Classifiers for Causal Inference"; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
