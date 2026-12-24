"""Assignment rules for case packs, shelf lives and book lead times (env_spec 15.3: P33 to P38, P42;
section 16 item 23; D-0114 to D-0116, D-0119). They run where a world is generated (T2.6), not in the
daily loop, and read only chain-wide inputs in SKU position order: mu_bar (P22, from train data) and the
shelf-life class (from a hash of item_id, P37)."""
import numpy as np

DEFAULTS = {  # env_spec 15.3; equal to configs/params/operating_t25.json's defaults (test_params.py)
    "case_pack_grid": [1, 2, 3, 4, 6, 8, 12, 16, 24],              # P33
    "kappa_pack": 2.0,                                              # P34, days of mean item-store sales
    "pack_min": {"perishable": 4, "non_perishable": 12},            # P42
    "shelf_days": {"short": [3, 7], "medium": [8, 21]},             # P35, P36
    "lead_time": {"short": 1, "medium": 1, "non_perishable": 1},    # P38 (CITED, D-0124)
}
CLASSES = ("short", "medium", "non_perishable")


def _classes(shelf_class):
    cls = list(shelf_class)
    bad = set(cls) - set(CLASSES)
    if bad:
        raise ValueError(f"unknown shelf-life class {sorted(bad)}; expected one of {CLASSES}")
    return cls


def case_packs(mu_bar, shelf_class, params=None):
    """P34: max(pack_min of the class, the largest grid value at or below kappa_pack x mu_bar, or 1)."""
    p = params or DEFAULTS
    out = []
    for m, c in zip(mu_bar, _classes(shelf_class), strict=True):
        n = max((g for g in p["case_pack_grid"] if g <= p["kappa_pack"] * m), default=1)
        out.append(max(p["pack_min"]["non_perishable" if c == "non_perishable" else "perishable"], n))
    return np.array(out, dtype=np.int64)


def shelf_lives(mu_bar, shelf_class, params=None):
    """P37 (D-0115): within a perishable class, S = S_hi - floor(m (k - 1) / n_c), with m = S_hi - S_lo + 1,
    n_c the class's SKU count and k the place in ascending mu_bar, ties by SKU position. 0 for
    non-perishables (section 10)."""
    # shortcut: L19, shelf life falls with the sales rank by a deterministic rule, so the slowest items
    # always get the longest lives; matters for spoilage and for which SKUs cannot be stocked at list
    p = params or DEFAULTS
    mu, cls = list(mu_bar), _classes(shelf_class)
    if len(mu) != len(cls):
        raise ValueError("mu_bar and shelf_class must have one entry per SKU")
    out = np.zeros(len(cls), dtype=np.int64)
    for c in ("short", "medium"):
        rank = sorted((i for i, x in enumerate(cls) if x == c), key=lambda i: (mu[i], i))
        lo, hi = p["shelf_days"][c]
        for k, i in enumerate(rank):  # k = k_i - 1
            out[i] = hi - (hi - lo + 1) * k // len(rank)
    return out


def book_lead_times(shelf_class, params=None):
    """P38: the book lead time of each SKU's class, in days."""
    p = params or DEFAULTS
    return np.array([p["lead_time"][c] for c in _classes(shelf_class)], dtype=np.int64)
