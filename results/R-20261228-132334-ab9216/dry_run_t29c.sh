#!/bin/bash
# T2.9c: the dry run of docs/review_responses/T2.9c-supplement.md. It places the page's blocks on copies of protocol v1.10.0 and env_spec 1.7.0
# (T2.9b's placement, not yet in force) with the lab's own tool, in the eight ways in which U1, U5 and U6 can be left out, and runs the tests that
# read the two texts on each. Everything happens in a copy of main's tree in scratch. No world, no arm, no score, no M5 value.
S=/private/tmp/claude-501/s/266707906230/scratchpad
W=/Users/hari/code/retail-sim/.claude/worktrees/agent-abac7734da7f554e8
T=$S/t29c/tree
OUT=${HARNESS_RUN_DIR:?run it under ./h run exec}
cp "$0" "$OUT/dry_run_t29c.sh"
bad=0
echo "tree under test: git archive of c10c6b39b2d9941717851cb7ac5744f17aabfd08"
echo "before: $(shasum -a 256 < $S/t29b-sup8/after/protocol.md | cut -c1-64) protocol, $(shasum -a 256 < $S/t29b-sup8/after/env_spec.md | cut -c1-64) env_spec"
echo "tool: $(shasum -a 256 < $W/docs/ops/merge_day/am_apply.py | cut -c1-64) docs/ops/merge_day/am_apply.py"
tests() { (cd $T && env -u UV_WORKING_DIR -u UV_PROJECT PYTHONDONTWRITEBYTECODE=1 PYTHONPATH= PYTHONSAFEPATH= UV_PROJECT_ENVIRONMENT=$S/t29c/env UV_NO_EDITABLE=1 UV_OFFLINE=1 OMP_NUM_THREADS=1 \
  nice -n 15 uv run --locked --no-editable python -m pytest -q -rfExXs -p no:cacheprovider "$@"); }
SEVEN="analysis/tests/test_confirm.py::test_every_quoted_sentence_is_in_the_protocol analysis/tests/test_describe.py::test_the_short_phrases_are_the_texts analysis/tests/test_inputs.py::test_the_fixed_sentences_are_the_texts analysis/tests/test_inputs.py::test_the_labels_have_the_values_of_env_spec analysis/tests/test_pilot.py::test_the_fixed_words_are_the_protocols analysis/tests/test_products.py::test_every_fixed_sentence_is_in_the_protocol experiments/tests/test_evaluate.py::test_the_summary_carries_exactly_protocol_5_1s_fields"
SIX="analysis/tests/test_confirm.py analysis/tests/test_describe.py analysis/tests/test_inputs.py analysis/tests/test_pilot.py analysis/tests/test_products.py experiments/tests/test_evaluate.py"
for spec in "nothing:NONE" "U6:6" "U1:1" "U5:5" "U1,U5:1|5" "U1,U6:1|6" "U5,U6:5|6" "U1,U5,U6:1|5|6"; do
  name=${spec%%:*}; out=${spec#*:}; d=$(mktemp -d $S/t29c/reg.XXXXXX)
  if [ "$out" = NONE ]; then cp $W/docs/review_responses/T2.9c-supplement.md $d/page.md
  else awk "/^## [A-Z]/{skip = /^## U($out)\\./} !skip" $W/docs/review_responses/T2.9c-supplement.md > $d/page.md; fi
  n=$(python3 -I $W/docs/ops/merge_day/am_apply.py $d/page.md $S/t29b-sup8/after/protocol.md $S/t29b-sup8/after/env_spec.md $d) || bad=1
  cp $d/protocol.md $T/docs/RESEARCH_PROTOCOL.md; cp $d/env_spec.md $T/docs/env_spec.md
  tests $SEVEN > $d/log.txt 2>&1 || bad=1
  echo "left out: $name | $n | protocol $(shasum -a 256 < $d/protocol.md | cut -c1-64) | env_spec $(shasum -a 256 < $d/env_spec.md | cut -c1-64) | $(tail -1 $d/log.txt)"
done
: > $T/docs/RESEARCH_PROTOCOL.md; : > $T/docs/env_spec.md
for t in $SEVEN; do tests $t > $S/t29c/control.txt 2>&1; echo "control, both texts emptied | ${t##*::} | $(tail -1 $S/t29c/control.txt)"; done
cp $S/t29b-sup8/after/protocol.md $T/docs/RESEARCH_PROTOCOL.md; cp $S/t29b-sup8/after/env_spec.md $T/docs/env_spec.md
echo "the six files whole, on v1.10.0"; tests $SIX || bad=1
python3 -I $W/docs/ops/merge_day/am_apply.py $W/docs/review_responses/T2.9c-supplement.md $S/t29b-sup8/after/protocol.md $S/t29b-sup8/after/env_spec.md $S/t29c/p-all > /dev/null || bad=1
cp $S/t29c/p-all/protocol.md $T/docs/RESEARCH_PROTOCOL.md; cp $S/t29c/p-all/env_spec.md $T/docs/env_spec.md
echo "the six files whole, on v1.11.0 with all items ($(shasum -a 256 < $T/docs/RESEARCH_PROTOCOL.md | cut -c1-64))"; tests $SIX || bad=1
exit $bad
