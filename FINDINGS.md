# Findings

Paper: Wood-Doughty, Shpitser and Dredze, "Challenges of Using Text Classifiers for Causal Inference", EMNLP 2018 (D18-1488). Question: does the synthetic ordering in Figure 5(a), where full imputation beats complete-case analysis (naive) and imputation without text (no text), hold across independently drawn worlds?

## Primary result

Label: actual local execution, separately implemented local validation, clean rerun.

Across 100 independent synthetic worlds (seeds 0 to 99, 10,000 rows each), full imputation had a lower squared error than both naive and no text in 46 of 100 worlds (0.46, Wilson 95% interval 0.366 to 0.557). The sealed protocol set the rule in advance: an upper bound at or below 0.6 means the ordering depends on the world drawn. The upper bound is 0.557, so by that rule the ordering is world-specific. The half-width is about 0.096, inside the 0.1 precision floor, so the result is not inconclusive.

Source: results/eval/summary.json. Validator recomputation: results/extension-validation.json (19 of 19 checks pass, 6 of 6 planted corruptions rejected).

## Controls beside it

The controls are the paper's own baselines, computed on the same rows and the same missingness mask in every world.

- Full beat naive alone in 50 of 100 worlds and no text alone in 54 of 100.
- Mean squared error over the 100 worlds: naive 4.3e-4, no text 2.8e-4, no y 9.8e-4, full 8.4e-4. Medians: naive 7.6e-5, no text 8.7e-5, no y 5.3e-5, full 5.2e-5. Full has the lowest median but a higher mean than both baselines, so its losses are large when they happen.
- No y (imputation from confounder and text, no outcome) beat both baselines in 38 of 100 worlds.

Source: results/eval/summary.json, results/findings-breakdown.json.

## Why it varies

The share of rows with a hidden treatment ranged from 2.2% to 98.7% across the 100 worlds. This share comes from the sum of 4,334 random word weights in the missingness model. Spearman correlation between the hidden share and log10 of full's squared error was 0.735 (p 3.4e-18); the protocol predicted above 0.3. Splitting at the median hidden share (0.507), full beat both baselines in 29 of 50 lower-hidden worlds and 17 of 50 higher-hidden worlds. The split was not in the protocol and is descriptive only.

## Baseline fidelity

Label: released-output replay (released code run unmodified on a development slice).

The authors' released code, run today with numpy 2.2.6 and scikit-learn 1.6.1, gives at 10^4 rows: naive 6.4e-4, no text 4.6e-4, no y 1.2e-4, full 9.1e-5. The direction matches Figure 5(a). The gap is 5 to 7 times instead of the roughly 100 times read from the figure, and our tolerance asked for 10 times, so this is a partial match. At 10^3 rows naive had the smallest error of the four. The released code reseeds with 42 at the start of every repeat, so its 10 repeats use one world; our two replay repeats were identical (standard error 0.0).

## Difference in setup

The paper's curves describe one fixed world. Our cohort draws a fresh world per seed from the same Appendix D distribution with the released code's settings. The ordering can hold in the world the paper drew and still hold in only 46 of 100 worlds drawn here. Our reimplementation uses numpy's newer random generator, so it cannot rebuild the paper's seed 42 world, and we did not test that world with our code.

## Rerun

Label: clean rerun. A second run in the same locked environment, with bytecode and user site packages off, gave 400 of 400 per-world squared errors bit-identical and the same win count of 46 (results/rerun.json). No receipt was written for the rerun.

## What failed or was not clean

- The baseline gap did not meet the 10 times tolerance (partial match, above).
- scikit-learn printed overflow and divide-by-zero RuntimeWarnings during fitting. All 400 squared errors are finite. The cause was not investigated.
- The missingness probability is clipped to 0.01 or 0.99 for most rows (87% to 96% on the 8 development worlds at 10,000 rows), which the paper does not state.

## Limits

- Synthetic data only, at one size (10,000 rows). The Yelp half of the paper was not run.
- One data-generating distribution with the released code's settings (topic effect sd 0.2), not the 0.5 given in Appendix D.
- Imputation is logistic regression with near-zero regularisation (C = 1e8), as in the released code. A regularised model may change the counts.
- Figure 5(a) values were read by eye from the plot.
- Later work was not searched.

## Unrun

- The paper's own seed 42 world under our reimplementation (not possible with numpy's newer generator; needs the legacy np.random stream).
- Other row counts, Appendix D's topic sd of 0.5, and a regularised imputation model (candidates 2 and 3 in IDEAS.md).
- The Yelp experiment and the measurement-error experiment.
- A receipt for the rerun: wrap the rerun command in prt.integrity.run_with_receipt.
