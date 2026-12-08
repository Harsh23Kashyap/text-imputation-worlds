"""Reimplementation of the synthetic missing-data experiment (Wood-Doughty, Shpitser, Dredze, EMNLP 2018,
Section 5 and Appendix D). Written from the paper and from reading the authors' code; no code is copied.

Settings that follow the released code where it differs from Appendix D:
  topic effect sd 0.2 (Appendix D says 0.5), only max(100, V // 50) word effects nonzero,
  and the Appendix D expression is used as the probability that A is hidden.
Deliberate changes from the released code: every repeat gets its own seed, and the standard error
is taken over repeats.
"""
import numpy as np
from sklearn.linear_model import LogisticRegression

METHODS = ("naive", "no_text", "no_y", "full")

DEFAULTS = {
    "vocab_size": 4334,
    "topic_std": 0.2,
    "missing_bias": 0.7,
    "missing_c": 0.2,
    "missing_y": -0.4,
    "missing_word_std": 0.1,
    "n_impute": 20,
    "y_text": True,
}


def sample_world(rng, cfg):
    v = cfg["vocab_size"]
    effects = rng.choice([-1.0, 1.0], (3, v)) * rng.normal(0.0, cfg["topic_std"], (3, v))
    n_nonzero = max(100, v // 50)
    keep = np.zeros(v)
    keep[:n_nonzero] = 1.0
    rng.shuffle(keep)
    effects *= keep
    if not cfg["y_text"]:
        effects[2] = 0.0
    word_missing = rng.normal(0.0, cfg["missing_word_std"], v)
    return {"topic_effects": effects, "word_missing": word_missing}


def sample_data(rng, n, world, cfg):
    c = (rng.random(n) < 0.4).astype(np.int8)
    a = (rng.random(n) < 0.4 - 0.3 * c).astype(np.int8)
    y = (rng.random(n) < 0.5 + 0.2 * c + 0.1 * a).astype(np.int8)
    e = world["topic_effects"]
    topic = 0.5 + c[:, None] * e[0] + a[:, None] * e[1] + y[:, None] * e[2]
    np.clip(topic, 0.01, 0.99, out=topic)
    t = (rng.random(topic.shape) < topic).astype(np.float64)
    del topic
    with np.errstate(all="ignore"):  # macOS Accelerate matmul raises spurious FP warnings; checked finite below
        text_term = t @ world["word_missing"]
    assert np.isfinite(text_term).all()
    p_hide = cfg["missing_bias"] + cfg["missing_c"] * c + cfg["missing_y"] * y + text_term
    p_hide = np.clip(p_hide, 0.01, 0.99)
    hidden = rng.random(n) < p_hide
    return c, a, y, t, hidden, p_hide


def p_y_given_ca(c, a, y):
    table = {}
    for ci in (0, 1):
        for ai in (0, 1):
            sel = (c == ci) & (a == ai)
            table[(ci, ai)] = y[sel].sum() / max(1, sel.sum())
    return table


def gformula(table, pc):
    return sum((pc if ci else 1 - pc) * (table[(ci, 1)] - table[(ci, 0)]) for ci in (0, 1))


def impute_effect(rng, c, a, y, features, hidden, pc, n_impute):
    obs = ~hidden
    model = LogisticRegression(C=1e8)
    model.fit(features[obs], a[obs])
    p1 = model.predict_proba(features[hidden])[:, 1]
    tables = []
    for _ in range(n_impute):
        a_imp = a.copy()
        a_imp[hidden] = (rng.random(p1.shape[0]) < p1).astype(np.int8)
        tables.append(p_y_given_ca(c, a_imp, y))
    mean_table = {k: np.mean([tb[k] for tb in tables]) for k in tables[0]}
    return gformula(mean_table, pc)


def one_run(seed, n, **overrides):
    cfg = dict(DEFAULTS, **overrides)
    rng = np.random.default_rng(seed)
    world = sample_world(rng, cfg)
    c, a, y, t, hidden, p_hide = sample_data(rng, n, world, cfg)
    pc = c.mean()
    tau_sc = gformula(p_y_given_ca(c, a, y), pc)
    obs = ~hidden
    est = {"naive": gformula(p_y_given_ca(c[obs], a[obs], y[obs]), c[obs].mean())}
    cf = c[:, None].astype(np.float64)
    yf = y[:, None].astype(np.float64)
    est["no_text"] = impute_effect(rng, c, a, y, np.hstack([cf, yf]), hidden, pc, cfg["n_impute"])
    est["no_y"] = impute_effect(rng, c, a, y, np.hstack([cf, t]), hidden, pc, cfg["n_impute"])
    est["full"] = impute_effect(rng, c, a, y, np.hstack([cf, yf, t]), hidden, pc, cfg["n_impute"])
    return {
        "seed": seed, "n": n, "y_text": cfg["y_text"], "tau_sc": tau_sc,
        "sq_err": {m: float((est[m] - tau_sc) ** 2) for m in METHODS},
        "estimates": {m: float(est[m]) for m in METHODS},
        "frac_hidden": float(hidden.mean()),
        "frac_clipped": float(np.mean((p_hide <= 0.01) | (p_hide >= 0.99))),
    }


def mechanism_auc_gain(seed, n, **overrides):
    """Held-out AUC for predicting Y from (C, A, T) minus AUC from (C, A): how much the text says about Y."""
    from sklearn.metrics import roc_auc_score
    cfg = dict(DEFAULTS, **overrides)
    rng = np.random.default_rng(seed)
    world = sample_world(rng, cfg)
    c, a, y, t, _, _ = sample_data(rng, n, world, cfg)
    base = np.stack([c, a], axis=1).astype(np.float64)
    full = np.hstack([base, t])
    half = n // 2
    aucs = []
    for x in (base, full):
        model = LogisticRegression(C=1.0, max_iter=200).fit(x[:half], y[:half])
        aucs.append(roc_auc_score(y[half:], model.predict_proba(x[half:])[:, 1]))
    return float(aucs[1] - aucs[0])
