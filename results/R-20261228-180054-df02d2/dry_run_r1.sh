#!/bin/bash
# T2.9c, second version of the page (round 1): the twelve placements by place.sh, with the commands that stand on the page, and the ten tests on main that read
# one of the two texts, on four of the placed texts, one after the other: case 1, case 5 (second step), case 6 (second step without U6) and case 1b (U21 for U20).
# Cases 3 and 4 have to be the texts that the long run named as the second argument tested. The other six are made of the same blocks. In a copy of main's tree in
# scratch. It only reads the long run's log. No world, no arm, no score, no M5 value.
S=/private/tmp/claude-501/s/266707906230/scratchpad
W=/Users/hari/code/retail-sim/.claude/worktrees/agent-abac7734da7f554e8
T=$S/t29c/tree
TREE=${1:?the commit that the tree is a copy of}
LONG=/Users/hari/code/retail-sim/results/${2:?the long run}/stdout.log
OUT=${HARNESS_RUN_DIR:?run it under ./h run exec}
cp "$0" "$S/t29c/place.sh" "$OUT/"
sum() { shasum -a 256 < "$1" | cut -c1-64; }
bad=0
echo "tree under test: git archive of $TREE; main is at $(git -C $W rev-parse main)"
echo "files of the tree that differ from the commit (docs aside): $(for d in analysis experiments src tests scripts configs; do git -C $W ls-tree -r $TREE -- $d; done | while read -r _ _ blob path; do [ "$(git hash-object "$T/$path")" = "$blob" ] || echo "$path"; done | wc -l | tr -d ' ')"
echo "page: $(sum $W/docs/review_responses/T2.9c-supplement.md)"
echo "tool: $(sum $W/docs/ops/merge_day/am_apply.py) docs/ops/merge_day/am_apply.py"
P=$(mktemp -d $S/t29c/reg14.XXXXXX)
"$S/t29c/place.sh" "$P" || exit 1
[ "$(grep -c '^all as expected: yes$' "$LONG")" = 1 ] && echo "the long run $2 ended as expected" || bad=1
for c in 3 4; do
  if [ "$(grep "^case-$c | protocol $(sum "$P/c$c/protocol.md") | " "$LONG" | grep -c ' | exit 0 | passed 10 of 10 | ')" = 1 ]; then echo "case $c: this protocol text passed in $2"
  else echo "case $c: this protocol text was NOT tested"; bad=1; fi
done
for c in 2 5 6 7 1b 2b 5b 6b 7b; do cmp "$P/c1/env_spec.md" "$P/c$c/env_spec.md" || bad=1; done
TESTS="analysis/tests/test_confirm.py::test_every_quoted_sentence_is_in_the_protocol
analysis/tests/test_describe.py::test_the_short_phrases_are_the_texts
analysis/tests/test_inputs.py::test_the_arms_of_s8_and_s9_are_the_texts
analysis/tests/test_inputs.py::test_the_fixed_sentences_are_the_texts
analysis/tests/test_inputs.py::test_the_labels_have_the_values_of_env_spec
analysis/tests/test_pilot.py::test_the_fixed_words_are_the_protocols
analysis/tests/test_products.py::test_every_fixed_sentence_is_in_the_protocol
experiments/tests/test_evaluate.py::test_the_summary_carries_exactly_protocol_5_1s_fields
experiments/tests/test_by_sku_values.py::test_the_arms_that_write_the_file_are_the_five_that_5_1_names
experiments/tests/test_by_sku_values.py::test_a_line_has_the_fields_of_5_1s_identity_row_and_three_more"
for c in 1 5 6 1b; do
  cp "$P/c$c/protocol.md" $T/docs/RESEARCH_PROTOCOL.md; cp "$P/c$c/env_spec.md" $T/docs/env_spec.md
  (cd $T && env -u UV_WORKING_DIR -u UV_PROJECT PYTHONDONTWRITEBYTECODE=1 PYTHONPATH= PYTHONSAFEPATH= UV_PROJECT_ENVIRONMENT=$S/t29c/env UV_NO_EDITABLE=1 UV_OFFLINE=1 OMP_NUM_THREADS=1 \
    nice -n 15 uv run --locked --no-editable python -m pytest -q -rA -p no:cacheprovider $TESTS) > "$P/log-$c.txt" 2>&1
  code=$?; passed=$(grep -c '^PASSED ' "$P/log-$c.txt")
  [ $code = 0 ] && [ "$passed" = 10 ] || { bad=1; tail -40 "$P/log-$c.txt"; }
  echo "case-$c | protocol $(sum $T/docs/RESEARCH_PROTOCOL.md) | env_spec $(sum $T/docs/env_spec.md) | exit $code | passed $passed of 10 | $(tail -1 "$P/log-$c.txt")"
done
echo "all as expected: $([ $bad = 0 ] && echo yes || echo no)"
exit $bad
