# Paper selection

Shortlist kept to 2 candidates (speed-first instruction). Candidate 1 passed the feasibility gate, so candidate 2 was not gated.

Chosen paper: Challenges of Using Text Classifiers for Causal Inference (EMNLP 2018). Reproduced result: the synthetic missing-data curves of Figure 5(a).

## Candidate 1: Challenges of Using Text Classifiers for Causal Inference

- Venue and year: EMNLP 2018, pages 4586 to 4598. ACL Anthology D18-1488, DOI 10.18653/v1/D18-1488
- Authors: Zach Wood-Doughty, Ilya Shpitser, Mark Dredze (last author). All three list Johns Hopkins University (Department of Computer Science; Dredze also Center for Language and Speech Processing and Malone Center). Verified on the PDF title block and on his publications page.
- Open-access URL: https://aclanthology.org/D18-1488.pdf (CC BY 4.0, ACL Anthology policy for 2016 and later)
- Code: https://github.com/zachwooddoughty/emnlp2018-causal, commit 1baf24334a079638fb044eace3b52256f964b384. No LICENSE file in the repository (checked by listing the shallow clone). The code stays in private/ and the mechanism is reimplemented.
- Data: the synthetic experiment generates its own data from the distribution in Appendix D, so no data license applies. The Yelp half needs the Yelp dataset, which is released under Yelp's own terms; it is out of scope and its terms were not reviewed.
- Feasibility gate:
  - Authorship: pass
  - Access: pass (open PDF)
  - Artifact: pass with reimplementation (unlicensed code; numpy and scikit-learn logistic regression only)
  - Data: pass (synthetic only)
  - Compute fit: pass. Each run fits three logistic regressions on a binary bag of words with 4,334 features. Capping sample size at about 3 x 10^4 keeps the dense matrix near 1 GB and the sweep within an estimated 10 to 15 minutes on a laptop CPU. This estimate is conservative and has not been timed.
  - Scale: pass. In Figure 5(a) the synthetic no text and naive curves sit near 10^-2 while full and no y fall to about 10^-4 by 10^4 rows, so the gap shows below the cap.
- Substance scores: scientific value 20/30, centrality 15/25, headroom 16/20, scale invariance 12/15, application and fit 7/10. Total 70/100.
- Why it was chosen: it was the first candidate to pass, it is an analysis with public code and generated data, it needs no LLM generation and no user posts, and the code has points worth testing (see open questions in READ_COVERAGE.json).

## Candidate 2: Confidence-Weighted Linear Classification for Text Categorization

- Venue and year: Journal of Machine Learning Research 13:1891 to 1926, 2012
- Authors: Koby Crammer, Mark Dredze, Fernando Pereira (as listed on his publications page)
- Not gated: candidate 1 passed first. His software page says the confidence-weighted library is available by email only, so a reproduction would be a reimplementation.

## Gate rule applied

First candidate that passes with pip code, public or generated data and a primary experiment under 30 minutes of CPU including its clean rerun.
