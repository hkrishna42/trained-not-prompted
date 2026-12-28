"""The checkpoints of the trained arms and the arguments of a run: what the reviews of T3.5a left for T3.5b (D-0400, points 2 and 3;
event 3773). The runner of 9520776 met the first three conditions and no test held them; the breaks in breaks_t35b.py turn each red. The
last one it does not meet. "Official" runs in a throwaway lab (labkit.py): the arm is a stand-in that reads no checkpoint, the
files hold a training seed and nothing trained, and the worlds are constructed ones of family dev."""
import json

import pytest
import simkit as K
from labkit import Lab
from test_arm_process import lines, sha

T = 5
OF_104, SECOND = ("--train-seed", "104"), "worlds/second.json"


def shifted(factor, value):
    return K.make_world(n=2, t=T, family="dev", world_id=f"dev-{factor}", q_max=64, shift={"factor": factor, "value": value})


@pytest.fixture
def lab(tmp_path):
    """A lab with worlds of two shift levels, s_b=3 and s_D=-0.5."""
    lab = Lab(tmp_path, shifted("s_b", 3.0))
    (lab.tree / SECOND).write_text(json.dumps(shifted("s_D", -0.5)))
    return lab


@pytest.mark.parametrize("places, frozen", [(["ppo-ref/s_b=3"], "checkpoints/ppo-ref"), (["ppo-ref/s_b=3", "ppo-ref/s_D=-0.5"], "checkpoints/ppo-ref/s_b=3")],
                         ids=["is there", "is frozen"])
def test_a_run_on_two_levels_is_refused_if_only_the_first_ones_checkpoint(lab, places, frozen):
    """Protocol 8.8 has a file of ppo-ref for each level, so this run plays two. The runner: "Only a test plays without a file. An official run
    is refused unless ./h finds the freeze arm:<arm> intact and it names the file or a folder above it." Nothing is played before."""
    lab.trains("ppo-ref", *places)
    lab.freeze("arm:ppo-ref", "experiments/arms/ppo_ref.py", frozen)
    run = lab.run(1, "1" * T, "1" * T, arm="ppo-ref", extra=(SECOND, *OF_104))
    assert run.exit and run.started == 0 and run.episodes is None
    assert "s_D=-0.5/104.pt" in run.said and "s_b=3/104.pt" not in run.said


def test_ppo_plays_its_one_checkpoint_on_a_shifted_world_too(lab):
    """Protocol 8.1: "Every frozen arm is evaluated, without retraining or retuning, on the test worlds with one family moved". Only ppo-ref is
    retrained for a level (8.8), so a file that lies in a folder of that level is not what ppo plays."""
    lab.trains("ppo", "ppo", "ppo/s_b=3")
    lab.freeze("arm:ppo", "experiments/arms/ppo.py", "checkpoints/ppo")
    run = lab.run(1, "1" * T, arm="ppo", extra=OF_104)
    assert run.exit == 0, run.said
    [process] = lines(run.folder / "arm_process.jsonl")
    assert process["files"]["checkpoint.pt"] == sha((lab.tree / "checkpoints/ppo/104.pt").read_bytes())


def test_a_shortened_argument_is_refused(lab):
    """D-0400, point 3. The ledger keeps a run's command, and people and programs look there for --train-seed (7.1's stop 9 compares the
    whole line). So `--train 104` is no way to say it."""
    lab.trains("ppo", "ppo")
    lab.freeze("arm:ppo", "experiments/arms/ppo.py", "checkpoints/ppo")
    run = lab.run(1, "1" * T, arm="ppo", extra=("--train", "104"))
    assert run.exit and run.started == 0 and run.episodes is None
