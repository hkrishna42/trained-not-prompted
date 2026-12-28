# D-0328: The static check refuses whole modules through which an arm could start or read another process, in place of D-0321's list of calls (T2.9b, X1.13)

- Date: 2026-12-28T01:30:47Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9b
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0321

## Context

An arm's own process keeps back only what the arm would be given (env_spec 14.5). In a scratch trial of test-engineer's on a made-up store, an arm that started ps read the world's path and the evaluation seed in the runner's own command, two processes up, and the harness's variables in its parent's environment. D-0321 therefore put subprocess, multiprocessing and certain calls of os on the static check's list. That list still lets through an alias of os, getattr(os, "fork"), pty, posix and asyncio's subprocesses. In round 2 of T2.9b prof-rl (event 3086) and the integrity-auditor (event 3087) both asked for whole modules, each with a list of names. The lead joined the two lists (J10, 28 December).

## Options considered

(a) D-0321's list as it stands. (b) prof-rl's list: os, posix, pty, subprocess, _posixsubprocess, multiprocessing, ProcessPoolExecutor, asyncio, psutil, importlib and __import__. (c) The integrity-auditor's list, which also has nt, pwd, signal and socket, and has no _posixsubprocess, ProcessPoolExecutor or psutil. (d) Both lists together.

## Decision

(d), as the lead joined them. Beside ctypes the list also holds os, posix, nt, pty, pwd, subprocess, _posixsubprocess, multiprocessing, ProcessPoolExecutor, signal, socket, asyncio, psutil, importlib and __import__, each matched as a whole word like every other name, so that an import in any form is refused. D-0321's patterns for the calls of os, for "from os import" and for "os as" go. The list does not claim to be complete. Test arms that use one of the names are played with the check off, so that the tests of env_spec 16, item 14, still show what the process keeps back. The integrity-auditor's reading of each arm's source stays.

## Why

A list of calls can be got round, and whole words follow the rule that 14.5 already has, with no special case. No arm needs one of the names: the runner makes a language-model arm's calls and hands every arm its files, and paths go through pathlib. I searched for the fifteen names, comments and strings included, in the files of experiments/arms, every module under experiments/ that they load (refmodel.py among them) and experiments/ppo/train.py, 13 files on main (52feb18) and 13 on T3.1's branch (c065f84): none has one. experiments/llm_client.py has os and socket. Only the runner's own process loads it, and loading llm-A through the evaluator adds no module of experiments/, so the check does not read it for a language-model arm.

## How we would know it was wrong

An arm that the protocol allows needs one of the names; the red team or the integrity-auditor finds a way to another process that the list lets through; or the record of pac's files (protocol 9.8) shows files refused for a word in a comment, such as signal, and not for what they do. Then the list changes again, by decision and with a test.
