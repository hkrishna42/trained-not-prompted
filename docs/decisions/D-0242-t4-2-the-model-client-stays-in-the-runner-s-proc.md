# D-0242: T4.2: the model client stays in the runner's process; the language-model arm, in the episode's process, asks for each day's call over that process's stdin and stdout, and gets no run folder and no API key

- Date: 2026-12-24T23:37:22Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.7: each episode is a new process, no file, cache or connection passes between episodes, and the arm's process may write only to a temporary directory. The runner therefore removes HARNESS_RUN_DIR from it. The client (D-0227, D-0207) refuses to run without HARNESS_RUN_DIR, writes llm_calls.jsonl there and reads the run's earlier lines for its spend. The log must be in the run folder even if the run is killed.

## Options considered

(a) give a language-model arm's process HARNESS_RUN_DIR; (b) give it a temporary run folder and copy the log afterwards, with the cap left over passed in; (c) keep the client in the runner's process and relay each call over a pipe

## Decision

(c). experiments/evaluate.py: play() gives the arm call(messages, read); the episode's process writes one JSON line per call, the runner's client makes it, asks back for the parse of an ok reply so that the parser's outcome is in the call's own log line (D-0192), and returns only 9.4's counted_as. Each call is labelled with world_id, seed and day. The arm (experiments/arms/llm.py, one file for llm-A, llm-B and llm-C) imports storegym.text only, so 14.5's static check reads all of its experiments/ code. HARNESS_RUN_DIR and OPENROUTER_API_KEY are removed from every episode's process. The runner fills api_calls (attempts), input_tokens and output_tokens (as reported, 0 where an attempt reports none) and cost_usd (the sum of charged_usd) from the episode's own lines of the log.

## Why

(a) breaks 4.7 to the letter: the process of episode 2 could read episode 1's prompts, replies and notes, and it writes outside its temporary directory. (b) loses the log, and with it the record of money spent, if the run is killed, and splits one run's spend. Under (c) the only thing that crosses episodes is the run's spend, which can only stop the run. It also keeps the key out of any process that holds model-written text, which T4.6 will need. Other arms are untouched: naive, random and basestock wrote byte-identical episodes.jsonl and result.json under the runner of 4ecc8b3 and this one, dev and official kinds (scratch check).

## How we would know it was wrong

an episode's prompts or record differ between a run where it is played second and one where it is played alone (test_nothing_passes_from_one_episode_to_the_next); or a pipe between the two processes blocks with no call in progress; or T4.5 or T4.6 needs a call that this relay cannot carry
