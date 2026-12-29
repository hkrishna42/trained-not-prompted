"""Two constructed arms on constructed pairs, for the tests of analysis/confirm.py. Every value was chosen by hand and nothing here is
a result."""
import numpy as np

from analysis import confirm as A

NAN = np.nan


def cents(*v):
    return [x / 100 for x in v]


def data(policy, other, *, a="ppo", b="heuristic", bound=1.5, lost=(), crashed=(), unplayed=(), removed=(), known=(), x=(0.0,), gap=None, naive=None, names=None):
    """Two arms on constructed pairs of two worlds, with NS as given: naive earns 0 and oracle 1, so NS is the profit.
    policy and other are (pairs), (pairs, seeds) or (pairs, levels, seeds). lost (to a machine), crashed (own error) and unplayed
    are places in them, and so is removed (somebody took its file away, by D-0007). known: (arm, place, NS) of a missing episode's result that is still on
    file. bound: the hindsight bound's gap as a multiple of the oracle's."""
    ns = {a: np.array(policy, float), b: np.array(other, float)}
    ns = {k: v[:, None, None] if v.ndim == 1 else v[:, None, :] if v.ndim == 2 else v for k, v in ns.items()}
    n, levels = ns[a].shape[:2]
    cause = {k: np.full(v.shape, "", object) for k, v in ns.items()}
    decided = {k: np.full(v.shape, "", object) for k, v in ns.items()}
    for places, word in ((lost, "machine-lost"), (crashed, "programming-error"), (unplayed, "not-run"), (removed, "file-removed")):
        for arm, at in places:
            ns[arm][at], cause[arm][at], decided[arm][at] = NAN, word, "D-0007" if word == "file-removed" else ""
    gap = np.ones((n, levels)) if gap is None else np.array(gap, float)
    low = np.zeros((n, levels)) if naive is None else np.array(naive, float)
    half = (n + 1) // 2
    pairs = [(f"W{1 + i // half}", i % half) for i in range(n)]
    on_file = {arm: [(at, low[at[:2]] + value * gap[at[:2]]) for who, at, value in known if who == arm] for arm in ns}
    more = {"known": on_file, "decided": decided} if known or removed else {}  # the code of T3.7b has neither
    return A.Data(a, b, pairs, {k: low[..., None] + v * gap[..., None] for k, v in ns.items()}, cause, low, low + gap,
                  low + bound * gap, np.array(x, float), names or {}, **more)


def simple(d, **kw):
    """The other arm at 0, so the differences are d themselves."""
    return data(d, np.zeros(len(d)), **kw)


def ten(ns, *lowest):
    """ns, (pairs) or (pairs, levels), for ten training seeds alike. lowest: (place, NS): there seed 100 has it, and the mean stays."""
    out = np.repeat(np.array(ns, float)[..., None], 10, -1)
    for at, low in lowest:
        out[at] = [low, *[(10 * out[at][0] - low) / 9] * 9]
    return out
