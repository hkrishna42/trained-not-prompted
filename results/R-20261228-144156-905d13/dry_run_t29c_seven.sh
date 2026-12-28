#!/bin/bash
# T2.9c, second pass: the dry run of docs/review_responses/T2.9c-supplement.md. place7.sh (copied beside this script) makes the seven copies with the
# commands that stand on the page and places each on copies of protocol v1.10.0 and env_spec 1.7.0 (T2.9b's placement, not yet in force) with the lab's
# own tool. Then the ten tests on main that read one of the two texts run on v1.10.0, on each of the seven and, as a control, with both texts emptied.
# Everything happens in a copy of main's tree in scratch. No world, no arm of the study, no score, no M5 value.
S=/private/tmp/claude-501/s/266707906230/scratchpad
W=/Users/hari/code/retail-sim/.claude/worktrees/agent-abac7734da7f554e8
V=$S/t29b-sup8/after
T=$S/t29c/tree
TREE=280e39bab01266ef6bbf8f2f1dbd0b939c4a2cd1
OUT=${HARNESS_RUN_DIR:?run it under ./h run exec}
cp "$0" "$S/t29c/place7.sh" "$OUT/"
sum() { shasum -a 256 < "$1" | cut -c1-64; }
bad=0
echo "tree under test: git archive of $TREE; main is at $(git -C $W rev-parse main); code and tests that differ between the two: $(git -C $W diff --name-only $TREE main -- analysis experiments src tests scripts configs pyproject.toml uv.lock | wc -l | tr -d ' ')"
echo "before: $(sum $V/protocol.md) protocol, $(sum $V/env_spec.md) env_spec"
echo "tool: $(sum $W/docs/ops/merge_day/am_apply.py) docs/ops/merge_day/am_apply.py"
P=$(mktemp -d $S/t29c/reg7.XXXXXX)
"$S/t29c/place7.sh" "$P" || exit 1

TEN="analysis/tests/test_confirm.py::test_every_quoted_sentence_is_in_the_protocol
analysis/tests/test_describe.py::test_the_short_phrases_are_the_texts
analysis/tests/test_inputs.py::test_the_arms_of_s8_and_s9_are_the_texts
analysis/tests/test_inputs.py::test_the_fixed_sentences_are_the_texts
analysis/tests/test_inputs.py::test_the_labels_have_the_values_of_env_spec
analysis/tests/test_pilot.py::test_the_fixed_words_are_the_protocols
analysis/tests/test_products.py::test_every_fixed_sentence_is_in_the_protocol
experiments/tests/test_evaluate.py::test_the_summary_carries_exactly_protocol_5_1s_fields
experiments/tests/test_by_sku_values.py::test_the_arms_that_write_the_file_are_the_five_that_5_1_names
experiments/tests/test_by_sku_values.py::test_a_line_has_the_fields_of_5_1s_identity_row_and_three_more"
tests() { (cd $T && env -u UV_WORKING_DIR -u UV_PROJECT PYTHONDONTWRITEBYTECODE=1 PYTHONPATH= PYTHONSAFEPATH= UV_PROJECT_ENVIRONMENT=$S/t29c/env UV_NO_EDITABLE=1 UV_OFFLINE=1 OMP_NUM_THREADS=1 \
  nice -n 15 uv run --locked --no-editable python -m pytest -q -rA -p no:cacheprovider --continue-on-collection-errors $TEN); }
on() {  # on NAME PROTOCOL ENV_SPEC: the ten tests with these two files in the tree
  cp "$2" $T/docs/RESEARCH_PROTOCOL.md; cp "$3" $T/docs/env_spec.md
  tests > "$P/log-$1.txt" 2>&1; code=$?
  echo "$1 | $(sum $T/docs/RESEARCH_PROTOCOL.md) | exit $code | passed $(grep -c '^PASSED ' "$P/log-$1.txt") of 10 | $(tail -1 "$P/log-$1.txt")"
}
on v1.10.0 $V/protocol.md $V/env_spec.md; [ $code = 0 ] || bad=1
for c in 1 2 3 4 5 6 7; do on "case-$c" "$P/c$c/protocol.md" "$P/c$c/env_spec.md"; [ $code = 0 ] || bad=1; done
: > "$P/empty"; on control-both-emptied "$P/empty" "$P/empty"; grep -q '^PASSED ' "$P/log-control-both-emptied.txt" && bad=1
grep -E '^(FAILED|ERROR|SKIPPED|PASSED) ' "$P/log-control-both-emptied.txt" | cut -c1-200
cp $V/protocol.md $T/docs/RESEARCH_PROTOCOL.md; cp $V/env_spec.md $T/docs/env_spec.md
echo "all as expected: $([ $bad = 0 ] && echo yes || echo no)"
exit $bad
