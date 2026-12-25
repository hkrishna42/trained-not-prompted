"""Deliberate breaks of experiments/ppo for T3.4, from test-engineer's reviews, named by the reviewers' IDs.
Round 1: 49 breaks (H1 to S1), H2 and A6 adapted after D-0258; the cited test file missed 26 of them.
Round 2: 24 more of other kinds (n01 to n24), written against the round 1 test file, which missed 19 of them
(n01 to n17, n20, n24) until round 2. So "all 49 caught" in round 1 was not a coverage figure: tests written
against a list of breaks catch that list, and the next 24 found 19 gaps. Not a test module: pytest does not
collect it. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/breaks_t34.py [ID ...]

Each break is an exact text replacement in a copy of experiments/ and tests/sim (the copy refuses an edit whose
text does not occur exactly once, and checks that experiments.ppo.train imports from the copy). The PPO tests,
experiments/tests/test_ppo.py, run against each copy and against an unchanged copy, the base, which must pass.
One copy at a time, one pytest process at a time. The SIGTERM test starts subprocesses, so it runs only against
the base and against the break of its own handler (S1); every other break runs the rest of the file. A break
is caught when the run fails tests (pytest exit 1); a collection error or a timeout is not counted as caught.
MISSED_AT_REVIEW names, for each break a review's test file missed, that review's round. Writes breaks.json
and result.json into
$HARNESS_RUN_DIR (or the folder given as --out), with the commit, the experiments tree and code_status."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODE = ("src", "experiments", "pyproject.toml", "uv.lock")
T, X, B = "train.py", "crosscheck.py", "sb3_ref.py"
ENCODE = '        z, _ = encode(obs, self.ck, self.specs)\n'
LEARN = '    learn(vec, net, rollouts, hp, seed, done, obs)\n    return cks'
SNAP = '    snap(rollouts)\n    return cks'
BREAKS = [  # (ID and name, file, old, new): old must occur exactly once in experiments/ppo/<file>
    # the hold
    ("H1 no hold in substitute", T, 'normalise(np.where(ck["held_cols"], ck["fixed_row"], raw), ck)', 'normalise(raw, ck)'),
    ("H2 decoder reads the held observation (the rule D-0258 replaced)", T,
     'return decode(a, obs, self.ck["q_max"], self.ck["levels"])',
     'return decode(a, held_obs(obs, self.ck["fixed"]), self.ck["q_max"], self.ck["levels"])'),
    # the normaliser never sees a held input move, and no evaluation updates it
    ("N1 training normaliser sees raw, no refusal", T, 'x = np.where(self.held_cols, self.fixed_row, raw) ', 'x = raw '),
    ("N2 evaluation updates a private running normaliser in Policy", T, ENCODE,
     '        r_ = features(obs, self.specs); c_ = self.ck; n_ = c_["count"] + len(r_); d_ = r_.mean(0) - c_["mean"]\n'
     '        self.ck = {**c_, "mean": c_["mean"] + d_ * len(r_) / n_, "var": (c_["var"] * c_["count"] + r_.var(0) * len(r_)'
     ' + d_**2 * c_["count"] * len(r_) / n_) / n_, "count": n_}\n' + ENCODE),
    ("N3 evaluation updates the checkpoint's normaliser in place", T, ENCODE,
     '        self.ck["mean"] = self.ck["mean"] * 0.99 + 0.01 * features(obs, self.specs).mean(0)\n' + ENCODE),
    # the feature map runs on the unheld observation, and declares what it reads
    ("F1 encode runs the feature map on the held observation", T,
     'return substitute(raw, scales(obs, specs), ck).astype(np.float32), raw',
     'return substitute(features(held_obs(obs, ck["fixed"]), specs), scales(obs, specs), ck).astype(np.float32), raw'),
    ("F2 features() computes every output from held values", T, 'f.value(fo if f.name in held else obs)', 'f.value(fo)'),
    ("F3 a feature reads pipeline without declaring it", T,
     'Feature("on_hand/capacity", ("on_hand", "capacity"), _per_cap("on_hand"), 1.0)',
     ('Feature("on_hand/capacity", ("on_hand", "capacity"), lambda o: (_sku("on_hand")(o) + _sku("pipeline")(o)'
     '.sum(1, keepdims=True)) / capacity(o), 1.0)')),
    # C_run at its structural scale, never in a clip field
    ("C1 substitute drops the (x - x_train)/s term", T, ' + (raw - ck["first"])[:, c] / scale[:, c]', ''),
    ("C2 encode ignores the structural scales", T, 'substitute(raw, scales(obs, specs), ck)', 'substitute(raw, np.ones_like(raw), ck)'),
    ("C3 C_run input clipped", T,
     '    z[:, c] = clipped((ck["first"] - ck["mean"]) / np.sqrt(ck["var"] + ck["eps"]), ck["clip"])[c] + (raw - ck["first"])[:, c] / scale[:, c]',
     '    z[:, c] = clipped(clipped((ck["first"] - ck["mean"]) / np.sqrt(ck["var"] + ck["eps"]), ck["clip"])[c] + (raw - ck["first"])[:, c] / scale[:, c])'),
    ("C4 C_run inputs count in the clip fields", T, 'other = ~held & ~c_run', 'other = ~held'),
    ("C5 shelf_life scale 1 instead of 30", T, '_sku("shelf_life"), 30.0', '_sku("shelf_life"), 1.0'),
    # each checkpoint is the state after its update
    ("K1 single: every checkpoint gets the final C_run", T, LEARN,
     '    learn(vec, net, rollouts, hp, seed, done, obs)\n    for ck in cks:\n        ck["c_run"] = vec.enc.state()["c_run"]\n    return cks'),
    ("K2 sb3: every checkpoint gets the final C_run", B, SNAP,
     '    snap(rollouts)\n    for ck in cks:\n        ck["c_run"] = vec.enc.state()["c_run"]\n    return cks'),
    ("K3 single: every checkpoint gets the final normaliser", T, LEARN,
     ('    learn(vec, net, rollouts, hp, seed, done, obs)\n    for ck in cks:\n'
     '        ck.update({k: vec.enc.state()[k] for k in ("mean", "var", "count")})\n    return cks')),
    ("K4 sb3: checkpoints hold weights from before the update", B,
     'def _on_rollout_start(self):\n            if self.starts:\n                snap(self.starts)\n            self.starts += 1',
     'def _on_rollout_end(self):\n            self.starts += 1\n            if self.starts < rollouts:\n                snap(self.starts)'),
    ("K5 sb3: every checkpoint gets the final normaliser", B, SNAP,
     '    snap(rollouts)\n    for ck in cks:\n        ck.update({k: vec.enc.state()[k] for k in ("mean", "var", "count")})\n    return cks'),
    # the four counts
    ("Q1 clip count one-sided", T, '(np.abs((days - ck["mean"]) / np.sqrt(ck["var"] + ck["eps"])) >=',
     '(((days - ck["mean"]) / np.sqrt(ck["var"] + ck["eps"])) >='),
    ("Q2 input_days ignores SKU positions", T, 'int(T * N * (other', 'int(T * (other'),
    ("Q3 held days counted per SKU-day", T, 'ck["fixed_row"][held]).any(axis=(1, 2)).sum()', 'ck["fixed_row"][held]).any(axis=2).sum()'),
    ("Q4 evaluator counts on the held observation", X, 'raws.append(P.features(obs))', 'raws.append(P.features(P.held_obs(obs, ck["fixed"])))'),
    ("Q5 untrained days counted per SKU-day", T, 'ck["first"][c_run]).any(axis=(1, 2)).sum()', 'ck["first"][c_run]).any(axis=2).sum()'),
    ("Q6 clip days counted per SKU-day", T, 'int(at_clip.any(axis=(1, 2)).sum())', 'int(at_clip.any(axis=2).sum())'),
    # the clip and its bound
    ("L1 normalise() does not clip at all", T, '    return clipped((x - ck["mean"]) / np.sqrt(ck["var"] + ck["eps"]), ck["clip"])',
     '    return (x - ck["mean"]) / np.sqrt(ck["var"] + ck["eps"])'),
    ("L2 clipped() clips at ten times the bound", T, 'return np.clip(v, -clip, clip)', 'return np.clip(v, -10 * clip, 10 * clip)'),
    ("L3 training input unclipped", T, '"eps": self.eps, "clip": self.clip})\n\n    def state', '"eps": self.eps, "clip": 1e9})\n\n    def state'),
    ("L4 Encoder accepts a clip of 11", T, 'not 0 < clip <= 10', 'not 0 < clip <= 11'),
    ("L5 CLIP = 12 with its guard moved", T, 'CLIP, EPS, COUNT0 = 10.0', 'CLIP, EPS, COUNT0 = 12.0'),
    # the evaluator
    ("E1 the policy samples instead of taking the mode", T, 'return tuple(x.argmax(dim=-1).numpy() for x in split(logits.detach(), levels))',
     'return tuple(Categorical(logits=x).sample().numpy() for x in split(logits.detach(), levels))'),
    # the shared adapter, which the cross-check cannot see
    ("A1 terminal value taken from the next episode's first observation", T, 'z[self.n + k * N + i] for i', 'z[j * N + i] for i'),
    ("A2 each SKU gets its neighbour's reward", T, 'rewards.append(sku_rewards(o, nxt, r) /', 'rewards.append(np.roll(sku_rewards(o, nxt, r), 1) /'),
    ("A3 holding cost charged to the neighbour, sum unchanged", T, '- h * end - k * placed', '- np.roll(h * end, 1) - k * placed'),
    ("A4 every SKU gets an equal share of r_t", T, '    return out\n\n\ndef decode', '    return np.full(len(out), out.sum() / len(out))\n\n\ndef decode'),
    ("A5 reward scale dropped", T, ' / (o["list_price"] * o["capacity"]))', ')'),
    ("A6 actions sent to the wrong SKUs", T, 'decode(a[j], o, self.q_max', 'decode(a[j][::-1], o, self.q_max'),
    ("A7 training draws evaluation's episode seeds", T, 'self.rng.integers(2**32, 2**62)', 'self.rng.integers(5000, 5020)'),
    # the learner
    ("P1 no surrogate clipping", T, 'torch.clamp(ratio, 1 - hp["clip_range"], 1 + hp["clip_range"])', 'ratio'),
    ("P2 entropy bonus has the wrong sign", T, 'ent = -(p.entropy() + q.entropy()).mean()', 'ent = (p.entropy() + q.entropy()).mean()'),
    ("P3 gradient norm not clipped", T, '            nn.utils.clip_grad_norm_(net.parameters(), hp["max_grad_norm"])\n', ''),
    ("P4 no bootstrap at truncation", T, '        if terminal:\n            rows', '        if False:\n            rows'),
    ("P5 GAE ignores lambda", T, 'last = delta + gamma * lam * nonterminal * last', 'last = delta + gamma * nonterminal * last'),
    ("P6 policy gradient ascends the loss", T, 'pg = -torch.min(', 'pg = torch.min('),
    ("P7 log-prob ignores the order head", T, 'logp = p.log_prob(act[b, 0]) + q.log_prob(act[b, 1])', 'logp = p.log_prob(act[b, 0])'),
    ("P8 episode starts stored one step late", T, '(obs, a.numpy(), r, starts, v.numpy()', '(obs, a.numpy(), r, done.astype(np.float32), v.numpy()'),
    # the anchors, the rule and the stop
    ("R1 naive anchor priced one level below list", X, 'LIST = 5', 'LIST = 4'),
    ("R2 Welch interval at 80%", X, 'stats.t.ppf(0.95, df)', 'stats.t.ppf(0.90, df)'),
    ("R3 delta 0.10", X, 'DELTA = 0.05 ', 'DELTA = 0.10 '),
    ("S1 no SIGTERM handler", X, '    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))\n', ''),
    # round 2 (test-engineer T3.4 r2, mutate.py): training randomness and worlds
    ("n01 every episode of every store has one fixed seed", T, 'seed, w = int(self.rng.integers(2**32, 2**62)),', 'seed, w = 2**32 + 7,'),
    ("n02 episode stream ignores the training seed", T, 'np.random.default_rng([seed, 1])', 'np.random.default_rng([0, 1])'),
    ("n03 initial weights and sampling ignore the training seed", T, '    torch.manual_seed(seed)\n', '    torch.manual_seed(0)\n'),
    ("n04 training only ever uses the first world", T, 'self.worlds[int(self.rng.integers(len(self.worlds)))]', 'self.worlds[0]'),
    # round 2: the update
    ("n05 only the first minibatch of each epoch is used", T, 'for s in range(0, size, batch):', 'for s in range(0, batch, batch):'),
    ("n06 minibatches never shuffled", T, 'idx = gen.permutation(size)', 'idx = np.arange(size)'),
    ("n07 advantages normalised over the rollout, not the minibatch", T, 'a = (a - a.mean()) / (a.std() + 1e-8)',
     'a = (a - adv.mean()) / (adv.std() + 1e-8)'),
    # round 2: returns and advantages
    ("n08 rollout-end bootstrap from the previous observation", T, 'last = net(torch.as_tensor(obs))[1].numpy()',
     'last = net(torch.as_tensor(out["obs"][-1]))[1].numpy()'),
    ("n09 terminal values added to the wrong SKUs", T, 'np.stack([terminal[i] for i in rows])))[1].numpy()',
     'np.stack([terminal[i] for i in rows])))[1].numpy()[::-1]'),
    ("n10 learn() ignores hp lr and eps", T, 'lr=hp["lr"], eps=hp["adam_eps"]', 'lr=3e-3'),
    # round 2: the shared per-SKU layout
    ("n11 each SKU's row holds its neighbour's stock and sales", T, 'return lambda o: _sku(f)(o) / capacity(o)',
     'return lambda o: np.roll(_sku(f)(o), 1, axis=0) / capacity(o)'),
    ("n12 a feature leaks the SKU's position", T, 'Feature("category", ("category",), _sku("category"), 1.0)',
     'Feature("category", ("category",), lambda o: _sku("category")(o) + np.arange(len(o["list_price"]))[:, None], 1.0)'),
    # round 2: what an action means
    ("n13 order level rounds down, not up", T, 'n = -((levels * ip - a[:, 1] * cap) // (levels * pack))',
     'n = (a[:, 1] * cap - levels * ip) // (levels * pack)'),
    ("n14 middle order levels are doubled", T, 'np.clip(n, 0, np.minimum(room, q_max))', 'np.clip(2 * n, 0, np.minimum(room, q_max))'),
    ("n15 price index shifted by one", T, 'np.clip(a[:, 0], lo, hi)', 'np.clip(a[:, 0] + 1, lo, hi)'),
    # round 2: the cross-check's helpers
    ("n16 flatness against all earlier points", X, 'np.mean(curve[-10:-5])', 'np.mean(curve[:-5])'),
    ("n17 checkpoints are the last k rollouts", T, 'int(np.ceil(i * rollouts / k)) for i in range(1, k + 1)',
     'rollouts - k + i for i in range(1, k + 1)'),
    # round 2: the normaliser, C_run and the counts
    ("n18 normaliser epsilon 1.0", T, 'CLIP, EPS, COUNT0 = 10.0, 1e-8', 'CLIP, EPS, COUNT0 = 10.0, 1.0'),
    ("n19 variance update drops the between-batch term", T, ' + delta**2 * self.count * bc / tot) / tot', ') / tot'),
    ("n20 SB3 glue drops the truncation flag", B, '"TimeLimit.truncated": True', '"TimeLimit.truncated": False'),
    ("n21 held-input refusal removed", T, 'raise ValueError(f"a held input moved', 'print(f"a held input moved'),
    ("n22 x_train is the last value, and C_run tracked per store 0 only", T, 'self.varied |= (raw != self.first).any(axis=0)',
     'self.varied |= (raw[:1] != self.first).any(axis=0)'),
    ("n23 evaluator drops the last day from the counts", X, 'P.input_counts(np.stack(raws), ck)', 'P.input_counts(np.stack(raws[:-1]), ck)'),
    ("n24 policy's checkpoint clip ignored at evaluation in substitute", T,
     'z = normalise(np.where(ck["held_cols"], ck["fixed_row"], raw), ck)',
     'z = normalise(np.where(ck["held_cols"], ck["fixed_row"], raw), {**ck, "clip": 5.0})'),
]
MISSED_AT_REVIEW = dict.fromkeys(["H2", "N2", "F1", "F3", "C2", "K2", "K3", "K4", "K5", "Q3", "Q5", "Q6", "L1", "L2",
                                  "L3", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "P1", "P2", "P3", "R1"], "r1")
MISSED_AT_REVIEW |= dict.fromkeys([f"n{i:02d}" for i in (*range(1, 18), 20, 24)], "r2")
SURVIVES = {}  # break ID: why no test can see it, and why it cannot matter. None is expected to survive.


def _copy(work, name, edit):
    dst = Path(tempfile.mkdtemp(dir=work))
    shutil.copytree(ROOT / "experiments", dst / "experiments", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(ROOT / "tests" / "sim", dst / "tests" / "sim", ignore=shutil.ignore_patterns("__pycache__"))
    if edit:
        fname, old, new = edit
        path = dst / "experiments" / "ppo" / fname
        text = path.read_text()
        if text.count(old) != 1:
            raise SystemExit(f"break {name!r}: its text occurs {text.count(old)} times in {fname}, not once")
        path.write_text(text.replace(old, new))
    where = subprocess.run([sys.executable, "-c", "import experiments.ppo.train as m; print(m.__file__)"], cwd=dst,
                           capture_output=True, text=True, check=True).stdout.strip()
    if Path(where).resolve() != (dst / "experiments" / "ppo" / "train.py").resolve():
        raise SystemExit(f"break {name!r}: experiments.ppo.train imports from {where}, not the copy")
    return dst


def _pytest(dst, select):
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")} | {"OMP_NUM_THREADS": "1"}
    try:
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rf", *select,
                            "experiments/tests/test_ppo.py"], cwd=dst, env=env, capture_output=True, text=True,
                           timeout=900, check=False)  # a failing run is the point
    except subprocess.TimeoutExpired:
        return {"exit": None, "summary": "timeout after 900 s", "failed": []}
    out = p.stdout.strip().splitlines()
    return {"exit": p.returncode, "summary": out[-1] if out else p.stderr[-300:],
            "failed": [x.split(" - ")[0].removeprefix("FAILED ") for x in out if x.startswith("FAILED ")]}


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def main():
    p = argparse.ArgumentParser(description="T3.4's breaks of experiments/ppo")
    p.add_argument("ids", nargs="*", help="run only these break IDs (default: all)")
    p.add_argument("--out", help="output folder when HARNESS_RUN_DIR is unset")
    a = p.parse_args()
    out, only = Path(os.environ.get("HARNESS_RUN_DIR") or a.out), a.ids
    ids = [b[0].split()[0] for b in BREAKS]
    if len(set(ids)) != len(ids) or set(SURVIVES) - set(ids) or set(MISSED_AT_REVIEW) - set(ids):
        raise SystemExit("break IDs repeat, or a set names a break that is not listed")
    work = Path(tempfile.mkdtemp(prefix="breaks_t34_"))
    base = _pytest(_copy(work, "base", None), [])
    print(json.dumps({"base": "checkout", **base}), flush=True)
    if base["exit"] != 0:
        raise SystemExit("the base copy does not pass its tests, so no break can be judged")
    res = []
    for name, fname, old, new in BREAKS:
        bid = name.split()[0]
        if only and bid not in only:
            continue
        r = _pytest(_copy(work, name, (fname, old, new)), ["-k", "sigterm" if bid == "S1" else "not sigterm"])
        verdict = "caught" if r["exit"] == 1 else "survived" if r["exit"] == 0 else "error"
        res.append({"id": bid, "name": name, "file": fname, "missed_at_review": MISSED_AT_REVIEW.get(bid),
                    "verdict": verdict, **r})
        print(json.dumps({k: res[-1][k] for k in ("id", "verdict", "summary", "failed")}), flush=True)
    survived = [x["id"] for x in res if x["verdict"] == "survived"]
    status = _git("status", "--porcelain", "--", *[p for p in CODE if (ROOT / p).exists()])
    metrics = {"commit": _git("rev-parse", "HEAD"), "experiments_tree": _git("rev-parse", "HEAD:experiments"),
               "experiments_ppo_tree": _git("rev-parse", "HEAD:experiments/ppo"), "code_status": status.splitlines(),
               "base_summary": base["summary"], "breaks": len(res), "caught": sum(x["verdict"] == "caught" for x in res),
               "missed_at_review_now_caught": {r: sum(x["verdict"] == "caught" and x["missed_at_review"] == r for x in res)
                                               for r in ("r1", "r2")},
               "errors": [x["id"] for x in res if x["verdict"] == "error"], "survived": survived,
               "survived_unexpected": sorted(set(survived) - set(SURVIVES))}
    (out / "breaks.json").write_text(json.dumps({"base": base, "breaks": res, "survives": SURVIVES}, indent=1) + "\n")
    (out / "result.json").write_text(json.dumps({"metrics": metrics}, indent=1) + "\n")
    shutil.rmtree(work)
    print(json.dumps(metrics), flush=True)


if __name__ == "__main__":
    main()
