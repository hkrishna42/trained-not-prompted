# D-0321: The static check also refuses what starts or reads another process, and how the calls of os are matched (T2.9b, X1.13)

- Date: 2026-12-28T01:10:10Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

X1 gives every arm a process of its own (env_spec 14.5). test-engineer found its limit with a scratch runner built after X1, on a made-up store: an arm that starts ps read the world's path and the evaluation seed in the runner's own command, two processes up, and the harness's variables in its parent's environment. The static check lets subprocess through. The lead asked for two things in T2.9b's text: that it state the limit, and that the static check refuse, in the file of every arm, subprocess, multiprocessing, ctypes and os's system, popen, exec*, spawn*, fork* and posix_spawn*. ctypes is on the list already (D-0141). 14.5 says that the list changes only by decision, with a test, and that a name is matched as a whole word anywhere in the source, strings and comments included.

## Options considered

(a) State the limit only, and leave the rest to the integrity-auditor's reading of each arm's source (protocol 10.10, T3.6). (b) The lead's names, each matched as a whole word like every other name on the list. (c) The lead's names, with the calls of os matched after "os.", and with "from os import" and "os as" refused, which would hide such a call. (d) The module os refused whole, by today's rule for a match.

## Decision

(c). Beside ctypes the list also holds subprocess, multiprocessing, os.system, os.popen and every name that begins with os.exec, os.spawn, os.fork or os.posix_spawn. "from os import" and "os as" are refused with them. The text states the limit, and the integrity-auditor's reading of each arm's source stays.

## Why

(a) leaves open a door that one line of an arm's code goes through. (b) would refuse two files of ours: "system" is the role of a message in experiments/arms/llm.py, and "executed" in a docstring of experiments/ppo/train.py begins with exec. (d) is shorter and catches more, and no file of ours would fail it, but it is wider than what the lead asked for, so round 2 of T2.9b is asked about it. No arm needs a name on the list, since a language-model arm's calls go through the runner. I searched the files in experiments/arms on main (a60db06) and on T3.1's branch (c065f84), with every module under experiments/ that they load and experiments/ppo/train.py: 13 files each, and none uses one of the names or imports os.

## How we would know it was wrong

An arm's file that starts one of these passes the check in T2.9, T3.6 or T3.9; an arm that the protocol allows needs one of the names; or prof-rl or the integrity-auditor asks for (d), or for more names, in round 2 of T2.9b. Then the list changes again, by decision and with a test.
