#!/bin/bash
# T2.9c: places every case of docs/review_responses/T2.9c-supplement.md on copies of the two texts, with the commands that stand on the page itself:
# cases 1 to 7, and cases 1, 2, 5, 6 and 7 again with U21 in the place of U20 (the page: "write 20 for 21 in the command"). Usage: place.sh FOLDER
S=/private/tmp/claude-501/s/266707906230/scratchpad
W=/Users/hari/code/retail-sim/.claude/worktrees/agent-abac7734da7f554e8
PAGE=${PAGE:-$W/docs/review_responses/T2.9c-supplement.md}
V=$S/t29b-sup8/after
OUT=${1:?folder}
sum() { shasum -a 256 < "$1" | cut -c1-64; }
for c in 1 2 3 4 5 6 7 1b 2b 5b 6b 7b; do
  mkdir -p "$OUT/c$c"
  k=${c%b}
  case $k in 5|6) key='5, 6';; *) key=$k;; esac
  cmd=$(sed -n -E "s/^$key +(awk .*)\$/\\1/p" "$PAGE")
  [ -n "$cmd" ] && [ "$(printf '%s\n' "$cmd" | wc -l)" -eq 1 ] || { echo "case $c: the page has no single command"; exit 1; }
  if [ "$k" != "$c" ]; then
    second=${cmd/|21)/|20)}
    [ "$second" != "$cmd" ] || { echo "case $c: no 21 to replace"; exit 1; }
    cmd=$second
  fi
  cmd=${cmd/PAGE/\"$PAGE\"}; cmd=${cmd/COPY/\"$OUT/c$c/page.md\"}
  eval "$cmd" || exit 1
  case $k in 5) base=$OUT/c3/protocol.md;; 6|7) base=$OUT/c4/protocol.md;; *) base=$V/protocol.md;; esac
  n=$(python3 -I "$W/docs/ops/merge_day/am_apply.py" "$OUT/c$c/page.md" "$base" "$V/env_spec.md" "$OUT/c$c") || { echo "case $c: the tool refuses"; exit 1; }
  echo "case $c | $n | items $(sed -nE 's/^## (U[0-9]+)\..*/\1/p' "$OUT/c$c/page.md" | tr '\n' ' ')| protocol $(sum "$OUT/c$c/protocol.md") | env_spec $(sum "$OUT/c$c/env_spec.md")"
done
