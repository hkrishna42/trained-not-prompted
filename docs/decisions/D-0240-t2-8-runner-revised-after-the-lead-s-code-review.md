# D-0240: T2.8 runner, revised after the lead's code review: episodes written one at a time; protocol 5.1 v1.6.5's fields; reference arms' reports and hindsight's bound kept; ppo's counts from T3.4's input_counts; the static check reads every experiments/ module an arm loads

- Date: 2026-12-24T22:57:13Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T2.8
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0164

## Context

Lead's code review of the runner at a2e8883 (scratch merge with main 79c8a08), reproduced on this branch with the lead's scratch scripts: (1) a run failing part-way kept nothing, since every episode was held in memory to the end; (2) the summary lacked protocol 5.1 v1.6.5's clip_input_days, clip_input_days_by_field and order_qmax_setdowns, its input_days assumed one flat input row a day although T3.4's arm has (SKUs, inputs) a day (63 held days counted where 0 is right), and it kept neither hindsight's proven bound (protocol 4.5, D-0200) nor the oracles' act.report() (T3.3); (3) the static check read only the arm's own file, so a helper module that reaches the simulator through gc.get_objects played unchallenged; (4) two episodes with one world_id and seed overwrote one trajectory file. Protocol 5.1's table names no field for the reports or the bound.

## Options considered

(1) write at the end, or each episode (trajectory, then its line, flushed) before the next. (2) keep a runner-side count over a flat feature row, or call T3.4's tested experiments.ppo.train.input_counts on (T, N, d) days; for the reports, fold hindsight's bound into profit, or keep profit as the played J and add fields. (3) check only the arm file, check every loaded module, or check the experiments/ modules the arm's import adds and again after the episode. (4) overwrite, or refuse with exclusive create.

## Decision

(1) each episode is on disk before the next starts; episodes.jsonl and each trajectory are opened with exclusive create; result.json is written only at the end, so a run without it is incomplete. (2) Fields are protocol 5.1's names exactly, plus two named extensions: reference_report (act.report() of oracle, oracle-list and hindsight, numpy made plain; null for every other arm) and hindsight_bound (hindsight's report()['bound'], the value protocol 4.5 reports; null otherwise); profit stays the played J with env_spec 14.3's identities, and the runner asserts hindsight's bound is not below its own played profit. clip_input_days, clip_input_days_by_field, held_input_days and untrained_input_days are null except for ppo and ppo-ref; order_qmax_setdowns is null (the language-model arms' runner writes it, D-0178). For ppo and ppo-ref the interface is: act.checkpoint (the evaluated checkpoint as experiments/ppo/train.py builds it) and act.train_seed; the runner computes experiments.ppo.train.features(obs) on each of the T observations before the arm acts and writes train.input_counts(np.stack(days), act.checkpoint) and train_seed. The runner's own input_days and the features/input_sets half of D-0164's interface are deleted. (3) load_arm runs the static check on the arm file, then on every module under experiments/ that importing the arm adds to sys.modules (and experiments.ppo.train for the trained arms); the arm is loaded before the simulator exists; after the episode every module under experiments/ that make() or act() imported is checked and a failure refuses the episode. (4) exclusive create: a second episode with the same world_id and seed fails the run.

## Why

(1) A failed run then keeps every finished episode for inspection and is still recognisable by the missing result.json. (2) T3.4's input_counts is already tested against T3.4's layout, so one implementation of the four counts exists; reading features from the same train.py keeps the raw inputs and the checkpoint's column names from one source. Keeping profit as the played J preserves the identities for every arm, while the bound sits beside it under a name that cannot be mistaken for a profit; protocol 5.1's table should list the two extensions (for protocol-author). (3) The reference arms and ppo are thin files over helper modules, so a file-only check saw almost none of their code; taking only the modules the import adds avoids flagging code loaded before (tests, the runner). (4) A silent overwrite loses an episode's audit record.

## How we would know it was wrong

T3.4's arm cannot expose act.checkpoint and act.train_seed, or its counts need inputs other than train.features(obs) on the unheld observation; T3.3's analysis or T3.7a needs hindsight's bound under another name, or protocol-author names the two fields differently in 5.1; a reference arm or ppo helper outside experiments/ escapes the check; or a run directory is legitimately written twice (a retry reusing a run folder) and exclusive create refuses it.
