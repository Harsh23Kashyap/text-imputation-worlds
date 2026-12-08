# Baseline fidelity

Written before the baseline ran. The Verdict section was added after.

## Reported

Figure 5(a), synthetic panel (page 8 of D18-1488). Squared error against the same-sample full-data estimate, averaged over 10 runs. Read from the plot, so values are approximate to about half an order of magnitude: at 10^3 to 10^4 rows, naive and no text sit near 10^-2; full and no y fall to about 10^-4 by 10^4 rows. The reported ordering is full and no y below naive and no text by roughly two orders of magnitude.

## Ours

Two baselines, both on a development slice only.

1. Released-code replay: the authors' `missing_data.py` at commit 1baf243, run unmodified from private/ (the code has no license, so it stays there), synthetic data, V = 4,334, at 10^3 and 10^4 rows, k = 2 repeats. Differences from the paper's run: numpy 2.2.6 and scikit-learn 1.6.1 instead of 2018 versions, k = 2 instead of 10 (the code reseeds with 42 at the start of every repeat, so extra repeats should be identical; k = 2 tests that).
2. Our reimplementation (src/md_sim.py), the same distribution and settings as the released code, with an independent seed per repeat. Development seeds 9001 to 9008 at 2,000 rows and 10,000 rows.

## Tolerance

- Replay passes if, at 10^4 rows, full and no y are each at least 10 times smaller than naive and no text, and full lies within [10^-5, 10^-3].
- Replay repeats: the two repeats are identical to 6 significant figures (confirms the reseeding reading).
- Reimplementation: it is a fidelity check only if its seed-42-style single world shows the ordering; since its random stream differs from numpy's legacy stream, it cannot reproduce the seed 42 world. It is judged on whether the ordering holds across independent worlds, and that question is the extension, so no pass threshold is set for it here.

## Verdict

Run 2026-12-06 (actual local execution). Receipts: private/baseline-upstream/receipt-logn3.json.gz and receipt-logn4.json.gz (replay, private because the code is unlicensed), results/baseline/receipt-dev-n2000.json.gz and receipt-dev-n10000.json.gz (reimplementation).

Replay, squared error at 10^4 rows: naive 6.4e-4, no text 4.6e-4, no y 1.2e-4, full 9.1e-5. At 10^3 rows: naive 7.4e-6, no text 1.2e-4, no y 1.7e-4, full 6.1e-5. Standard error printed as 0.0 for every method at both sizes, so the two repeats were identical, as the reseeding reading predicted.

- Direction of the ordering at 10^4 rows: holds (full < no y < no text < naive).
- Size of the gap at 10^4 rows: outside tolerance. Naive is 7.0 times full and no text is 5.0 times full; the tolerance asked for 10 times. Naive and no text sit near 5 x 10^-4, not near 10^-2.
- Full within [10^-5, 10^-3]: holds (9.1e-5).
- At 10^3 rows naive has the smallest error of the four, so the ordering does not appear there.

Decision: the released code, run today, shows the paper's direction at 10^4 rows with a gap about one order of magnitude smaller than the figure. Library versions differ from 2018 and the figure is read by eye, so the cause is not settled; this is recorded as a partial match, not a pass.

Reimplementation, 8 independent development worlds: full beat both naive and no text in 4 of 8 worlds at 2,000 rows and 3 of 8 at 10,000 rows. The log10 ratio of naive to full error had a standard deviation of 1.5 across worlds at 10,000 rows. The single fixed world behind the figure is therefore one draw from a wide spread, which is what the extension tests.
