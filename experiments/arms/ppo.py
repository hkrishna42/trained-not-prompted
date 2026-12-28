"""`ppo` (T3.5c; protocol 4.3): the policy of experiments/ppo/train.py from checkpoint.pt, the one file that the runner lays into the
arm's folder (D-0342). It holds no weights of its own: without that file it does not start. The deterministic action, the hold, the
substitution, the normaliser and the action decoder are train.py's Policy, which changes nothing while it plays."""
import torch

from experiments.ppo.train import Policy


def make(observation_space, action_space, seed):
    checkpoint = torch.load("checkpoint.pt", weights_only=False)  # the runner has read these bytes with torch's restricted reader
    policy = Policy(checkpoint)

    def act(obs):
        return policy.act(obs)

    act.checkpoint = checkpoint
    return act
