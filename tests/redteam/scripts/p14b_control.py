"""Control for probe 14, written after its profit table was seen: do the end-games that pay for the heuristic under the new
end value also help around a pretended end in mid-episode, where no end value is near? If so, they are better stock
control and not an end-game. Edits act only on the days before `end`; then the heuristic plays on as shipped."""
import numpy as np
from p14_endvalue import both
from rtkit import store
from experiments.arms import heuristic


def before(kind, end):
    def new(osp, asp, seed):
        act, t = heuristic.make(osp, asp, seed), -1

        def f(obs):
            nonlocal t
            t += 1
            a = {k: v.copy() for k, v in act(obs).items()}
            S, oh, keep = obs["shelf_life"], obs["on_hand"], obs["soldout_hist"] == 0
            mu = (obs["sales_hist"] * keep).sum(1) / np.maximum(keep.sum(1), 1)
            if kind == "run down" and end - 7 <= t < end:
                most = np.maximum(np.ceil((mu * (end - t) - oh.sum(1) - obs["pipeline"].sum(1)) / obs["case_pack"]), 0)
                a["order"] = np.where(S > 0, np.minimum(a["order"], most), a["order"]).astype(np.int64)
            if kind == "N2" and end - 3 <= t < end:
                youngest = np.where(oh.any(1), np.argmax(oh > 0, axis=1), 0)
                a["price"] = np.where((S > 0) & (oh.sum(1) > mu * (S - youngest)), np.minimum(a["price"], 3), a["price"])
            if kind == "N3" and end - 3 <= t < end:
                a["order"] = np.where(S > 0, 0, a["order"]).astype(np.int64)
            return a
        return f
    return new


pairs = [(store(w), s) for w in range(100, 110) for s in range(3)]
base = np.array([both(w, s, heuristic.make) for w, s in pairs])
for kind in ("run down", "N2", "N3"):
    for end in (60, 90, 120, 180):
        d = np.array([both(w, s, before(kind, end)) for w, s in pairs]) - base
        print(f"heuristic, {kind:9s} before day {end:3d}: gain new {d[:, 0].mean():8.2f} (se {d[:, 0].std(ddof=1) / 30**.5:5.2f})   old {d[:, 1].mean():8.2f} (se {d[:, 1].std(ddof=1) / 30**.5:5.2f})")
