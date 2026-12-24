# D-0179: T2.7: the wrapper counts tokens as the larger of cl100k_base's pre-tokenizer pieces and UTF-8 bytes / 4 rounded up, in the standard library: one count for every model, no download, no API call, pinned by the simulator's own source

- Date: 2026-12-24T05:34:48Z
- Actor: sim-engineer
- Session: S-0001
- Task: T2.7
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec 14.2 asks T2.7 to report tokens per simulated day, and protocol 9.3 caps the notes at 2,000 tokens as the wrapper counts them, the same for every model. No tokenizer is in pyproject.toml or uv.lock. The models are named by Hari at G1 and served through OpenRouter (9.1), so they are not known, and they need not share a tokenizer. tiktoken 0.14.0 is in this machine's uv cache only as a cp311 wheel, not for this project's Python 3.12, and its encoding files are fetched from OpenAI's blob store on first use. The task makes no model call and spends no API budget.

## Options considered

(a) tiktoken, cl100k_base or o200k_base, pinned by version and the encoding file's sha256: needs a PyPI download and the encoding file, or a vendored 1.7 to 3.6 MB third-party file whose redistribution in the open-source simulator would be a licence question for Hari, and is the tokenizer of none of the named models unless Hari names an OpenAI one; (b) a named model's Hugging Face tokenizer.json: no model is named, and it needs a download; (c) UTF-8 bytes / 4 alone: on the rendered observation, where one-digit numbers and spaces alternate, it counts about half of what a BPE tokenizer does, which misleads 9.3's context-window check; (d) cl100k_base's pre-tokenizer pieces alone: a run of letters with no space counts once, so notes could pass the 2,000 cap at any length; (e) the larger of (d) and (c).

## Decision

(e). storegym.text.count_tokens(text) = max(number of matches of cl100k_base's pre-tokenizer pattern, as tiktoken 0.14.0's tiktoken_ext/openai_public.py gives it, with the classes p{L} and p{N} written as A-Za-z and 0-9, under re.ASCII, and end-of-text as Z; ceil(UTF-8 bytes / 4)). Tokens per simulated day are this count of render(o_t) for each day an LLM call is made (o_0 to o_{T-1}), reported with the rules text and a full reply by a registered smoke run, scripts/text_tokens.py. The notes cap of 9.3 uses the same count. A model's own token counts come from its call log (T4.1), and cost from T4.3, never from this count.

## Why

It is the same for every model, which is what 9.3's cap needs. It is exact and reproducible from the module source, so the simulator's G2 freeze pins it; it needs no new dependency, no file from outside the repository and no network. On ASCII text the pattern splits exactly as cl100k_base's does, and tiktoken encodes each piece as at least one token, so wherever the piece count is the larger term (the numeric rendered observation) the count is a lower bound on cl100k_base's count of the same text. The bytes term stops a run of letters from counting as one token, so the notes cap cannot be passed by writing without spaces. (a) would give false precision for models that do not use it, at the cost of a download or a licence question.

## How we would know it was wrong

T4.3's call logs show a named model's input tokens for a day's message differ from this count by more than a factor of 1.5, so 9.3's context-window check misleads; or notes that pass the 2,000 cap hold more than 3,000 of a model's own tokens; or a reviewer shows an ASCII text that the pattern splits differently from cl100k_base's pre-tokenizer.
