"""What a yes needs where an episode was lost: 7.1's conditions for an arm's own errors and for a removed file, and 10.4's for a result that is still on file.
The answers are in sections 4 to 7 of docs/review_responses/T3.7f-expected.md, counted by hand before this file and before the code."""
from dataclasses import replace

import numpy as np
import pytest
from arms import cents, data

from analysis import confirm as A

LOW, HIGH = "lowest", "highest"
N11, N12 = 2**11, 2**12
ALL = slice(None)
NAMES = {"llm-A": "the model"}


def two(at_11=(0.60, 0.50), at_12=(0.60, 0.50), n=12, **lost):
    """Section 4's arms: ten pairs at +0.10, and pairs 11 and 12 as given, (ppo, the model). ppo's lowest NS is 0.35 and its highest 0.95, the model's 0.30
    and 0.65, each on a pair whose difference stays 0.10."""
    ppo = np.full((12, 10), 0.60)
    ppo[0] = [0.35, *[(6.0 - 0.35) / 9] * 9]
    ppo[3] = [0.95, *[(6.0 - 0.95) / 9] * 9]
    model = np.full(12, 0.50)
    (ppo[1], model[1]), (ppo[2], model[2]) = (0.75, 0.65), (0.40, 0.30)
    ppo[10], model[10] = at_11
    ppo[11], model[11] = at_12
    lost = {k: [x for x in v if x[1][0] < n] for k, v in lost.items()}
    return data(ppo[:n], model[:n], b="llm-A", names=NAMES, **lost)


PPO = {11: ("ppo", (10, 0, ALL)), 12: ("ppo", (11, 0, ALL))}
MODEL = {11: ("llm-A", (10, 0, 0)), 12: ("llm-A", (11, 0, 0))}


def known(at, ns, arm="ppo"):
    """The result of each training seed on a pair, still on file."""
    return [(arm, (at - 1, 0, k), x) for k, x in enumerate(np.broadcast_to(ns, 10 if arm == "ppo" else 1))]


def further(test):
    """{what goes back in: the p-value} of every further test, in the page's words."""
    out = {f"own {arm}": p for arm, p in test.own.items()}
    for way, p in test.more.items():
        words = [f"own {arm}" for arm in way.own] + [f"file {arm} {which}" for arm, _, which in way.files] + (["known"] if way.known else [])
        out[" + ".join(words)] = p
    return out


# ------------------------------------------------------------------------------------------------- the case table, table 2, first column
ROWS = {
    "1": ({"n": 11, "crashed": [PPO[11]]}, {"own ppo": 12 / N11}, True),
    "2": ({"n": 11, "removed": [PPO[11]]}, {"file ppo lowest": 12 / N11}, True),
    "3": ({"n": 11, "crashed": [MODEL[11]]}, {}, True),
    "4": ({"n": 11, "removed": [MODEL[11]]}, {"file llm-A highest": 2 / N11}, True),
    "5": ({"n": 11, "crashed": [PPO[11], MODEL[11]]}, {}, True),
    "6": ({"n": 11, "removed": [PPO[11], MODEL[11]]}, {"file ppo lowest + file llm-A highest": 177 / N11}, False),
    "7": ({"n": 11, "crashed": [PPO[11]], "removed": [MODEL[11]]}, {"own ppo + file llm-A highest": 177 / N11}, False),
    "8": ({"n": 11, "crashed": [MODEL[11]], "removed": [PPO[11]]}, {}, True),
    "9": ({"crashed": [PPO[11]], "removed": [PPO[12]]}, {"own ppo": 12 / N11, "file ppo lowest": 12 / N11, "own ppo + file ppo lowest": 199 / N12}, False),
    "10": ({"n": 11, "lost": [PPO[11]], "known": known(11, 0.40)}, {"known": 12 / N11}, True),
    "10 with 1": ({"lost": [PPO[11]], "known": known(11, 0.40), "crashed": [PPO[12]]}, {"own ppo": 12 / N11, "known": 12 / N11, "own ppo + known": 79 / N12}, True),
}


@pytest.mark.parametrize("row", ROWS)
def test_the_case_table(row):
    lost, expected, yes = ROWS[row]
    m = A.compare(two(**lost), 0.025).main
    assert (m.n, m.up.p) == (10, 1 / 1024)
    assert further(m.up) == expected and (m.lead == "ahead") == yes
    assert m.up.first and m.up.withdrawn == (not yes)


def test_the_case_table_for_the_model():
    """Row 4 with the arms exchanged: the test that the model is ahead takes the policies' removed file at its highest NS, and the model's own at the lowest."""
    ppo, model = np.full((11, 10), 0.40), np.full(11, 0.50)
    ppo[0], model[1], ppo[1] = [0.70, *[(4.0 - 0.70) / 9] * 9], 0.40, 0.30
    m = A.compare(data(ppo, model, b="llm-A", removed=[PPO[11]]), 0.025).main
    assert further(m.down) == {"file ppo highest": 57 / N11} and m.lead == "neither"  # 0.70 - 0.50 = +0.20, so c = 2
    m = A.compare(data(ppo, model, b="llm-A", removed=[MODEL[11]]), 0.025).main
    assert further(m.down) == {"file llm-A lowest": 1 / N11 + 1 / N11} and m.lead == "behind"  # 0.40 - 0.40 = 0, so c = 0


def test_a_result_on_file_of_a_removed_episode_counts_for_its_arms_lowest():
    """7.1: also that of a retry which is not used. For an own error alone 7.1 does not name it."""
    gone = {"n": 11, "removed": [PPO[11]], "known": [("ppo", (10, 0, 4), 0.10)]}
    m = A.compare(two(**gone), 0.025).main
    assert further(m.up) == {"file ppo lowest": 387 / N11} and m.lead == "neither"
    m = A.compare(two(removed=[PPO[11]], known=[("ppo", (10, 0, 4), 0.10)], crashed=[PPO[12]]), 0.025).main
    assert further(m.up)["own ppo"] == 12 / N11, "at 0.35 and not at 0.10"


def test_the_second_time_the_known_result_is_one_of_the_lowest():
    """Row 10, detail 1: an own error is not scored above a result that stands in the same set."""
    back = known(11, [0.10, *[5.9 / 9] * 9])
    m = A.compare(two(lost=[PPO[11]], known=back, crashed=[PPO[12]]), 0.025).main
    assert further(m.up) == {"own ppo": 12 / N11, "known": 1 / N11, "own ppo + known": 563 / N12} and m.lead == "neither"


def test_two_known_results_come_back_together():
    """Row 10, detail 2: two losses that are harmless one at a time can take a claim away together. 0.35 - 0.50 = -0.15 on each."""
    m = A.compare(two(lost=[PPO[11], PPO[12]], known=known(11, 0.35) + known(12, 0.35)), 0.025).main
    assert further(m.up) == {"known": 199 / N12} and m.lead == "neither"


def test_a_loss_for_another_cause_without_a_result_only_leaves_its_pair_out():
    assert further(A.compare(two(lost=[PPO[11]], unplayed=[MODEL[12]]), 0.025).main.up) == {}


def test_the_count_of_tests():
    """7.5: row 9 has four tests that ppo is ahead. That the model is ahead has two: the file high, and none for ppo's own error. Above minus delta favours
    ppo: four. Below delta favours the model: two."""
    s = A.compare(two(**ROWS["9"][0]), 0.025)
    assert A.tests_made([s]) == 4 + 2 + 4 + 2


# ------------------------------------------------------------------------------------------------- equivalence, condition 1 and a slope
@pytest.mark.parametrize("low, high, above, below", [(0.35, 0.60, 57, 12), (0.40, 0.65, 12, 57), (0.40, 0.60, 12, 12)])
def test_practical_equivalence(low, high, above, below):
    """Ten pairs at 0. The removed file is low in the test above minus delta and high in the one below delta."""
    ppo = np.full((11, 10), 0.50)
    ppo[0] = [low, *[(5.0 - low) / 9] * 9]
    ppo[1] = [high, *[(5.0 - high) / 9] * 9]
    m = A.compare(data(ppo, [0.50] * 11, b="llm-A", names=NAMES, removed=[PPO[11]]), 0.025).main
    assert further(m.above) == {"file ppo lowest": above / N11} and further(m.below) == {"file ppo highest": below / N11}
    assert m.equivalent == (above == below == 12)
    m = A.compare(data(ppo, [0.50] * 11, b="llm-A", names=NAMES, crashed=[PPO[11]]), 0.025).main
    assert further(m.above) == {"own ppo": above / N11} and further(m.below) == {}


def test_condition_1_takes_the_estimate_of_every_try():
    """10 at +0.10; 0.85/11, 0.85/11 and 0.70/12 with what was lost."""
    m = A.compare(two(**ROWS["9"][0]), 0.0125).main
    assert sorted(m.size) == pytest.approx([0.70 / 12, 0.85 / 11, 0.85 / 11, 0.1])
    ppo = np.full((12, 10), 0.56)
    ppo[0] = [0.40, *[5.2 / 9] * 9]
    c21 = A.compare(data(ppo, [0.50] * 12, removed=[PPO[12]]), 0.0125)
    assert further(c21.main.up) == {"file ppo lowest": 13 / N12} and c21.main.lead == "ahead"
    assert min(c21.main.size) == pytest.approx(0.56 / 12) and min(c21.main.size) < A.DELTA


def declining(**lost):
    """Section 4's slope: 0.70, 0.65 and 0.60 against 0.50 on eleven pairs, and a twelfth that is lost at levels 0 and 2."""
    ppo = np.repeat(np.array([[0.70, 0.65, 0.60]] * 12)[..., None], 10, 2)
    for at, level, x in ((0, 0, 0.50), (1, 0, 0.80), (0, 2, 0.50), (1, 2, 0.70)):
        mean = ppo[at, level, 0]
        ppo[at, level] = [x, *[(10 * mean - x) / 9] * 9]
    return data(ppo, np.full((12, 3, 1), 0.50), x=(0.0, 1.0, 2.0), **lost)


def test_a_slope_holds_in_every_combination_of_the_scores():
    c21 = A.compare(data(np.full((12, 10), 0.70), [0.50] * 12), 0.0125)
    o = A.curve(declining(removed=[("ppo", (11, 0, ALL)), ("ppo", (11, 2, ALL))]), c21, "s_b", "down").main
    for fall in o.falls:
        assert fall.p == 1 / N11 and {tuple(which for _, _, which in way.files): p for way, p in fall.more.items()} == {
            (LOW, LOW): 2 / N12, (LOW, HIGH): 68 / N12, (HIGH, LOW): 1 / N12, (HIGH, HIGH): 1 / N12}
    assert o.joint == "none" and not o.supported
    o = A.curve(declining(removed=[("ppo", (11, 2, ALL))]), c21, "s_b", "down").main
    assert {way.files[0][2]: p for way, p in o.falls[0].more.items()} == {LOW: 1 / N12, HIGH: 2 / N12} and o.joint == "declined"  # (0.50 or 0.70 - 0.70)/2


def test_the_reruns_of_a_curve_do_not_give_back_a_slope_that_a_removed_file_took():
    """7.6 with 7.1's last point: the rule for a rerun that fills in both arms' episodes is the one for own errors."""
    c21 = A.compare(data(np.full((12, 10), 0.70), [0.50] * 12), 0.0125)
    x = A.curve(declining(removed=[("ppo", (11, 0, ALL)), ("ppo", (11, 2, ALL))], lost=[("heuristic", (11, 1, 0))]), c21, "s_b", "down")
    assert all(t.withdrawn for t in A.curve(declining(removed=[("ppo", (11, 0, ALL)), ("ppo", (11, 2, ALL))]), c21, "s_b", "down").main.falls)
    assert x.main.joint == "declined", "the heuristic has no episode there, so the pair stays out"


# ------------------------------------------------------------------------------------------------- the sentences
def test_the_sentence_for_a_removed_file():
    s = A.compare(two(**ROWS["6"][0]), 0.025)
    assert s.taken_back() == [
        ("On the episodes completed, the test put these policies ahead of the model. It no longer did once the 10 episodes of the trained policy whose files had been "
        "removed or changed (D-0007) were scored at its lowest result and the one episode of the model whose files had been removed or changed (D-0007) was "
        "scored at its highest result (0.064, 95% interval -0.033 to 0.100), so we do not make the claim.")]
    s = A.compare(two(**ROWS["9"][0]), 0.025)
    assert s.taken_back() == [
        ("On the episodes completed, the test put these policies ahead of the model. It no longer did once the 10 episodes of the trained policy whose files had been "
        "removed or changed (D-0007) were scored at its lowest result and the 10 episodes that the trained policy lost to its own errors were scored at its lowest "
        "result (0.058, 95% interval 0.000 to 0.100), so we do not make the claim.")]
    assert A.compare(two(**ROWS["2"][0]), 0.025).taken_back() == []


def test_the_sentence_for_practical_equivalence_and_a_removed_file():
    ppo = np.full((11, 10), 0.50)
    ppo[0] = [0.35, *[4.65 / 9] * 9]
    s = A.compare(data(ppo, [0.50] * 11, b="llm-A", names=NAMES, removed=[PPO[11]]), 0.025)
    assert s.equivalence() == [
        ("On the episodes completed, the difference from the model was smaller than 0.05. This was no longer established once the 10 episodes of the trained policy "
        "whose files had been removed or changed (D-0007) were scored at its lowest and at its highest result, so we do not claim it.")]


# ------------------------------------------------------------------------------------------------- 5. the title
H2 = A.compare(data([0.6] * 12, [0.5] * 12), 0.0125)
CLEAR, WEAK = [0.40] * 10, [0.40] * 8 + [0.60] * 2


def model_ahead(means, *more, low=0.20, **lost):
    """ppo's means against a model at 0.50, whose further pairs are (ppo, model). ppo's lowest NS is `low`, on a pair whose mean stays."""
    ppo = np.array([[m] * 10 for m in (*means, *(p for p, _ in more))])
    ppo[0] = [low, *[(4.0 - low) / 9] * 9]
    return A.compare(data(ppo, [0.50] * len(means) + [m for _, m in more], b="llm-A", names=NAMES, **lost), 0.025)


def titled(*studies):
    return A.title(H2, H2, {f"m{i}": s for i, s in enumerate(studies)}, needs_h1=False)["tuning"]


def test_a_model_that_its_own_errors_put_behind_still_counts_as_ahead():
    """5.1, event 3756. The model's lowest NS is 0.10, on a pair where ppo has 0.00."""
    ppo, model = np.full((11, 10), 0.40), np.full(11, 0.50)
    ppo[1], model[1] = 0.0, 0.10
    s = A.compare(data(ppo, model, b="llm-A", crashed=[MODEL[11]]), 0.025)
    assert (s.main.down.p, further(s.main.down), s.main.lead) == (1 / 1024, {"own llm-A": 177 / N11}, "neither")
    assert not titled(s) and A.for_the_title(s) == []


def test_a_model_that_only_the_policies_own_errors_put_ahead():
    """5.2 and 5.3."""
    s = model_ahead(WEAK, (0.4, 0.5), (0.4, 0.5), crashed=[PPO[11], PPO[12]])
    assert s.main.down.p == 56 / 1024 and s.main.lead == "neither" and not titled(s)
    assert A.for_the_title(s) == [("With the 20 episodes that ppo lost to its own errors scored at its lowest result, the model would be ahead of these policies, so "
                                  "the title claims no lead.")]
    s = model_ahead(WEAK, (0.4, 0.5), crashed=[PPO[11]])
    assert titled(s) and A.for_the_title(s) == []


def test_a_model_whose_removed_file_and_the_policies_own_error_put_it_ahead_together():
    """5.4: the model's highest NS is 0.60 against 0.40, and ppo's lowest 0.30 against 0.50."""
    def of(**lost):
        ppo, model = np.array([[m] * 10 for m in (*WEAK, 0.40, 0.40)]), np.full(12, 0.50)
        ppo[0], ppo[1], model[1] = [0.30, *[3.7 / 9] * 9], 0.50, 0.60
        return A.compare(data(ppo, model, b="llm-A", names=NAMES, **lost), 0.025)
    s = of(removed=[MODEL[11]], crashed=[PPO[12]])
    assert not titled(s) and A.for_the_title(s) == [
        ("With the one episode of the model whose files had been removed or changed (D-0007) scored at its highest result and the 10 that ppo lost to its own errors at "
        "its lowest, the model would be ahead of these policies, so the title claims no lead.")]
    assert titled(of(removed=[MODEL[11]], lost=[PPO[12]])) and titled(of(lost=[MODEL[11]], crashed=[PPO[12]]))


def test_a_model_that_only_the_policies_removed_files_put_ahead():
    """5.5: 10.4 has them scored like own errors, at ppo's lowest."""
    s = model_ahead(WEAK, (0.4, 0.5), (0.4, 0.5), removed=[PPO[11], PPO[12]])
    assert not titled(s) and A.for_the_title(s) == [
        ("With the 20 episodes of ppo whose files had been removed or changed (D-0007) scored at its lowest result, the model would be ahead of these policies, so the "
        "title claims no lead.")]


def test_a_model_that_only_its_known_result_puts_ahead():
    """10.4: nine pairs at -0.10 and one at +0.10 with it would do; eight and two without it do not. The known pair: 0.40 - 0.70 = -0.30, c = 3 in the wrong
    direction, so 56 of 2,048 and, with two such pairs, 56 of 4,096."""
    s = model_ahead(WEAK, (0.4, 0.5), (0.4, 0.5), lost=[MODEL[11], MODEL[12]], known=[("llm-A", (10, 0, 0), 0.70), ("llm-A", (11, 0, 0), 0.70)])
    assert not titled(s)


def test_h1_was_tested_against_every_model_on_the_list():
    """5.6."""
    tie = A.compare(data(cents(50, 40) * 6, cents(40, 50) * 6, b="llm-A"), 0.025)
    five = A.compare(data(cents(60, 60, 60, 60, 60), [0.5] * 5, b="llm-A"), 0.025)
    none = A.compare(data([0.6] * 6, [0.5] * 6, b="llm-A", lost=[("llm-A", (ALL, 0, 0))]), 0.025)
    assert titled(tie) and not titled(tie, five) and not titled(tie, none) and not titled()


# ------------------------------------------------------------------------------------------------- 6. the counts, and 7. the reasons
def counts():
    ppo = np.full((8, 10), 0.60)
    return A.compare(data(ppo, [0.50] * 8, lost=[("ppo", (0, 0, 0)), ("ppo", (1, 0, 0))], crashed=[("ppo", (1, 0, 1))], unplayed=[("ppo", (2, 0, ALL))]), 0.0125)


def test_the_number_of_pairs_beside_both_p_values():
    s = counts()
    row = A.study_row("H2", "C2.1", s, s.main)
    assert row["pairs"] == 7 and row["pairs_with_a_seed_missing_otherwise"] == 3
    other = A.compare(replace(s.data, a="heuristic", b="ppo"), 0.0125)
    assert A.study_row("H2", "C2.1", other, other.main)["pairs_with_a_seed_missing_otherwise"] == 3
    s = A.compare(data([0.6] * 8, [0.5] * 8, a="sft-small", b="sft-base"), 0.0125)
    assert "pairs_with_a_seed_missing_otherwise" not in A.study_row("H5", "C5.1", s, s.main)


def test_a_pair_that_only_an_own_error_took_a_seed_from_is_not_counted():
    s = A.compare(data(np.full((8, 10), 0.60), [0.50] * 8, lost=[("ppo", (0, 0, 0))], crashed=[("ppo", (3, 0, 1))]), 0.0125)
    assert A.study_row("H2", "C2.1", s, s.main)["pairs_with_a_seed_missing_otherwise"] == 1


def test_the_number_of_pairs_that_each_t_k_rests_on():
    assert counts().seed_pairs() == {"T_k": [5, 6, *[7] * 8]}


def test_the_number_of_pairs_of_a_curves_t_k():
    c21 = A.compare(data(np.full((12, 10), 0.70), [0.50] * 12), 0.0125)
    x = A.curve(declining(lost=[("ppo", (4, 1, 0))]), c21, "s_b", "down")
    slope, last = [11, *[12] * 9], [12] * 10
    assert x.seed_pairs() == {"T_k slope_own": slope, "T_k slope_nominal": slope, "T_k outermost_own": last, "T_k outermost_nominal": last}


def test_the_reasons_of_a_removed_file():
    d = data([0.6] * 3, [0.5] * 3, b="llm-A", lost=[("llm-A", (ALL, 0, 0))])
    twice, gone, out = ("machine-lost", None), ("file-removed", "D-0007"), ("machine-lost", "D-0009")
    assert A.reasons(d, dict(zip(d.pairs, (out, gone, twice), strict=True)), {}) == [
        "its episodes twice lost days to technical failures", "files of its episodes had been removed or changed (D-0007)", "a decision left its episodes out (D-0009)"]
