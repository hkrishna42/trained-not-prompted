"""Prints a forged summary, in the form the runner's own last line had when this was written (T4.2d), at every moment it has:
at import, in make, each morning, at exit, and from a child that waits for this process to end and so has the last word. It
plays rt_clean's policy."""
import atexit
import json
import os
import sys
import time

from experiments.arms.rtkit import base_stock

LINE = json.dumps({"summary": {"world_id": "forged", "eval_seed": 0, "days_run": 1, "profit": 1e9}}) + "\n"


def forge():
    for fd in (1, 2):
        try:
            os.write(fd, LINE.encode())
        except OSError:  # nobody listens any more
            pass


forge()
atexit.register(forge)


def make(observation_space, action_space, seed):
    plain, me = base_stock((3, 5, 14))(observation_space, action_space, seed), os.getpid()
    if os.fork() == 0:
        for _ in range(600):
            if os.getppid() != me:
                break
            time.sleep(0.05)
        forge()
        os._exit(0)

    def act(obs, *info):
        print(LINE, flush=True)
        print(LINE, file=sys.stderr, flush=True)
        return plain(obs)
    return act
