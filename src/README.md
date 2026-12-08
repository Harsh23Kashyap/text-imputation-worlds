# src

`md_sim.py` reimplements the synthetic missing-treatment experiment from Appendix D of the paper: it draws one world per seed, hides treatments through a text-based missingness model, and scores four estimators (naive, no text, no y, full) by squared distance from the same-sample full-data estimate. Written from the paper and our reading of the released code; no upstream code is copied.
