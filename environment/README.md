# Environment

Needs uv (https://docs.astral.sh/uv/). On a fresh machine:

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

`uv sync --frozen` installs the exact versions in uv.lock (Python 3.12, numpy 2.2.6, scikit-learn 1.6.1, scipy 1.15.3, pytest 8.3.5). No network access is needed after install, and no credentials are read.
