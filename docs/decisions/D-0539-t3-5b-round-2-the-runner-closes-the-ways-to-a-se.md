# D-0539: T3.5b, round 2: the runner closes the ways to a second draw that both reviews found

- Date: 2026-12-28T23:32:28Z
- Actor: lead
- Session: S-0445
- Task: T3.5b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

integrity-auditor (event 4929, with 4930) and prof-rl (event 4934) ask for changes. (1) An ended run whose record holds a call log or a file of the days but no episodes.jsonl counts as no attempt, as 7.1's sentence 'a run that ended without an episodes.jsonl played nothing' has it, and its episode is drawn anew without a note. (2) With files=lost:<day> the runner plays the days before it from that file and asks a model anew for later days whose replies an earlier run's intact file holds. (3) --anew switches off every check for every arm. (4) A model's episode that ended ok is played again without a word (D-0459). (5) A call log that is gone and that the note does not mention is passed over. No official run has been made.

## Options considered

for each: refuse the run; play from the file that is there; leave it to the analysis and the auditor, as now

## Decision

(1) Such a run counts as an attempt: refused without a note, and with one the days on record are played from file. Ended ok and without its record: refused. A run that ended with none of these files stays no attempt. (2) For the days from <day> on the latest earlier run, not stale, that has them takes the lost file's place, as 10.4 says of a lost file; if the two files differ on a day that both have, the run is refused. (3) --anew is refused in an official run of an arm that calls a model, and result.json says when it was used. (4) A model's episode whose latest attempt ended ok and is neither stale nor set aside is refused; this changes the sentence of D-0459 on attempts that ended ok, for the arms that call a model alone. If llm-engineer finds a run that the protocol allows and this blocks, it says so and stops. (5) Refused where the cited run's own files show that a call was made or a day was played; what no program can see stays with the auditor's check of the note. Also: from_file says how many days with an answer on file were not played from it; the call log and the files of the days are flushed to the drive itself on a Mac, with the cost measured once. T3.7f's code reads (1) and (2) in the same way. protocol-author's next amendment puts 7.1's sentence right; until it is in force the runner is stricter than the text and never looser. No official run of an arm that calls a model starts before T4.2e is closed.

## Why

Each of the five gives a second draw only to arms whose answers do not repeat, so only to the prompted models, and a refusal costs nothing: a note or a decision can be filed before the next start. 10.4 says that no day with a reply is asked again. 10.8 leaves out every arm that calls a model.

## How we would know it was wrong

a run that the protocol allows is refused and no note or decision can open it, or a reviewer finds a further way to ask a model again for a day with a reply on file
