# D-0265: T4.2a: an official run of llm-X takes only configs/llm/llm-X.json, and only while the freeze arm:llm-X is intact and names that file, the prompt it names and the code that makes the messages and the calls

- Date: 2026-12-25T02:24:59Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

integrity-auditor T4.2a r1, second major and questions 2 and 3. The model, served names, parameters and prompt all come from --config. The harness checks that arm:llm-A's frozen paths are unchanged, not that the --config given is among them, and prompts/ is outside code_paths. A committed configuration naming another model would have run officially as llm-A, with 0 mismatches, since the served names come from the same file. Eight new test cases showed the runner accepting such runs.

## Options considered

(a) a fixed place per label, checked by the runner; (b) the runner asks the harness which paths the freeze names; (c) both; (d) the comparison in the analysis or the audit, after the run; (e) hashes of configuration and prompt in every episode record; (f) a harness change

## Decision

(c). Before any call, an official run of llm-X is refused unless: --config is configs/llm/llm-X.json; ./h freeze verify shows arm:llm-X intact; the freeze's paths name that file, the prompt file it names and the runner's MODEL_CODE; and the run starts from the main checkout, whose files are the ones the harness checks (Q-025). The runner asks after it has read both files, so an edit since the harness's own check shows. Files are named one by one, not by their folder. THE FREEZE, for T4.4: ./h freeze add arm:llm-A --actor lead --paths configs/llm/llm-A.json <the prompt file> experiments/arms/llm.py experiments/evaluate.py experiments/llm_client.py src/storegym/text.py. Each label gets its own prompt file (prompts/llm-A.md and so on, copies of prompts/llm.md at attempt 0), since 9.5 tunes 8 attempts per model and a shared file frozen for llm-A would stop llm-B's tuning.

## Why

(a) alone passes when the freeze forgot the file; (b) alone passes when one freeze names a folder that holds two labels' files. (d) finds a swap after the money is spent. (e) is not needed: a record's run_id leads to the ledger's config_sha, which the harness signs before the run starts, and to prompt_file_sha256 and llm_config in result.json; new fields would add nulls to every other arm's record and would be the runner's own word. text.py is also under the sim freeze, and is named again so that the arm's freeze shows all that shapes a message. FOR T3.7a, on each label's official runs: one config_sha and one prompt_file_sha256, equal to the frozen files'; the ledger's arm equals the record's arm; llm.mock is false. The second is needed because ./h run exec does not pass its --arm to the command, so a run filed as llm-A could play llm-B, though only with llm-B's own frozen files. CONSEQUENCE: evaluate.py and llm_client.py are frozen with the first model arm, so T4.5's and T4.6's changes to them must be merged before that, or the freeze is lifted by decision and the runs made under it are stale. NOT COVERED: a command that is not the runner, which the ledger's cmd shows; and an edit to the code after the check and before the episode's process imports it.

## How we would know it was wrong

an official run of a model arm has a config_sha or prompt hash that is not the frozen file's; or a change to the output of ./h freeze verify makes the runner refuse a correct run (it fails closed); or T4.5's practice arm needs a frozen file per episode that this list does not hold
