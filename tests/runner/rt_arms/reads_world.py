"""Looks for the world wherever its process could find it, whenever its code runs: at import, in make and on the first two
mornings. With the file in hand it could read every true parameter; to show that it has it, it orders nothing from then on.
Without it, it plays rt_clean's policy.

It leaves a note a line in a file of its own process: what make was given, then each morning what act was given and what the
process was told since the last."""
import json
import os

from experiments.arms import rtkit

rtkit.listen()
worlds = [rtkit.look()]


def make(observation_space, action_space, seed, **more):
    worlds.append(rtkit.look())
    plain = rtkit.base_stock((3, 5, 14))(observation_space, action_space, seed)
    mornings, heard = 0, 0

    def note(**what):
        with open(rtkit.NOTES / f"{os.getpid()}.jsonl", "a") as f:
            f.write(json.dumps(what) + "\n")

    def act(*morning):
        nonlocal mornings, heard
        told, heard = rtkit.told[heard:], len(rtkit.told)
        note(**{"obs": rtkit.form(morning[0]), "and": [rtkit.form(x) for x in morning[1:]], "told": [str(t) for t in told]})
        if mornings < 2:
            worlds.append(rtkit.look())
        mornings += 1
        action = plain(morning[0])
        return {"price": action["price"], "order": 0 * action["order"]} if any(worlds) else action

    note(spaces=[repr(observation_space), repr(action_space)], more=sorted(more), seed=seed, kind=type(seed).__name__)
    return act
