"""The library PPO of T3.4's cross-check (protocol 4.3): Stable-Baselines3 2.9.2's PPO with its stock
MlpPolicy, on train.py's shared adapter (SkuVec), with attempt 0's hyperparameters.

Only the learner differs between the two implementations: rollout collection, GAE, the update, the
minibatches and the optimiser are SB3's here and train.py's there. The feature map, the hold, the
normaliser and C_run, the per-SKU rewards and the action decoder are one shared code path, so the
check compares learners and not inputs. SB3's VecNormalize is not used: its statistics are per element of
whatever vector it sees, while 4.3's normaliser and C_run are pooled over SKU positions and need the hold
before them. The shared normaliser updates only in training and never at evaluation, for both.

The trained weights are exported into train.ActorCritic, the same architecture, and evaluated by the one
checkpoint evaluator (crosscheck.evaluate), as D-0170 asks. Checkpoints stay in memory (D-0205).
"""
import numpy as np
import torch
from gymnasium import spaces
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.vec_env import VecEnv

from experiments.ppo import train as P

RENAME = {"mlp_extractor.policy_net.": "pi.", "mlp_extractor.value_net.": "vf.", "action_net.": "pi_out.",
          "value_net.": "vf_out."}


class SB3Vec(VecEnv):
    """SkuVec as an SB3 VecEnv: every SKU of every store is one sub-environment. All are truncated together
    at the episode's end, with the terminal observation SB3 bootstraps from."""

    def __init__(self, vec, z0, levels):
        self.vec, self.z0 = vec, z0
        super().__init__(vec.n, spaces.Box(-np.inf, np.inf, (z0.shape[1],), np.float32),
                         spaces.MultiDiscrete([P.PRICES, levels + 1]))

    def reset(self):
        z, self.z0 = (self.z0, None) if self.z0 is not None else (self.vec.reset(), None)
        return z  # the adapter was reset once to size the network; the first reset hands that over

    def step_async(self, actions):
        self.actions = actions

    def step_wait(self):
        z, r, done, terminal = self.vec.step(np.asarray(self.actions))
        infos = [{} for _ in range(self.num_envs)]
        for i, t in terminal.items():
            infos[i] = {"terminal_observation": t, "TimeLimit.truncated": True}
        return z, r, done, infos

    def close(self):
        pass

    def get_attr(self, attr_name, indices=None):
        return [None] * self.num_envs

    def set_attr(self, attr_name, value, indices=None):
        raise NotImplementedError

    def env_method(self, method_name, *args, indices=None, **kwargs):
        raise NotImplementedError

    def env_is_wrapped(self, wrapper_class, indices=None):
        return [False] * self.num_envs


def model_for(views, worlds, fixed, seed, hp=P.HP, specs=P.FEATURES, log_rows=None):
    """An untrained SB3 PPO on the shared adapter, with attempt 0's settings in per-SKU samples."""
    vec = P.SkuVec(views, worlds, fixed, seed, hp, specs, log_rows)
    env = SB3Vec(vec, vec.reset(), hp["levels"])
    return PPO("MlpPolicy", env, learning_rate=hp["lr"], n_steps=hp["n_steps"],
               batch_size=hp["n_steps"] * env.num_envs // hp["n_minibatches"], n_epochs=hp["n_epochs"],
               gamma=hp["gamma"], gae_lambda=hp["gae_lambda"], clip_range=hp["clip_range"], ent_coef=hp["ent_coef"],
               vf_coef=hp["vf_coef"], max_grad_norm=hp["max_grad_norm"], seed=seed, device="cpu", verbose=0,
               policy_kwargs={"net_arch": {"pi": list(hp["hidden"]), "vf": list(hp["hidden"])},
                              "activation_fn": torch.nn.Tanh, "ortho_init": True,
                              "optimizer_kwargs": {"eps": hp["adam_eps"]}})


def export(policy):
    """The MlpPolicy's weights under train.ActorCritic's names."""
    out = {}
    for k, v in policy.state_dict().items():
        new = [b + k[len(a):] for a, b in RENAME.items() if k.startswith(a)]
        if len(new) != 1:
            raise KeyError(f"SB3 parameter {k!r} has no place in train.ActorCritic")
        out[new[0]] = v.detach().clone()
    return out


def train_sb3(views, worlds, fixed, seed, rollouts, hp=P.HP, checkpoints=20, specs=P.FEATURES, log_rows=None,
              on_update=None):
    """train.train's contract with SB3 as the learner: the same checkpoints, taken after the same updates."""
    if len(views) != hp["n_stores"]:
        raise ValueError(f"hp['n_stores'] is {hp['n_stores']} but {len(views)} views were given")
    model = model_for(views, worlds, fixed, seed, hp, specs, log_rows)
    vec, want, cks = model.env.vec, set(P.marks(rollouts, checkpoints)), []

    def snap(k):
        if on_update:   # SB3's logger still holds update k's values here: it dumps them after the next rollout
            on_update(k, {n.split("/", 1)[1]: float(v) for n, v in model.logger.name_to_value.items()
                          if n.startswith("train/")})
        if k in want:
            cks.append(P.checkpoint(export(model.policy), vec, k, hp, seed))

    class Snap(BaseCallback):
        """A rollout starts right after the previous update, so the k-th start follows update k - 1."""

        def __init__(self):
            super().__init__()
            self.starts = 0

        def _on_rollout_start(self):
            if self.starts:
                snap(self.starts)
            self.starts += 1

        def _on_step(self):
            return True

    model.learn(total_timesteps=rollouts * hp["n_steps"] * model.env.num_envs, callback=Snap())
    snap(rollouts)
    return cks
