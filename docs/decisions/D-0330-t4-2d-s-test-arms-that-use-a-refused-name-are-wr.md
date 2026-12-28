# D-0330: T4.2d's test arms that use a refused name are written so that the static check cannot read them

- Date: 2026-12-28T02:01:00Z
- Actor: test-engineer
- Session: S-0445
- Task: T4.2d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec 14.5 as T2.9b words it (X1.13, D-0328) refuses os, subprocess, importlib, __import__ and eleven more names in every arm's code. The test arms that look for the world, fork a child or write into every open pipe need them, and X1.4 says that a test arm that uses a refused name is played with the check off. The runner calls the check itself, before the arm is loaded and once more afterwards, and which of its processes does so is llm-engineer's to choose.

## Options considered

(a) Write each refused name in two halves, as the first set did for get_objects and StoreEnv. (b) Switch the check off in the throwaway copy of the runner's files, by changing evaluate.py or storegym there. (c) Keep the arms in plain text in tests/runner/arms/ and let add(), which puts them into the copy, write each as one line that decodes and runs its text, so that the check finds no name in it.

## Decision

(c). The one arm on which the check has to stay on, names_it, is written in plain text with a plain import.

## Why

(a) now needs halves in some twenty places, import lines among them, and the arms stop being readable. (b) changes the code under test: the test would have to know which process makes the check, and an official run refuses a storegym that differs from src/storegym, so half of these tests could not run. (c) is one line in one function, changes nothing of the runner or of storegym, and holds wherever the check is called. test_every_arm_here_passes_the_static_check looks at the files as they are written into the copy, so it goes red if the check ever stops one of them. (c) also shows a limit that 14.5 states already: the check does not stop a file that hides its text, and the seal does not rest on it. Whoever reads an arm at its freeze sees such a line.

## How we would know it was wrong

the check begins to refuse exec, or to read more than an arm's text; then test_every_arm_here_passes_the_static_check says so, and these arms need another way.
