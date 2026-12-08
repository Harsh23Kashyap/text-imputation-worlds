# Feasibility

## Tools

- Python 3.12.13 (managed by uv 0.11.31), numpy 2.2.6, scikit-learn 1.6.1, scipy 1.15.3, pytest 8.3.5. Lockfile: environment/uv.lock.
- Install commands used: `cd environment && uv lock && uv sync`.

## Inputs

- Paper PDF, sha256 a8aa6908e2f536dd92efa8507d4ae4c1d7bec41c4df7f564aea567a1f25fcdc2.
- Released code https://github.com/zachwooddoughty/emnlp2018-causal at commit 1baf24334a079638fb044eace3b52256f964b384, no license, kept in private/ and run only there. The public code in src/ is a separate reimplementation.
- No external data: the synthetic data is generated from seeds.

## Preflight

- Tests: `environment/.venv/bin/python -m pytest -q tests`, 8 passed.
- Timing: one world at 10,000 rows took 1.5 s; 8 worlds at 10,000 rows took 8.7 s including start-up. 100 worlds are expected to take under 3 minutes.
- Memory: the text matrix at 10,000 rows is 10,000 x 4,334 float64, about 350 MB.
- On this Mac, numpy matmul through Accelerate prints spurious divide and overflow warnings; a direct check against einsum gave a largest difference of 3.0e-14, and the code asserts the result is finite.
