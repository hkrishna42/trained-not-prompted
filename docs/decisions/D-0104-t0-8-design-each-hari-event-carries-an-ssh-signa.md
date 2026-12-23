# D-0104: T0.8 design: each hari event carries an SSH signature over its hash, the key is pinned in the hashed body, check C15 verifies

- Date: 2026-12-23T18:54:06Z
- Actor: lead
- Session: S-0001
- Task: T0.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T0.8 (Q-018 answer c) needs hari events that only Hari's passphrase-protected SSH key can sign, verified by ./h check against a public key committed in the repository. Agents cannot edit harness files, so under D-0022 the lead prepared docs/review_responses/hari-t08-2026-12-23.sh (edit and check, signs nothing) with its diff in docs/review_responses/T0.8-harness.diff, and ran it only in a throwaway clone with a throwaway key: make test-harness (27 tests and the plan walk) and make test-harness-pinned passed. Hari chose Q-019 (b) in chat on 2026-12-23, so the guard is unchanged.

## Options considered

(1) ssh-keygen -Y sign over each hari event hash, the public key written into the hashed body, C15 verifying every hari event from the first signed one on. (2) The same with a fixed cutoff seq written into policy.json. (3) Keep the HMAC and the guard's text check alone, which Q-018 (c) rejected. (4) Let ssh-agent or the keychain hold the key, rejected because any process of Hari's user could then sign.

## Decision

(1). harness/hari.pub holds the public key and joins harness_paths, so C0 and the guard cover it. A hari event's data gets signer (the key) and the event gets sshsig, the signature over its hash. ssh-keygen runs with SSH_AUTH_SOCK and askpass removed and /dev/tty as stdin, so without a terminal a passphrase key does not open. The append refuses a signature that does not verify. C15 FAILs any hari event from the first signed one on whose signature does not verify against the key it names, or whose named key is not the one in harness/hari.pub.

## Why

With the key inside the hashed body, swapping harness/hari.pub or re-signing old events with another key fails C15 even when the chain is intact. The first-signed cutoff needs no constant and cannot be stripped without breaking C1. Known ceilings: one key and no rotation (rotation needs a new decision and harness change). The passphrase prompt holds the ledger lock while Hari types. The check is only as honest as the harness code that runs it, so the auditor reruns it from the approved commit. An agent with a terminal could start a hari prompt, so the prompt shows what it signs and says to type only for commands Hari typed himself. The encrypted private key is readable by any process of Hari's user, so the passphrase must be strong.

## How we would know it was wrong

A hari event Hari did not type passes C15, or Hari's own signing fails at his terminal, or C15 makes ./h noticeably slower as signed hari events accumulate.
