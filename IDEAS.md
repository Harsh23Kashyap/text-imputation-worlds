# Ideas

## Candidates

1. World variation. Rerun the synthetic experiment over many independently drawn worlds (word effects and missingness weights redrawn per seed) and count how often full beats naive and no text. Tests whether Figure 5(a) describes the distribution or one draw.
2. Outcome in text. Zero the outcome's effect on the words, so the text carries no information about Y, and check whether no y stops matching full. Tests the paper's synthetic claim that no y matches full.
3. Clipping. Scale the word missingness weights by 1/sqrt(V) so the hidden probability is rarely clipped, and measure how the gap between methods changes.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself, whose Section 6.1 says the results depend on the data-generating distribution but does not vary it.

## Chosen hypothesis

Candidate 1. Mechanism: each world draws 4,334 word missingness weights with sd 0.1, and their sum moves the hidden fraction between about 9% and 90%; the imputation model is fitted on the complete rows only, with 4,335 or more features. So the full method's error should rise with the hidden fraction, and the ordering should hold in only some worlds.

Prediction at 10,000 rows over 100 independent worlds:
- Supported: the 95% Wilson interval for the share of worlds where full beats both naive and no text lies at or below 0.6.
- Refuted: the interval lies at or above 0.8 (the ordering generalises).
- Otherwise inconclusive.
Mechanism check: Spearman correlation between hidden fraction and log10 of full's squared error above 0.3.
