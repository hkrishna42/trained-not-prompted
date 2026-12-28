# D-0488: T4.3b round 1: which hosts and which token counts stand behind the costs on docs/ops/model_choice.md

- Date: 2026-12-28T16:14:11Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.3b
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0478

## Context

The integrity-auditor (r1, blocking) found that Ornn's own terms restrict recording and publishing outputs, and that its privacy policy keeps prompts. D-0478 took hosts on OpenRouter's word alone. OpenRouter's terms (5.1, 5.8) leave the host's text in force and the reading of it to the user. The same review showed that an answer without thinking is about 1,000 tokens by our files and up to 2,000 more with full notes (protocol 9.3), so the case of 1,000 output tokens was wrong.

## Options considered

Hosts: (a) keep Ornn and add a warning; (b) take only hosts whose own terms I could read and that hold nothing against recording, publishing or measuring outputs; (c) only hosts audited under Verified ZDR. Tokens: (a) 1,000, 3,000, 10,000; (b) 3,000, 5,000, 10,000 out and one case with 27,780 in.

## Decision

Hosts (b), the lead's ruling: a suitable host keeps no prompts by OpenRouter's list and by its own text, has terms that I could read with nothing against recording, publishing or measuring outputs, takes our settings, and names the maker's number format or a finer one where the maker's is known; the cheapest at 25,000 in and 3,000 out. Read as clear: Modal, Baseten, Wafer, DeepInfra. Not used: Ornn, Fireworks, Together, Inference.net, Doubleword, Parasail (each has a clause on publishing, benchmarking or performance data), Prima Labs (automated access needs its consent; one row, marked), Morph and KT (terms not readable). Ornn stands on the page only as a cheaper way if it agrees in writing. Tokens (b), with 20,000 in and 20,000 out for every policy-as-code iteration, so that one output limit belongs to each choice. The page proposes A MiniMax M4 at Modal, B GLM-5.4 at Wafer or Baseten; Hari decides.

## Why

A paper whose outputs its host forbids to publish is a risk that no price outweighs, and only the host's own text or its owner can settle it. (c) would leave one host outside the big clouds, and the public lists do not show who holds that status. 3,000 is the answer with full notes and next to no thinking, so it is the floor for a model that cannot stop thinking and not a middle case.

## How we would know it was wrong

a clear host changes its terms, or a lawyer or the host reads them otherwise; or T4.3 measures counts outside 3,000 to 10,000 out or above 27,780 in
