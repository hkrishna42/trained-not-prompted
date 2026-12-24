"""What an arm may touch (env_spec 14.5): the arm view and the static check of arm code."""
import re
import unicodedata

from storegym.world import load_world

PRIVILEGED_ARMS = ("oracle", "oracle-list", "hindsight")  # 14.4: the only arms that may name `privileged`
TRAIN_FAMILIES = ("train", "small")                       # D-0134: where a view may hand out the reward
# D-0141: the simulator objects, then the routes to objects behind the view. The list changes only by
# decision, with a test.
INTERNALS = ("StoreEnv", "load_world", "unwrapped",
             "__closure__", "cell_contents", "__globals__", "__self__", "f_locals", "f_globals", "f_back",
             "_getframe", "currentframe", "get_referrers", "get_objects", "getclosurevars", "ctypes")


class ArmView:
    """reset, step and the two spaces, and no attribute that leads to the simulator (14.5). Python cannot
    make this airtight; the static check and the red team cover the rest.

    With the default train=False, step returns None in the reward's place on every day of every world.
    With train=True (set by the runner only for train-world fitting and training), it returns the
    simulator's r_t, and both reset and step refuse a world whose family is not train or small (D-0134)."""
    __slots__ = ("action_space", "observation_space", "reset", "step")

    def __init__(self, env, *, train=False):
        def guard(family):
            if train and family not in TRAIN_FAMILIES:
                raise PermissionError(f"a train view hands out the reward only on {TRAIN_FAMILIES} worlds, "
                                      f"not on a {family!r} world (env_spec 14.5, D-0134)")

        def reset(*, seed=None, options=None):
            if options and "world" in options:
                guard(load_world(options["world"]).raw["family"])  # before the simulator switches world
            else:
                guard(env.world_family)
            return env.reset(seed=seed, options=options)

        def step(action):
            guard(env.world_family)
            obs, reward, terminated, truncated, info = env.step(action)
            return obs, (reward if train else None), terminated, truncated, info

        self.reset, self.step = reset, step
        self.observation_space, self.action_space = env.observation_space, env.action_space


def check_arm_source(arm: str, source: str) -> list[str]:
    """14.5's static check (D-0141). Arm code may not name episode_record or a simulator internal, with no
    exception, and may name privileged only for oracle, oracle-list and hindsight. A name matches as a
    whole word anywhere, strings and comments included, so getattr(env, "privileged") is caught; a longer
    identifier that contains it is not. The source is NFKC-normalised first, as Python normalises
    identifiers, so a look-alike spelling of a name is the name."""
    text = unicodedata.normalize("NFKC", source)
    banned = ("episode_record", *INTERNALS, *(() if arm in PRIVILEGED_ARMS else ("privileged",)))
    return [f"{arm}: names {name!r} (env_spec 14.5)" for name in banned
            if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", text)]
