# Substance

## What an expert learns

The synthetic advantage of text-aware imputation in Figure 5(a) comes from one fixed world: over 100 independently drawn worlds from the same distribution, full imputation beat both baselines in 46 (Wilson 95% interval 0.366 to 0.557), and its error rises with the share of hidden treatments (Spearman 0.735).

## Strongest objection

Our worlds are not the paper's world. The reimplementation uses numpy's newer generator, keeps the released code's topic sd of 0.2 rather than Appendix D's 0.5, and fits a nearly unregularised logistic regression on complete rows, which may overfit 4,334 word features when many treatments are hidden. A regularised imputation model, or worlds restricted to a moderate hidden share, could restore the paper's ordering; neither was run.

## Auditor verdict

Accept. All 10 claims in claims.json trace to a results file or a fidelity document, every display value appears on the built site, and the primary count (46 of 100) was recomputed by an independent validator (19 of 19 checks) and reproduced by a clean rerun (400 of 400 squared errors identical). The strongest objection above is stated on the site under Limits and is not tested; the finding is scoped to the reimplementation's worlds, not to the paper's seed 42 world.
