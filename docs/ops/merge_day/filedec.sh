#!/bin/bash
# Lead's tool for the merge (README.md here): file one decision per item from am_decisions.py's folders, print ITEM=D-xxxx pairs for am_place.py.
# filedec.sh DIR TASK ITEM...   To be run only after Hari's signed approval; the folder must have been made with that event's number.
set -eu; cd /Users/hari/code/retail-sim; D=$1; T=$2; shift 2
grep -qE 'ledger event (9999|@APPROVAL@)' "$D"/*/context.txt && { echo "these texts are a dry run (no approval's number in them)"; exit 1; }
for x in "$@"; do
  w=(); [ -s "$D/$x/wrong.txt" ] && w=(--wrong-if "$(cat "$D/$x/wrong.txt")")
  o=$(./h decision add --actor lead --task "$T" --title "$(cat "$D/$x/title.txt")" --context "$(cat "$D/$x/context.txt")" --options "$(cat "$D/$x/options.txt")" --choice "$(cat "$D/$x/choice.txt")" --why "$(cat "$D/$x/why.txt")" "${w[@]}")
  echo "$x=$(echo "$o" | grep -oE 'D-[0-9]{4}' | head -1)"
done
