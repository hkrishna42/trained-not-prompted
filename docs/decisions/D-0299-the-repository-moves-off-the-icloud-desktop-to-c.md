# D-0299: The repository moves off the iCloud Desktop to ~/code/retail-sim (Q-027, option a)

- Date: 2026-12-27T18:52:54Z
- Actor: lead
- Session: S-0445
- Task: n/a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

iCloud syncs the Desktop, where the repository sat (Q-027). It had put 27 numbered duplicates into .git, four of them branch pointers, and more into the virtual environments. It had set the hidden flag on 123,720 files, and it had offloaded at least one git file, so git fetch and git log --all failed. Hari said yes to Q-027 in chat on 2026-12-27. No run was active and no agent was working.

## Options considered

(a) move the whole folder with one rename on the same disk and leave a link at the old path; (b) copy it, check the copy, and keep the old folder on the Desktop; (c) clone it from GitHub into the new place; (d) stay, and keep only .venv and data out of the sync

## Decision

(a). On 2026-12-27 at about 18:50 UTC /Users/hari/Desktop/retail-sim became /Users/hari/code/retail-sim by one os.rename. A symbolic link at the old path points to the new one, so commands and agents that still name the old path reach the same files.

## Why

(b) leaves two ledgers that both take entries, and terminals already open would keep writing to the old one. (c) loses what git ignores: the M5 files, the run files kept out of git and the agents' worktrees. (d) leaves .git and the ledger on iCloud, which is where the damage was. A rename changes no file and can be undone by another rename. Checked before and after: 113,629 files with the same inode and size, except the two git files that record the push made meanwhile; 30,390 files outside .git and the virtual environments have the same SHA-256 as a copy taken before the move; ./h check --deep 16 PASS; ./h data verify passes; git fetch, git log --all and git fsck work.

## How we would know it was wrong

a folder named retail-sim comes back on the Desktop beside the link; numbered duplicates or hidden flags appear under ~/code/retail-sim; ./h check --deep or ./h data verify fails; or a run records the old path where the new one belongs
