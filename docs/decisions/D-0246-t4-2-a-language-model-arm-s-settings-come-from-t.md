# D-0246: T4.2: a language-model arm's settings come from the run's --config (JSON); the cap is a required --cap-usd argument that the operator works out from ./h budget show and ./h run list; a world that is not a small configuration is refused without event names

- Date: 2026-12-24T23:37:28Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Model IDs and providers are Hari's to name. D-0207 bounds cap_usd by the lab's remaining API budget less the caps of language-model runs in flight; the client's cap is per run. D-0143 has the wrapper print event names from one list, fixed for every world, which T2.6 has yet to write; without it the text shows E1, E2.

## Options considered

Cap: (a) a required argument; (b) read the harness ledger from the runner; (c) a value in the configuration. Settings: (d) one JSON file named by ./h run exec --config; (e) command-line arguments. Event names: (f) null allowed anywhere; (g) null allowed on family small only

## Decision

(a), (d), (g). The file holds model, provider, served, prices, max_tokens, params, prompt and event_names, each required; the runner copies it into result.json as llm_config. configs/llm/scripted.json is the double's, and no file for a real model exists yet. --cap-usd missing for llm-A, llm-B or llm-C stops the run before any call.

## Why

The wrapper hashes --config, so the exact model, parameters and prices are on the run's record. A frozen file cannot hold (c), a cap that depends on what else is running. (b) would tie experiment code to the ledger's format for one subtraction. (g): silent codes in a real store's text would weaken the prompted arm, which is the comparison's risk in H1.

## How we would know it was wrong

the caps of language-model runs in flight are found to add up to more than ./h budget show leaves; or T2.6 records the event names where a configuration cannot carry them
