# D-0250: T4.2 r1: the runner reads the configuration and the prompt file once and hands both to every episode's process. Otherwise D-0246 stands

- Date: 2026-12-25T00:07:10Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0246

## Context

prof-rl r1, third major. The runner hashed the prompt file once, at the start, but each episode's process read the prompt file and the configuration again. An edit between two episodes changed what was played while result.json kept the old hash. A new test showed it: episode 2 played the edited file.

## Options considered

(a) read both once and pass them on; (b) read them in every episode and refuse one whose hash differs

## Decision

(a). The runner's process reads both files before it makes the client, records them in result.json (llm_config, with the prompt's whole text as prompt_text, and prompt_file_sha256 of the same bytes) and sends them to each episode's process as its first input line. That process reads neither file. The rest of D-0246 stands: settings in one JSON file named by ./h run exec --config, a required --cap-usd, no world but a small configuration without event names. The cap's lower bound is in D-0248.

## Why

What is recorded is what is played by construction, with nothing to compare. (b) would end a long paid run because of an edit that need not touch it. Protocol 4.7's 'loaded afresh' holds: every process gets the frozen bytes anew and passes nothing on. The recorded text also covers an uncommitted prompt, which the harness does not mark dirty. NOT COVERED: the code itself. Each episode's process still imports experiments/ from disk, as for every arm, so an edit to the arm's code during a run is not seen here.

## How we would know it was wrong

a system message in some call log is not prompt_text plus the rules text of the installed storegym; or T4.5 adds a file per episode that this does not carry
