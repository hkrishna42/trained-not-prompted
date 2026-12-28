"""The shift levels and their labels: protocol 8.1 and 8.2 with V15, and V2's label of a level against the train worlds.

The study's own operating file gives the ranges here, since 8.2's three tables are worked out from its values. Two readings
are marked, and test-engineer's report lists them: READING A, the words of an "inside" label; READING B, a class's own end."""
import json
import math
from fractions import Fraction

import pytest
import worldkit as K

STUDY = json.loads(K.STUDY.read_text())
NARROW = {"elasticity": {"drawn_skus": 5, "up": 1.2, "down": 0.9}, "level": {"up": 1.1, "down": 0.95}}  # adds no level
VALUE = {  # protocol 8.1's expressions, n steps up (or down, n < 0) from nominal
    "s_b": lambda n: 3 ** (n / 3), "s_D": lambda n: 2 ** (n / 3) - 1, "d_L": lambda n: n, "f_S": lambda n: 2 ** (n / 3), "s_c": lambda n: (10 / 7) ** (n / 3) - 1}
STEP = {"s_b": math.log(3) / 3, "s_D": math.log(2) / 3, "d_L": 1, "f_S": math.log(2) / 3, "s_c": math.log(10 / 7) / 3}  # in x
RANGE, STATISTICAL = "the assumed range", "the statistical calibration envelope"
KIND = {"s_b": STATISTICAL, "s_D": STATISTICAL, "d_L": RANGE, "f_S": RANGE, "s_c": RANGE}
EVERY = {"short", "medium", "non-perishable"}


def grid(up_lead=6):
    names = [f"{f}.{way}{k}" for f in VALUE if f != "d_L" for way in ("down", "up") for k in (1, 2, 3)]
    return {*names, *(f"d_L.up{k}" for k in range(1, up_lead + 1))}


def levels(envelope=NARROW, operating=STUDY):
    got, _ = K.gen().levels(envelope, operating)
    assert len({x["name"] for x in got}) == len(got)
    return {x["name"]: x for x in got}


def classes(beyond) -> set[str]:
    """The classes named, however "non-perishable" is spelt, and with "perishable" for short and medium."""
    return {c for b in beyond or [] for c in (("short", "medium") if b == "perishable" else (b.replace("_", "-"),))}


def ranged(**rows):
    """The study's operating file with other ranges: P38={"short": [1, 3], ...}."""
    operating = json.loads(json.dumps(STUDY))
    for p, new in rows.items():
        K.row_of(operating, p)["range"] = {**K.row_of(operating, p)["range"], **new}
    return operating


# ---------------------------------------------------------------- 8.1
def test_the_grid_is_protocol_8_1s_and_reaches_lead_time_plus_six():
    got = levels()
    assert set(got) == grid()
    for name, x in got.items():
        factor, _, place = name.partition(".")
        way, k = place[:-1], int(place[-1])
        assert (x["factor"], x["direction"], x["level"]) == (factor, way, k)
        assert x["value"] == pytest.approx(VALUE[factor](k if way == "up" else -k), rel=1e-12) and x["x"] == pytest.approx(k * STEP[factor], rel=1e-12)
        assert x["added"] is (name in ("d_L.up5", "d_L.up6")) and x["grid_label"] is None
        assert set(x) == {"name", "factor", "direction", "level", "value", "x", "added", "label", "beyond", "grid_label"}


def test_the_values_are_those_that_protocol_8_1_prints():
    printed = {"s_b": [0.333, 0.481, 0.693, 1.442, 2.080, 3], "s_D": [-0.5, -0.370, -0.206, 0.260, 0.587, 1], "s_c": [-0.3, -0.212, -0.112, 0.126, 0.268, 0.429]}
    got = levels()
    assert {f: sorted(round(x["value"], 3) for x in got.values() if x["factor"] == f) for f in printed} == printed


# ---------------------------------------------------------------- 8.2, the labels
def test_every_label_of_8_2s_three_tables():
    got = levels()
    short, both = f"beyond {RANGE} for short SKUs", f"beyond {RANGE} for short and medium SKUs"
    assert [got[f"d_L.up{k}"]["label"] for k in range(1, 7)] == [f"inside {RANGE}", short, short, both, both, both]  # READING A
    assert [classes(got[f"d_L.up{k}"]["beyond"]) for k in range(1, 7)] == [set(), {"short"}, {"short"}, *[{"short", "medium"}] * 3]
    for way in ("down", "up"):
        assert [got[f"f_S.{way}{k}"]["label"] for k in (1, 2, 3)] == [f"inside {RANGE}", *[f"beyond {RANGE}"] * 2]  # beyond both perishable classes, so none is named
        assert [classes(got[f"f_S.{way}{k}"]["beyond"]) for k in (1, 2, 3)] == [set(), {"short", "medium"}, {"short", "medium"}]
        assert [got[f"s_c.{way}{k}"]["label"] for k in (1, 2, 3)] == [f"beyond {RANGE}"] * 3
        assert all(classes(got[f"s_c.{way}{k}"]["beyond"]) == EVERY for k in (1, 2, 3))


def test_elasticity_and_demand_level_are_labelled_by_the_statistical_envelope():
    got = levels({"elasticity": {"drawn_skus": 5, "up": 2.5, "down": 0.6}, "level": {"up": 1.3, "down": 0.55}})
    inside, beyond = f"inside {STATISTICAL}", f"beyond {STATISTICAL}"  # READING A
    assert {n: x["label"] for n, x in got.items() if x["factor"] in ("s_b", "s_D")} == {
        "s_b.up1": inside, "s_b.up2": inside, "s_b.up3": beyond, "s_b.down1": inside, "s_b.down2": beyond, "s_b.down3": beyond,
        "s_D.up1": inside, "s_D.up2": beyond, "s_D.up3": beyond, "s_D.down1": inside, "s_D.down2": inside, "s_D.down3": beyond}
    assert not any(x["beyond"] for x in got.values() if x["factor"] in ("s_b", "s_D"))  # they have no classes


def test_a_family_without_a_drawn_sku_has_its_own_label_and_gets_no_level():
    got = levels({"elasticity": {"drawn_skus": 0, "up": None, "down": None}, "level": {"up": 1.1, "down": 0.9}})
    assert set(got) == grid()
    assert {x["label"] for x in got.values() if x["factor"] == "s_b"} == {"no statistical calibration envelope: no SKU's elasticity is drawn"}


@pytest.mark.parametrize("factor, end, value", [("s_b", {"up": 1.25}, 1.25), ("s_b", {"down": 0.75}, 0.75), ("s_D", {"up": 1.25}, 0.25), ("s_D", {"down": 0.75}, -0.25)])
def test_the_statistical_ranges_are_closed(factor, end, value):
    """D-0129. The values are exact in binary, so nothing here hangs on rounding."""
    envelope = json.loads(json.dumps(NARROW))
    envelope["elasticity" if factor == "s_b" else "level"].update(end)
    outwards = value * (1 + 1e-9)
    label = K.gen().label
    if factor == "s_b" and value < 1:
        outwards = value * (1 - 1e-9)
    assert [label(factor, v, envelope, STUDY)[0] for v in (value, outwards)] == [f"inside {STATISTICAL}", f"beyond {STATISTICAL}"]


@pytest.mark.parametrize("factor, value, beyond, label", [
    ("f_S", 1.2, set(), "inside"), ("f_S", 1.45, set(), "inside"), ("f_S", 0.8, set(), "inside"),
    ("f_S", 1.5, {"medium"}, "for medium SKUs"),      # 8 / 1.5 rounds to 5, below P36's 6
    ("f_S", 0.75, {"medium"}, "for medium SKUs"),     # 8 / 0.75 rounds to 11, above P36's 10
    ("f_S", 0.6, {"short", "medium"}, "beyond"),      # 3 / 0.6 is 5, above P35's 4 too. Both classes that this family moves, so none is named
    ("d_L", 1, set(), "inside"), ("d_L", 4, {"short", "medium"}, "for short and medium SKUs"),
    ("s_c", 0.05, set(), "inside"), ("s_c", 0.06, {"non-perishable"}, "for non-perishable SKUs")])
def test_a_location_between_two_levels_is_labelled_at_itself(factor, value, beyond, label):
    """8.2: "A location s between two levels" is labelled at s. Each endpoint is moved as env_spec 12 moves it."""
    text, named = K.gen().label(factor, value, NARROW, STUDY)
    assert classes(named) == beyond
    assert text == {"inside": f"inside {RANGE}", "beyond": f"beyond {RANGE}"}.get(label, f"beyond {RANGE} {label}")  # READING A


@pytest.mark.parametrize("scale, beyond", [(Fraction(16, 17), set()), (Fraction(18, 17), set()), (Fraction(14, 15), {"non-perishable"}), (Fraction(12, 11), {"non-perishable"})], ids=str)
def test_a_unit_cost_shift_onto_a_class_s_own_end_is_inside(scale, beyond):
    """D-0129: "A value moved exactly onto a range end is inside." These are 8.2's class ends in 1 + s_c, where one band edge
    meets the end of its range exactly. In floating point it can land a hair beyond, and that is no shift beyond the range.
    A shift that is truly beyond, by a millionth, is labelled so."""
    label, outwards = K.gen().label, Fraction(1_000_001, 1_000_000) if scale > 1 else Fraction(999_999, 1_000_000)
    assert classes(label("s_c", float(scale - 1), NARROW, STUDY)[1]) == beyond
    assert classes(label("s_c", float(scale * outwards - 1), NARROW, STUDY)[1]) == (EVERY if beyond else {"non-perishable"})


# ---------------------------------------------------------------- 8.2, other ranges than the study's
def test_the_labels_and_levels_follow_p38():
    """Short 1 to 3, medium 1 to 2, non-perishable 1 to 5: the own ends are +2, +1 and +4, and the grid's +4 is enough."""
    got = levels(operating=ranged(P38={"short": [1, 3], "medium": [1, 2], "non_perishable": [1, 5]}))
    assert set(got) == grid(up_lead=4)
    assert [classes(got[f"d_L.up{k}"]["beyond"]) for k in (1, 2, 3, 4)] == [set(), {"medium"}, {"short", "medium"}, {"short", "medium"}]
    assert got["d_L.up2"]["label"] == f"beyond {RANGE} for medium SKUs"


def test_the_labels_follow_p35_and_p36():
    """With medium's lower day allowed 4 to 16 and its upper 10 to 42, every level of f_S is inside for medium SKUs."""
    got = levels(operating=ranged(P36={"lower_end": [4, 16], "upper_end": [10, 42]}))
    for way in ("down", "up"):
        assert [classes(got[f"f_S.{way}{k}"]["beyond"]) for k in (1, 2, 3)] == [set(), {"short"}, {"short"}]
        assert got[f"f_S.{way}2"]["label"] == f"beyond {RANGE} for short SKUs"


def test_the_labels_follow_p30():
    """The innermost levels move perishables' margins from 0.25 and 0.45 to 0.155 and 0.381, and to 0.334 and 0.512."""
    got = levels(operating=ranged(P30={"perishable": {"g_lo": [0.15, 0.35], "g_hi": [0.38, 0.55]}}))
    for name in ("s_c.down1", "s_c.up1"):
        assert classes(got[name]["beyond"]) == {"non-perishable"} and got[name]["label"] == f"beyond {RANGE} for non-perishable SKUs"
    assert classes(got["s_c.up2"]["beyond"]) == classes(got["s_c.down2"]["beyond"]) == EVERY


# ---------------------------------------------------------------- 8.2, the extension rule (E4)
@pytest.mark.parametrize("factor, way, end, added, beyond_the_grid", [
    ("s_b", "up", 2.9999, 0, False), ("s_b", "up", 3.0001, 1, False), ("s_b", "up", 3 ** (4 / 3) * (1 + 1e-6), 2, False), ("s_b", "up", 8.0, 3, False),
    ("s_b", "up", 13.0, 3, True), ("s_b", "down", 0.3333, 1, False), ("s_b", "down", 0.0, 3, True),
    ("s_D", "up", 1.9999, 0, False), ("s_D", "up", 2.0001, 1, False), ("s_D", "up", 4.1, 3, True), ("s_D", "down", 0.4999, 1, False), ("s_D", "down", 0.0, 3, True)])
def test_levels_are_added_until_one_reaches_the_end_and_three_at_most(factor, way, end, added, beyond_the_grid):
    """At the same spacing, numbered outwards, so that no other level is renamed (V15). Only the outermost level says that
    the envelope reaches further than the grid."""
    envelope = json.loads(json.dumps(NARROW))
    envelope["elasticity" if factor == "s_b" else "level"][way] = end
    got, plain = levels(envelope), levels()
    new = [f"{factor}.{way}{3 + k}" for k in range(1, added + 1)]
    assert set(got) == set(plain) | set(new)
    sign = 1 if way == "up" else -1
    for k, name in enumerate(new, 4):
        assert got[name]["value"] == pytest.approx(VALUE[factor](sign * k), rel=1e-12) and got[name]["x"] == pytest.approx(k * STEP[factor], rel=1e-12)
        assert got[name]["added"] is True and got[name]["level"] == k
    assert {n for n, x in got.items() if x["grid_label"]} == ({new[-1]} if beyond_the_grid else set())
    assert all(x["grid_label"] in (None, "the envelope extends beyond the grid") for x in got.values())
    for name, x in plain.items():
        assert {k: got[name][k] for k in ("value", "x", "added")} == {k: x[k] for k in ("value", "x", "added")}


@pytest.mark.parametrize("factor", ["s_b", "s_D"])
@pytest.mark.parametrize("way", ["up", "down"])
def test_an_end_exactly_on_a_level_needs_no_level_beyond_it(factor, way):
    """8.2: levels are added "if the envelope's end lies beyond the grid's outermost level", and "until the first added level
    is at or beyond the envelope's end". Levels 3 to 6 are the roots' powers of 1, 4/3, 5/3 and 2, up or down. Their
    logarithms can differ from the envelope's in the last bit, and the count may not."""
    root, sign = {"s_b": 3, "s_D": 2}[factor], 1 if way == "up" else -1
    for n in (3, 4, 5, 6):
        envelope = json.loads(json.dumps(NARROW))
        envelope["elasticity" if factor == "s_b" else "level"][way] = root ** (sign * n / 3)
        got = levels(envelope)
        assert max(x["level"] for x in got.values() if (x["factor"], x["direction"]) == (factor, way)) == n
        assert got[f"{factor}.{way}{n}"]["label"] == f"inside {STATISTICAL}" and not any(x["grid_label"] for x in got.values())


def test_whole_days_are_added_to_the_lead_time():
    got = levels(operating=ranged(P38={"short": [1, 2], "medium": [1, 4], "non_perishable": [1, 9]}))  # an end of +8
    assert set(got) == grid(up_lead=7) and got["d_L.up7"]["value"] == 7 and got["d_L.up7"]["added"] is True
    assert {n for n, x in got.items() if x["grid_label"]} == {"d_L.up7"}


def test_a_wider_assumed_range_adds_levels_too():
    """P35's upper day up to 15 is 15/7 of the default, further than twice as long; f_S = 2^(-4/3) reaches it."""
    got = levels(operating=ranged(P35={"upper_end": [5, 15]}))
    assert set(got) == grid() | {"f_S.down4"} and got["f_S.down4"]["value"] == pytest.approx(2 ** (-4 / 3), rel=1e-12)
    assert not any(x["grid_label"] for x in got.values())


# ---------------------------------------------------------------- the open record's envelope (2.5)
def test_the_record_gives_each_envelopes_kind_and_ends():
    """In x. At the G1 values the widest ends are D-0125's: 9/11 and 17/15 for the cost, 10/7 and 2/3 for the shelf life."""
    _, record = K.gen().levels({"elasticity": {"drawn_skus": 5, "up": 2.5, "down": 0.0}, "level": {"up": 1.3, "down": 0.55}}, STUDY)
    assert {f: record[f]["kind"] for f in record} == KIND
    ends = {f: {way: record[f][way]["end"] for way in ("down", "up")} for f in record}
    assert ends["s_b"] == {"down": "infinite", "up": pytest.approx(math.log(2.5), rel=1e-12)}
    assert ends["s_D"] == {"down": pytest.approx(-math.log(0.55), rel=1e-12), "up": pytest.approx(math.log(1.3), rel=1e-12)}
    assert ends["d_L"] == {"down": None, "up": 6}
    assert ends["f_S"] == {"down": pytest.approx(math.log(10 / 7), rel=1e-12), "up": pytest.approx(math.log(3 / 2), rel=1e-12)}
    assert ends["s_c"] == {"down": pytest.approx(math.log(11 / 9), rel=1e-12), "up": pytest.approx(math.log(17 / 15), rel=1e-12)}


def test_the_record_gives_each_class_its_own_end():
    """READING B: a class's own end is the nearest of its endpoints' ends, the one its label goes by (8.2, D-0125)."""
    _, record = K.gen().levels(NARROW, STUDY)
    spelt = lambda ends: {k.replace("_", "-"): v for k, v in ends.items()}
    assert spelt(record["d_L"]["up"]["by_class"]) == {"short": 1, "medium": 3, "non-perishable": 6}
    for way, perishable, other in (("up", 12 / 11, 18 / 17), ("down", 15 / 14, 17 / 16)):
        got = spelt(record["s_c"][way]["by_class"])
        assert {c for k in got for c in classes([k])} == EVERY
        for name, end in got.items():
            assert end == pytest.approx(math.log(other if name == "non-perishable" else perishable), rel=1e-9)
        assert set(spelt(record["f_S"][way]["by_class"])) == {"short", "medium"}


def test_without_a_drawn_sku_the_record_has_no_end():
    _, record = K.gen().levels({"elasticity": {"drawn_skus": 0, "up": None, "down": None}, "level": {"up": 1.1, "down": 0.9}}, STUDY)
    assert record["s_b"]["down"]["end"] is None and record["s_b"]["up"]["end"] is None


# ---------------------------------------------------------------- V2, the label against the train worlds
TRAIN = [0.5, -1.0, 0.25, 2.0]


@pytest.mark.parametrize("test, count, label", [
    ([0.0] * 12, 12, "inside"), ([2.5] * 6 + [-1.5] * 6, 0, "outside"), ([0.0] * 5 + [3.0] * 7, 5, "inside for 5 of 12 test worlds"),
    ([0.0] * 11 + [-1.001], 11, "inside for 11 of 12 test worlds"), ([-1.0] * 6 + [2.0] * 6, 12, "inside")],  # the last lie on the two ends
    ids=["all", "none", "five", "eleven", "on the ends"])
def test_a_level_is_labelled_by_how_many_of_its_test_worlds_lie_in_the_closed_range(test, count, label):
    assert tuple(K.gen().spread(TRAIN, test)) == (count, label)


def test_a_shift_moves_the_test_worlds_and_not_the_range():
    spread, test = K.gen().spread, [-1.0, 0.0, 0.5, 1.75] * 3
    assert tuple(spread(TRAIN, test, 0.25)) == (12, "inside")  # 1.75 moves onto the upper end, exactly in binary
    assert tuple(spread(TRAIN, test, 0.5)) == (9, "inside for 9 of 12 test worlds")
    assert tuple(spread(TRAIN, test, log_shift=-0.25)) == (9, "inside for 9 of 12 test worlds")
    assert tuple(spread(TRAIN, test, -4.0)) == (0, "outside")
