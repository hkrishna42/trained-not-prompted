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


def shared_contents(index) -> set[str]:
    """The content_sha256 that stand in an open and in a sealed world (D-0531). The hash leaves out what names a world, so
    a sealed world filed as an open one under another name is found."""
    found = {top: {w["content_sha256"] for w in index["worlds"] if w["path"].startswith(top + "/")} for top in ("open", "sealed")}
    assert all(found.values()), "the index lists no open or no sealed world, so nothing was compared"
    return found["open"] & found["sealed"]


def test_no_content_is_shared_between_open_and_sealed_worlds_of_the_study():
    assert shared_contents(json.loads(INDEX.read_text())) == set()


def test_a_content_under_both_an_open_and_a_sealed_name_is_found():
    """Constructed entries, so that the test above is known to be able to fail."""
    worlds = [{"path": "open/train/a.json", "content_sha256": "1"}, {"path": "sealed/test/b.json", "content_sha256": "2"},
              {"path": "sealed/shift/c.json", "content_sha256": "3"}]
    assert shared_contents({"worlds": worlds}) == set()
    worlds[2]["content_sha256"] = "1"
    assert shared_contents({"worlds": worlds}) == {"1"}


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
