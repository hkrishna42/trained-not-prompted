#!/bin/bash
# Step 6: the tasks that Hari's approval opens. From the repository's root:
#   bash docs/ops/merge_day/addtasks.sh V W
# V and W are the events of Hari's two notes. Nothing is added unless both are theirs and name the approved commits.
# If Hari declined C5, E10 or X8, delete its lines below first.
set -eu
V=${1:?the event of the first note} W=${2:?the event of the second note}

approved() {  # event, commit
  [ "$(jq -r --argjson n "$1" --arg c "$2" 'select(.seq==$n and .actor=="hari" and .type=="note" and (.data.text|contains($c)))|.seq' harness/ledger/events.jsonl)" = "$1" ] ||
    { echo "event $1 is no note of Hari's that names $2" >&2; exit 1; }
}
approved "$V" 6018030204e41222850e602466619db53bd88bad
approved "$W" 1920f860bf6223ddd69ebf8650c2b692ba2a0a7a

add() {  # id, phase, gate, owner, deps, reviewers, title, acceptance, reason
  ./h task add --actor lead --id "$1" --phase "$2" --gate "$3" --owner "$4" --deps "$5" --review "$6" --title "$7" --accept "$8" --reason "$9"
}

# C5
SET() { echo "Set $1 of protocol 10.8 is closed and drawn from, its drawn runs are rerun from a clean clone and reported as 10.8 says, and its reproduction is complete as 10.8 defines it."; }
WHY="Hari approved C5 (event $V). D-0293 adds this task then, with this acceptance. The auditor makes a smoke run after the closing note if no other run is due."
add T4.7a 4 G4 integrity-auditor T3.7,T4.7 prof-stats "Reproduce a tenth of the second set of official runs" "$(SET 2)" "$WHY"
add T6.1a 6 G6 integrity-auditor T6.1 prof-stats "Reproduce a tenth of the third set of official runs" "$(SET 3)" "$WHY"

# E10
add T2.6e 2 G2 calibration-analyst T2.4,T2.6 prof-stats,prof-or "The check of env_spec 5.2 before G2, on the written worlds" \
"A registered analysis run from main, with T2.4's frozen code (analysis/calibration/worldcheck.py) and after T2.6, reads the train and dev nominal worlds and no other, and reports every item that env_spec 5.2 lists under 'The check before G2'. If more than 10% of the data SKU-worlds are corners, the lead takes the draw limit of protocol 3.5 to protocol-author. A narrower limit needs Hari's approval; then every world is written again with the same keys, and this check and every other run that read the old worlds are made again." \
"Hari approved E10 (event $V): this check runs after T2.6 and not inside T2.4, so it needs a task of its own. G2 cannot pass before it."

# X8
LIST="A decision filed before the campaign's first run lists what it plays, trains or fits, each with the hash of its files, every figure that the protocol prints from that work, by section, and the works that it leaves to a later one of the four campaigns. prof-stats and the integrity-auditor review the decision before the first run (protocol 7.1). run-operator makes the runs from the main checkout after T2.12, once, as official runs."
SAME="Where a run repeats an earlier dev run, every file is compared with the earlier one, apart from what 7.1 lets differ. A difference stops every figure of both runs until a reviewed decision names its cause."
WHY="Hari approved X8 (event $W): a figure from practice worlds or from the calibration reaches the paper only from an official run of one of four campaigns. Protocol 10.10 gives them to the lead, and no task had them."
add T3.12 3 G3 lead T2.12 prof-stats,integrity-auditor "Campaign calibration-v1: the calibration and the solver checks as official runs" \
"$LIST It holds T2.4's fit; the checks on constructed cases whose figures the protocol prints (T3.3's gap and exact pricing share, pto's 20 cases of S14, T3.4's comparison with the library, the variants of class H*); the count of analysis/realism/rates.py; and then the realism report (events 3250 and 3273). $SAME" "$WHY"
add T3.13 3 G3 lead T2.12 prof-stats,integrity-auditor "Campaign pilot-v1: the pilot as official runs" \
"$LIST It holds naive, oracle, oracle-list, hindsight and heuristic, the last at attempt 0 and at the version kept after attempt 5, on the 30 dev pairs, for the figures of 5.4 and 13.5, and T3.5's three trainings at attempt 0's hash. Its decision comes before the first run of T3.3a and of T3.5 if those runs are to be the official ones (events 3272 and 3274). $SAME" "$WHY"
add T3.14 3 G3 lead T3.5 prof-stats,integrity-auditor "Campaign train-v1: the ten final trainings of ppo as official runs" \
"$LIST It holds one completed training run for each of the seeds 100 to 109, after the loop of T3.6 for ppo has ended and before arm:ppo is frozen. A run that the machine ended starts again from the beginning after a RETRY 10.4 note that the integrity-auditor checks; a third start needs a decision first. Each run compares the hashes of its files at its start and at its end (event 3275)." "$WHY"
add T3.15 3 G3 lead T3.6 prof-stats,integrity-auditor "Campaign dev-v1: the frozen arms on the dev worlds as official runs" \
"$LIST It holds S7's runs of the frozen arms that call no model, after the last freeze of a tier-1 arm and before H2's sensitivity record (7.8) and T3.7. With it the four decisions together hold every work whose printed figures can be played, trained or fitted again from frozen files, among them T2.9's probe with the old gate's verdicts, 8.9's check on shifted dev worlds, the dev score of ppo's tuning seed and 4.10's check of the Poisson count. $SAME" "$WHY"
./h note --actor lead --task T3.3a "T3.3a's first run waits for the decision of T3.13 (pilot-v1) if the pilot's own runs are to be the official ones. The same holds for T3.5's three trainings."
./h note --actor lead --task T3.7 "T3.7 waits for T3.15 (dev-v1): H2's sensitivity record reads its runs and comes before the first official run on a test world (protocol 7.8, 10.10)."
