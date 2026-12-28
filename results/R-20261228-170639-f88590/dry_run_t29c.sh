#!/bin/bash
# T2.9c, sixth pass (with 5.2's second sentence replaced in U22, D-0492, and U11.4 on 8.9): the dry run of docs/review_responses/T2.9c-supplement.md. place.sh (copied beside this script) makes the copies with the commands that
# stand on the page and places each on copies of protocol v1.10.0 and env_spec 1.7.0 (T2.9b's placement, not yet in force) with the lab's own tool: cases 1
# to 7, and cases 1, 2, 5, 6 and 7 with the second form of U20. Then the ten tests on main that read one of the two texts run on v1.10.0, on each placement
# and, as a control, with both texts emptied; there the seven under analysis/ run in a call of their own, because two of the three files under experiments/
# read a text while they are imported and end a call before it runs a test. Everything happens in a copy of main's tree in scratch. No world, no arm of the
# study, no score, no M5 value.
S=/private/tmp/claude-501/s/266707906230/scratchpad
W=/Users/hari/code/retail-sim/.claude/worktrees/agent-abac7734da7f554e8
V=$S/t29b-sup8/after
T=$S/t29c/tree
TREE=${1:?the commit that the tree is a copy of}
OUT=${HARNESS_RUN_DIR:?run it under ./h run exec}
cp "$0" "$S/t29c/place.sh" "$OUT/"
sum() { shasum -a 256 < "$1" | cut -c1-64; }
bad=0
echo "tree under test: git archive of $TREE; main is at $(git -C $W rev-parse main); code and tests that differ between the two: $(git -C $W diff --name-only $TREE main -- analysis experiments src tests scripts configs pyproject.toml uv.lock | wc -l | tr -d ' ')"
echo "files of the tree that differ from the commit (docs aside): $(for d in analysis experiments src tests scripts configs; do git -C $W ls-tree -r $TREE -- $d; done | while read -r _ _ blob path; do [ "$(git hash-object "$T/$path")" = "$blob" ] || echo "$path"; done | wc -l | tr -d ' ')"
echo "page: $(sum $W/docs/review_responses/T2.9c-supplement.md)"
echo "before: $(sum $V/protocol.md) protocol, $(sum $V/env_spec.md) env_spec"
echo "tool: $(sum $W/docs/ops/merge_day/am_apply.py) docs/ops/merge_day/am_apply.py"
P=$(mktemp -d $S/t29c/reg12.XXXXXX)
"$S/t29c/place.sh" "$P" || exit 1

SEVEN="analysis/tests/test_confirm.py::test_every_quoted_sentence_is_in_the_protocol
analysis/tests/test_describe.py::test_the_short_phrases_are_the_texts
analysis/tests/test_inputs.py::test_the_arms_of_s8_and_s9_are_the_texts
analysis/tests/test_inputs.py::test_the_fixed_sentences_are_the_texts
analysis/tests/test_inputs.py::test_the_labels_have_the_values_of_env_spec
analysis/tests/test_pilot.py::test_the_fixed_words_are_the_protocols
analysis/tests/test_products.py::test_every_fixed_sentence_is_in_the_protocol"
THREE="experiments/tests/test_evaluate.py::test_the_summary_carries_exactly_protocol_5_1s_fields
experiments/tests/test_by_sku_values.py::test_the_arms_that_write_the_file_are_the_five_that_5_1_names
experiments/tests/test_by_sku_values.py::test_a_line_has_the_fields_of_5_1s_identity_row_and_three_more"
tests() { (cd $T && env -u UV_WORKING_DIR -u UV_PROJECT PYTHONDONTWRITEBYTECODE=1 PYTHONPATH= PYTHONSAFEPATH= UV_PROJECT_ENVIRONMENT=$S/t29c/env UV_NO_EDITABLE=1 UV_OFFLINE=1 OMP_NUM_THREADS=1 \
  nice -n 15 uv run --locked --no-editable python -m pytest -q -rA -p no:cacheprovider --continue-on-collection-errors "$@"); }
on() {  # on NAME PROTOCOL ENV_SPEC TESTS...: these tests with these two files in the tree
  name=$1; cp "$2" $T/docs/RESEARCH_PROTOCOL.md; cp "$3" $T/docs/env_spec.md; shift 3
  tests "$@" > "$P/log-$name.txt" 2>&1; code=$?; passed=$(grep -c '^PASSED ' "$P/log-$name.txt")
  echo "$name | protocol $(sum $T/docs/RESEARCH_PROTOCOL.md) | env_spec $(sum $T/docs/env_spec.md) | exit $code | passed $passed of $# | $(tail -1 "$P/log-$name.txt")"
}
on v1.10.0 $V/protocol.md $V/env_spec.md $SEVEN $THREE; [ $code = 0 ] && [ $passed = 10 ] || bad=1
for c in 1 2 3 4 5 6 7 1b 2b 5b 6b 7b; do on "case-$c" "$P/c$c/protocol.md" "$P/c$c/env_spec.md" $SEVEN $THREE; [ $code = 0 ] && [ $passed = 10 ] || bad=1; done
: > "$P/empty"
on control-both-emptied-analysis "$P/empty" "$P/empty" $SEVEN; [ $passed = 0 ] || bad=1
on control-both-emptied-experiments "$P/empty" "$P/empty" $THREE; [ $passed = 0 ] || bad=1
grep -hE '^(FAILED|ERROR|SKIPPED|PASSED) ' "$P"/log-control-*.txt | cut -c1-200
cp $V/protocol.md $T/docs/RESEARCH_PROTOCOL.md; cp $V/env_spec.md $T/docs/env_spec.md
echo "all as expected: $([ $bad = 0 ] && echo yes || echo no)"
exit $bad
