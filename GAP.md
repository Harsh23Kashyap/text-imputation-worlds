# Gap

## Demonstrated

Wood-Doughty, Shpitser and Dredze (EMNLP 2018) show that when a binary treatment is missing at random given confounder, outcome and bag-of-words text, multiple imputation from p(A | C, Y, T) recovers the full-data effect estimate better than complete-case analysis (naive) or imputation without text (no text). Evidence: Figure 5(a), synthetic data from Appendix D with 4,334 binary word features, and Yelp reviews. Assumptions: the missingness is MAR given (C, Y, T), the confounder C is the only common cause, and the imputation model is logistic regression on the bag of words.

## Reproducible here

The synthetic half. It needs numpy and scikit-learn only, and one world at 10,000 rows runs in about 1 second (timed today). The released code was run unmodified on a development slice; it shows the paper's direction at 10^4 rows with a smaller gap than the figure (BASELINE_FIDELITY.md). The Yelp half needs the Yelp dataset and is out of scope.

## Weakness

The synthetic curves come from one fixed world. The released code calls np.random.seed(42) at the start of every repeat, so the word effects, the missingness weights and the samples are the same in all 10 repeats, and its error bar divides by sqrt(rows), not sqrt(repeats). In our 8 independent development worlds at 10,000 rows, full beat both naive and no text in 3. Two further points the paper does not state: the missingness probability is clipped to 0.01 or 0.99 for 87% to 96% of rows (measured on the 8 development worlds at 10,000 rows), and the sum of 4,334 word weights shifts the hidden fraction from 9% to 90% between worlds.

## Prior work

The paper itself notes that results depend on the data-generating distribution (Section 6.1) and that asymptotic consistency gives no finite-sample guarantee (Section 6). It does not vary the world. Later work was not searched at quick depth.

## Outcomes

- Useful: a cohort of independent worlds pins down how often the paper's ordering holds, with a 95% interval no wider than 0.2.
- Tie or inconclusive: the interval straddles the 0.6 to 0.8 band.
- Failure: the reimplementation cannot run the cohort, or the seal breaks.
