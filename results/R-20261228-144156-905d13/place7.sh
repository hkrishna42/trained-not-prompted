#!/bin/bash
# T2.9c: places the seven cases of docs/review_responses/T2.9c-supplement.md on copies of the two texts, with the commands that stand on the page itself. Usage: place7.sh FOLDER
S=/private/tmp/claude-501/s/266707906230/scratchpad
W=/Users/hari/code/retail-sim/.claude/worktrees/agent-abac7734da7f554e8
PAGE=$W/docs/review_responses/T2.9c-supplement.md
V=$S/t29b-sup8/after
OUT=${1:?folder}
sum() { shasum -a 256 < "$1" | cut -c1-64; }
for c in 1 2 3 4 5 6 7; do
  mkdir -p "$OUT/c$c"
  case $c in 5|6) key='5, 6';; *) key=$c;; esac
  cmd=$(sed -n -E "s/^$key +(awk .*)\$/\\1/p" "$PAGE")
  [ -n "$cmd" ] && [ "$(printf '%s\n' "$cmd" | wc -l)" -eq 1 ] || { echo "case $c: the page has no single command"; exit 1; }
  cmd=${cmd/PAGE/\"$PAGE\"}; cmd=${cmd/COPY/\"$OUT/c$c/page.md\"}
  eval "$cmd" || exit 1
  case $c in 5) base=$OUT/c3/protocol.md;; 6|7) base=$OUT/c4/protocol.md;; *) base=$V/protocol.md;; esac
  n=$(python3 -I "$W/docs/ops/merge_day/am_apply.py" "$OUT/c$c/page.md" "$base" "$V/env_spec.md" "$OUT/c$c") || exit 1
  echo "case $c | $n | protocol $(sum "$OUT/c$c/protocol.md") | env_spec $(sum "$OUT/c$c/env_spec.md")"
done
