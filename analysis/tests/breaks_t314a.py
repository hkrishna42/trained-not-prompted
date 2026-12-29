"""Deliberate breaks for the program on the ten final learning curves (T3.14a). Not a test module: pytest does not collect it. Run it under ./h run exec,
from a checkout whose code and tests are committed:

    uv run --locked --no-editable python analysis/tests/breaks_t314a.py [--jobs N]

Each break takes one rule out of analysis/learning_curves.py, in a clone of the last commit, and names the tests that must turn red. Its item is the point
of the acceptance. The runner is T2.4a's (tests/calibration/breaks_t24a.py): a break is caught when all of its tests pass on the unchanged clone and fail
on the break. $HARNESS_RUN_DIR/result.json lists every break."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2] / "tests" / "calibration"))
import breaks_t24a as runner

F = "learning_curves.py"
READ, POINTS, SAID, REFUSED = ("test_each_seeds_drift_and_reading_on_the_limits_and_beside_them", "test_the_points_of_a_curve", "test_the_sentence_is_one_of_two_and_is_one_claim",
                               "test_curves_that_are_not_the_ten_final_ones_are_refused")
STARTS, NO_NS, SHARES, SHOWN = ("test_the_starts_of_each_seed", "test_a_pair_without_ns_is_left_out_and_listed", "test_the_input_shares_stand_beside_each_point",
                                "test_a_drift_is_printed_so_that_it_shows_its_reading")
BOUND, WORDS, NO_WORDS = ("test_under_the_fallback_the_bound_ends_the_gap_and_the_decisions_words_stand", "test_the_words_beside_converged_under_the_fallback",
                          "test_a_fallback_without_its_words_or_its_decision_is_refused")
NAMES, ON_FILE, INPUTS, NO_OTHER = ("test_the_campaigns_decision_names_one_run_of_each_anchor", "test_the_campaigns_decision_is_the_one_on_file_before_the_first_training",
                                    "test_the_inputs_are_all_that_is_read", "test_the_inputs_hold_no_other_run")
EVERY_DEV, CONSTRUCTED = "test_every_completed_run_of_dev_v1_agrees", "test_a_constructed_file_is_no_evidence"
NS = '(now[pair]["profit"] - low) / d'
ONE = 'T.need(len(done) == 1 and done[0].campaign == CAMPAIGN,'
SAME = 'T.need(all(r.result[k] == first.result[k] for k in ("files", "config")),'
RECORD = 'r.result["train_seed"] == seed and r.result["files"].get(r.filed["config"]) == r.filed["config_sha"]'
VERSION = 'of_world.setdefault(e["world_id"], e["world_sha256"])'
DEV = "T.need(set(there.get(place, [])) == {profit},"

BREAKS = [  # (point of the acceptance, what is taken out, file, old, new, tests that must turn red)
    ("1", "the last point counts", F, 'flatness([x["ns"] for x in curve])', 'flatness([x["ns"] for x in curve[:-1]])', [READ]),
    ("1", "flat is below the limit and not on it", F, '**flatness([x["ns"] for x in curve])', '**{**(f := flatness([x["ns"] for x in curve])), "reading": "flat" if abs(f["delta_flat"]) < 0.0251 else f["reading"]}', [READ]),
    ("1", "beside the limit is flat", F, '**flatness([x["ns"] for x in curve])', '**{**(f := flatness([x["ns"] for x in curve])), "reading": "flat" if abs(f["delta_flat"]) < 0.0224 else "rising" if f["delta_flat"] > 0 else "falling"}', [READ]),
    ("1", "a pair has its own gap", F, NS, '(now[pair]["profit"] - low) / 400', [READ, POINTS]),
    ("1", "naive is zero", F, NS, 'now[pair]["profit"] / d', [POINTS]),
    ("1", "the score is the mean over the pairs", F, "float(np.mean([(now", "float(np.median([(now", [NO_NS]),
    ("1", "the count has all three", F, '("rising", "flat", "falling")}', '("rising", "falling", "flat")[:2]}', [READ]),
    ("1", "each seed has its own row", F, "for k, s in seeds.items()],\n", "for k, s in list(seeds.items())[1:]],\n", [READ, STARTS]),
    ("1", "a printed drift shows its reading", F, "(abs(float(text)) < DELTA / 2) == (abs(drift) < DELTA / 2) and ", "", [SHOWN]),
    ("1", "a printed drift is 0 only if it is", F, " and (float(text) == 0) == (drift == 0)", "", [SHOWN]),
    ("1", "pairs without NS are listed", F, '"pairs_without_ns": without,', '"pairs_without_ns": [],', [NO_NS]),
    ("2", "converged takes all ten", F, 'count["flat"] == len(SEEDS)', 'count["flat"] >= len(SEEDS) - 1', [SAID]),
    ("2", "a falling curve is not converged", F, 'count["flat"] == len(SEEDS)', 'not count["rising"]', [SAID]),
    ("2", "a rising curve is not converged", F, 'count["flat"] == len(SEEDS)', 'not count["falling"]', [SAID]),
    ("2", "the three numbers in their places", F, "rising for {{rising}}, flat for {{flat}} and falling for {{falling}}", "rising for {{falling}}, flat for {{flat}} and falling for {{rising}}", [SAID]),
    ("2", "the label", F, 'ON = "development worlds"', 'ON = "test worlds"', [READ, SAID]),
    ("2", "5.4's words beside converged", F, ' Neither a stronger reference planner nor a weaker naive "\n             "rule is conservative everywhere.")', '")', [SAID, WORDS]),
    ("2", "the words of the fallback's decision", F, 'A.reworded(CONVERGED if count["flat"] == len(SEEDS) else COUNTED.format(**count), config, ("4.3 (results)",))',
     '(CONVERGED if count["flat"] == len(SEEDS) else COUNTED.format(**count))', [WORDS, NO_WORDS]),
    ("2", "the bound ends the gap under the fallback", F, "json.dumps(A.as_planner(e))", "json.dumps(e)", [BOUND]),
    ("2", "the fallback's decision is in the ledger", F, '        decided(events, config["fallback"], harness["ROOT"])\n', "        pass\n", [NO_WORDS]),
    ("2", "no sign that TeX reads as a command", F, "T.need(not A.NOT_AS_TYPED.search(sentence),", "T.need(True,", [NO_WORDS]),
    ("2", "the sentence is a claim", F, '"where": "results", "text": sentence}])', '"where": "results", "text": sentence}][:0])', [SAID]),
    ("3", "no more than one completed run", F, ONE, "T.need(done and done[0].campaign == CAMPAIGN,", [REFUSED]),
    ("3", "of train-v1", F, ONE, "T.need(len(done) == 1,", [REFUSED]),
    ("3", "that ended ok", F, "if r.ok and r.start[\"seed\"] == seed]", "if r.start[\"seed\"] == seed]", [REFUSED, STARTS]),
    ("3", "and is official", F, '[r for r in trainings if r.start["kind"] == "official"], {}', "trainings, {}", [REFUSED, STARTS]),
    ("3", "one set of files", F, 'for k in ("files", "config")),', 'for k in ("config",)),', [REFUSED]),
    ("3", "one configuration", F, 'for k in ("files", "config")),', 'for k in ("files",)),', [REFUSED]),
    ("3", "all ten are compared", F, SAME, SAME.replace("all(", "seed == 103 or all("), [REFUSED]),
    ("3", "the seed on record", F, RECORD, RECORD.split(" and ")[1], [REFUSED]),
    ("3", "the configuration on record", F, RECORD, RECORD.split(" and ")[0], [REFUSED]),
    ("3", "the study's dev worlds and seeds", F, "        T.on_the_studys_worlds(r, index)\n", "", [REFUSED]),
    ("3", "one version of a world, and not of a pair", F, VERSION, 'of_world.setdefault((e["world_id"], e["eval_seed"]), e["world_sha256"])', [REFUSED]),
    ("3", "in all ten runs", F, "first, played, of_world, versions = trained[SEEDS[0]], {}, {}, {}\n    for seed, r in trained.items():\n", "first, played, versions = trained[SEEDS[0]], {}, {}\n    for seed, r in trained.items():\n        of_world = {}\n", [REFUSED]),
    ("3", "one run of each anchor is named", F, "T.need(len(own) == 1, f\"{decision} names", "T.need(own, f\"{decision} names", [NAMES]),
    ("3", "a run named twice is one", F, 'dict.fromkeys(re.findall(r"R-\\d{8}-\\d{6}-[0-9a-f]{6}", text))', 're.findall(r"R-\\d{8}-\\d{6}-[0-9a-f]{6}", text)', ["test_a_run_that_the_decision_names_twice_is_one_run"]),
    ("3", "the decision came before the first training", F, "T.need(all(r.follows(event) for r in official),", "T.need(True,", [ON_FILE]),
    ("3", "a failed first training counts there too", F, "for r in official), f\"{decision} was filed", "for r in official if r.ok), f\"{decision} was filed", ["test_a_decision_after_a_failed_first_training_is_late"]),
    ("3", "the decision's file is the ledger's", F, 'T.need(file.is_file() and R.sha(file) == event["data"]["sha"],', "T.need(True,", [ON_FILE]),
    ("3", "the decision is in the ledger", F, 'T.need(event, f"{name} is not a decision in the ledger")', "pass", [ON_FILE, NO_WORDS]),
    ("3", "no input is left out", F, "T.need(set(inputs) == wanted,", "T.need(set(inputs) >= wanted,", [NO_OTHER]),
    ("3", "and none is too many", F, "T.need(set(inputs) == wanted,", "T.need(set(inputs) <= wanted,", [INPUTS]),
    ("3", "every input is official", F, 'T.need(run.filed["kind"] == "official",', "T.need(True,", ["test_an_anchor_is_an_official_run_that_ended_ok"]),
    ("3", "the files are the ledger's", F, 'T.need(file not in run.filed["files"] or R.sha', 'T.need(True or R.sha', ["test_a_file_that_is_read_is_the_one_that_the_ledger_has"]),
    ("3", "a constructed configuration is no evidence", F, 'R.evidence([json.loads(Path(env["CONFIG"]).read_text())], env["CONFIG"], constructed)[0]', 'json.loads(Path(env["CONFIG"]).read_text())', [CONSTRUCTED]),
    ("3", "nor a constructed ledger", F, 'R.evidence(harness["read_events"](), "the ledger", constructed)', 'harness["read_events"]()', [CONSTRUCTED]),
    ("3", "nor a constructed run", F, '    R.evidence([run.result, *T.lines(run, "episodes.jsonl")], name, constructed)\n', "", [CONSTRUCTED]),
    ("3", "a run of kind analysis", F, 'T.need(env["RUN_KIND"] == "analysis",', "T.need(True,", ["test_official_records_are_read_only_by_a_run_of_kind_analysis"]),
    ("4", "a start that failed counts", F, 'Counter(r.start["seed"] for r in trainings)', 'Counter(r.start["seed"] for r in trainings if r.ok)', [STARTS]),
    ("4", "a start of any kind counts", F, 'Counter(r.start["seed"] for r in trainings)', 'Counter(r.start["seed"] for r in official)', [STARTS]),
    ("4", "an evaluation is no start", F, ' and "experiments.evaluate" not in r.start["cmd"]', "", [STARTS]),
    ("4", "nor is a training of ppo-ref", F, 'if r.arm == "ppo" and "experiments.evaluate"', 'if r.arm.startswith("ppo") and "experiments.evaluate"', [STARTS]),
    ("4", "nothing after its own start is read", F, "events = events[:1 + next(", "events = events[:len(events) + next(", [STARTS]),
    ("5", "dev-v1 is compared", F, "    same_in_dev(last, [runs[x] for x in dev])\n", "", [REFUSED, EVERY_DEV]),
    ("5", "to the last digit", F, DEV, "T.need(there.get(place) and all(abs(x - profit) < 1e-6 for x in there[place]),", [REFUSED]),
    ("5", "every completed run there", F, DEV, "T.need(profit in there.get(place, []),", [EVERY_DEV]),
    ("5", "a pair that it lacks stops", F, DEV, "T.need(set(there.get(place, [profit])) == {profit},", [REFUSED]),
    ("5", "it is the last checkpoint that is compared", F, "        last |= {(seed", "        now = {k[1:]: e for k, e in played[seed].items() if k[0] == 1}\n        last |= {(seed", [READ]),
    ("5", "training seed 0 is no input", F, ".get(R.TRAIN_SEED, [\"\"])[0] in map(str, SEEDS)]", ".get(R.TRAIN_SEED, [\"\"])[0]]", [READ]),
    ("6", "the shares are those of the checkpoint", F, "of = T.shares(list(now.values()))", "of = T.shares(list(played[seed].values()))", [SHARES]),
]

if __name__ == "__main__":
    runner.CODE, runner.TESTS, runner.BREAKS = "analysis", "analysis/tests/test_learning_curves.py", BREAKS
    runner.main(sys.argv[1:])
