"""After the fact (chosen once probe 14's table was seen): N1 made milder. From day end - S on, perishables are ordered up to
f x (S + 1) days of the arm's mean sales if that is more than the arm orders. end = 180 is the end-game; end = 90 is the
control, the same edit in mid-episode, which shows how much is simply better stock. f is scanned, so its best value is
picked with hindsight: read it as what an optimiser could find."""
import numpy as np
from p14_endvalue import both
from p3_endgame import BASES
from rtkit import store


def mild(make, f, end):
    def new(osp, asp, seed):
        act, t = make(osp, asp, seed), -1

        def g(obs):
            nonlocal t
            t += 1
            a, S, keep = {k: v.copy() for k, v in act(obs).items()}, obs["shelf_life"], obs["soldout_hist"] == 0
            mu = (obs["sales_hist"] * keep).sum(1) / np.maximum(keep.sum(1), 1)
            want = np.maximum(np.ceil((f * mu * (S + 1) - obs["on_hand"].sum(1) - obs["pipeline"].sum(1)) / obs["case_pack"]), 0)
            a["order"] = np.where((S > 0) & (t >= end - S) & (t < end - 1), np.maximum(a["order"], want), a["order"]).astype(np.int64)
            return a
        return g
    return new


pairs = [(store(w), s) for w in range(100, 110) for s in range(3)]
for b, m in BASES.items():
    base = np.array([both(w, s, m) for w, s in pairs])
    for f in (.3, .4, .5, .6, .7):
        line = f"{b:24s} f = {f}"
        for end in (180, 90):
            d = np.array([both(w, s, mild(m, f, end)) for w, s in pairs]) - base
            line += f"   end {end}: new {d[:, 0].mean():8.2f} (se {d[:, 0].std(ddof=1) / 30**.5:5.2f}) old {d[:, 1].mean():8.2f}"
        print(line, flush=True)
