"""One episode with the arm beside the simulator in one process, as the runner played every episode before T4.2d. test_arm_process.py
compares the runner's episodes with it. It is started in a tree of the runner's files, with that tree on PYTHONPATH and the
run's HARNESS_RUN_KIND and HARNESS_WORLDS set, reads its job as JSON from standard input and writes to the file the job names:

  job     arm, world, world_sha256 (of the file the run reads), seed (the evaluation seed), arm_seed, run_id, out; for a trained
          arm also train_seed, which the runner no longer takes from the arm (env_spec 14.5); for a language-model arm also
          config, and calls: the run's call log, from which each of the arm's calls gets the answer it got in the run
  writes  summary (protocol 5.1's object), by_sku (its line in by_sku.jsonl, null for an arm that writes none), trajectory (what
          an official run keeps) and reward, day by day"""
import importlib
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

import storegym
from experiments import evaluate


def answers(calls):
    """call(messages, read) for a language-model arm: the run's own events and replies, one a day."""
    from experiments.llm_client import prompt_sha256
    final = map(json.loads, Path(calls).read_text().splitlines())

    def call(messages, read):
        for c in final:
            assert prompt_sha256(messages) == c["prompt_sha256"], f"the run sent another message on day {c['context']['day']}"
            if c["counted_as"]:  # the last attempt of its day
                if c["counted_as"] == "ok":
                    read(c["reply"])
                return c["counted_as"]
        raise AssertionError("the run made fewer calls")
    return call


def play(job):
    arm, world, extra = job["arm"], job["world"], {}
    trained, model = arm in evaluate.TRAINED, arm in evaluate.MODEL_ARMS
    make = importlib.import_module("experiments.arms." + ("llm" if model else arm.replace("-", "_"))).make
    env = storegym.StoreEnv(world=world)
    view = storegym.ArmView(env)
    given = {}
    if arm in evaluate.PRIVILEGED:
        given = {"privileged": lambda: env.privileged(evaluate.PRIVILEGED[arm])}
    if model:
        given = {"config": job["config"], "call": answers(job["calls"])}
    act = make(view.observation_space, view.action_space, job["arm_seed"], **given)
    train = importlib.import_module("experiments.ppo.train") if trained else None
    obs, _ = view.reset(seed=job["seed"])
    actions, inputs, done = [], [], False
    while not done:
        if trained:
            inputs.append(np.asarray(train.features(obs)))
        action = act(obs)
        actions.append(action)
        obs, _, _, done, _ = view.step(action)
    rec = env.episode_record()
    if arm in evaluate.PRIVILEGED:
        extra = {"report": act.report()}
    if trained:
        extra = {"counts": train.input_counts(np.stack(inputs), act.checkpoint), "train_seed": job["train_seed"]}
    if model:
        extra = {"model": act.counts | evaluate.model_fields(SimpleNamespace(log=job["calls"], served=job["config"]["served"]), 0)}
    kind = os.environ["HARNESS_RUN_KIND"]
    summary = evaluate.summarize(rec, world, arm=arm, kind=kind, run_id=job["run_id"], campaign=None, world_sha256=job["world_sha256"], **extra)
    line = evaluate.by_sku(rec, summary, kind=kind, report=extra.get("report")) if arm in evaluate.BY_SKU else None
    return {"summary": summary, "by_sku": line, "reward": rec["reward"].tolist(),
            "trajectory": {"action_price": [np.asarray(a["price"]).tolist() for a in actions],
                           "action_order": [np.asarray(a["order"]).tolist() for a in actions],
                           **{k: rec[k].tolist() for k in evaluate.TRAJECTORY}}}


if __name__ == "__main__":
    job = json.load(sys.stdin)
    with open(job["out"], "w") as f:
        json.dump(play(job), f)
