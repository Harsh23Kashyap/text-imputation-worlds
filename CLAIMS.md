# Claims

Every sentence and number for the site or the email. Evidence paths are relative to the package root.

## C1

Across 100 independent synthetic worlds of 10,000 rows, full imputation beat both complete-case analysis and text-free imputation in 46 of 100 worlds (Wilson 95% interval 0.366 to 0.557).

- Label: actual local execution
- Evidence: results/eval/summary.json#/primary/full_beats_both, results/eval/summary.json#/primary/wilson95, results/extension-validation.json#/passed
- Display values: 100, 10,000, 46, 0.366, 0.557, 95

## C2

By the rule sealed before the run (upper bound at or below 0.6), the paper's synthetic ordering depends on the world drawn.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json, results/eval/summary.json#/primary/verdict
- Display values: 0.6

## C3

Full beat complete-case analysis alone in 50 of 100 worlds and text-free imputation alone in 54 of 100.

- Label: actual local execution
- Evidence: results/findings-breakdown.json#/full_beats_naive, results/findings-breakdown.json#/full_beats_no_text
- Display values: 50, 54, 100

## C4

Mean squared error: naive 4.3e-4, no text 2.8e-4, no y 9.8e-4, full 8.4e-4; medians naive 7.6e-5, no text 8.7e-5, no y 5.3e-5, full 5.2e-5.

- Label: actual local execution
- Evidence: results/eval/summary.json#/secondary
- Display values: 4.3e-4, 2.8e-4, 9.8e-4, 8.4e-4, 7.6e-5, 8.7e-5, 5.3e-5, 5.2e-5

## C5

The hidden share of treatments ranged from 2.2% to 98.7% across worlds, and its Spearman correlation with log10 of full's error was 0.735 (predicted above 0.3).

- Label: actual local execution
- Evidence: results/findings-breakdown.json#/frac_hidden_min, results/findings-breakdown.json#/frac_hidden_max, results/eval/summary.json#/mechanism
- Display values: 2.2%, 98.7%, 0.735, 0.3, 10

## C6

Full beat both baselines in 29 of 50 lower-hidden worlds and 17 of 50 higher-hidden worlds (descriptive split at the median, not in the protocol).

- Label: actual local execution
- Evidence: results/findings-breakdown.json#/low_hidden, results/findings-breakdown.json#/high_hidden
- Display values: 29, 50, 17

## C7

The released code, run unmodified today at 10,000 rows, gives naive 6.4e-4, no text 4.6e-4, no y 1.2e-4, full 9.1e-5: the paper's direction with a 5 to 7 times gap, a partial match.

- Label: released-output replay
- Evidence: BASELINE_FIDELITY.md
- Display values: 10,000, 6.4e-4, 4.6e-4, 1.2e-4, 9.1e-5, 5, 7

## C8

The released code reseeds with 42 at the start of every repeat, so its 10 repeats use one world.

- Label: authored diagnostic
- Evidence: BASELINE_FIDELITY.md, GAP.md
- Display values: 42, 10

## C9

A clean rerun gave 400 of 400 per-world squared errors bit-identical and the same win count of 46.

- Label: clean rerun
- Evidence: results/rerun.json
- Display values: 400, 46

## C10

A separate validator passed 19 of 19 checks and rejected 6 of 6 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed
- Display values: 19, 6
