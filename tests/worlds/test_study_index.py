"""T2.6: the split test of protocol 3.5 over the study's own committed worlds/index.json. Red until the lead has
committed that file, on purpose: it never skips.

An index holds no key and no parameter draw, so it cannot show that the keys of the base worlds differ (env_spec 13) or
that no test or shift world shares a parameter draw with a train or dev world (3.5, point 1), and it shows no draw
against the spread rule's limits (point 6). The generator checks these itself, and the record of the run that wrote
the worlds shows that they held."""
import json
from collections import Counter
from pathlib import Path

from test_gen_records import failed_points

INDEX = Path(__file__).resolve().parents[2] / "worlds" / "index.json"


def test_the_studys_index_passes_the_split_test_and_has_the_studys_worlds():
    assert INDEX.is_file(), f"The study's index of worlds, {INDEX}, is missing: T2.6's worlds are not written, or their index is not committed."
    index = json.loads(INDEX.read_text())
    assert failed_points(index) == set()
    assert index["data_origin"] == "fitted-M5"  # env_spec 14.7: fitted on M5, not simulated inputs

    # 8.1: three levels down and three up in each family; lead time has none down and four up. 8.2: at the G1 values
    # lead time gains +5 and +6, and elasticity and demand level may gain up to three levels in each direction.
    levels = Counter((x["factor"], x["direction"]) for x in index["levels"])
    for factor in ("s_b", "s_D"):
        for direction in ("down", "up"):
            assert 3 <= levels.pop((factor, direction), 0) <= 6, (factor, direction)
    assert levels == {("d_L", "up"): 6, ("f_S", "down"): 3, ("f_S", "up"): 3, ("s_c", "down"): 3, ("s_c", "up"): 3}

    shift = [w for w in index["worlds"] if w["family"] == "shift"]
    assert Counter(w["level"] for w in shift) == {x["name"]: 12 for x in index["levels"]}  # 3.5: 12 per level
    # (folder, family): 3.5's table for train, dev, test and shift; 3.5 and 7.5 (S8) for the twelve constrained-regime
    # worlds, whose family is test; 7.5 (S9) for the 12 test worlds with each of four costs moved.
    assert Counter((w["path"].split("/")[1], w["family"]) for w in index["worlds"]) == {
        ("train", "train"): 36, ("dev", "dev"): 6, ("test", "test"): 12, ("constrained", "test"): 12,
        ("shift", "shift"): 12 * len(index["levels"]), ("variant", "variant"): 4 * 12}
