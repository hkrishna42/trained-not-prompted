# D-0150: T2.1 fetches M5 with the Kaggle CLI pinned at kaggle==2.2.6 through uvx

- Date: 2026-12-24T03:18:41Z
- Actor: calibration-analyst
- Session: S-0001
- Task: T2.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.1 downloads M5 from Kaggle with Hari's account. The token sits at ~/.kaggle/access_token and must be found by the CLI itself. kaggle 2.2.5 (PyPI 2026-10-22) and 2.2.6 (PyPI 2026-12-21) both read that file through kagglesdk kaggle_env.get_access_token_from_env (source read, not run). In a fresh uvx environment 2.2.5 fails at import: kaggle/models/upload_file.py imports six, which 2.2.5 does not declare and python-dateutil 4.0.0 no longer pulls in (ModuleNotFoundError: No module named 'six').

## Options considered

(a) kaggle==2.2.5 plus an extra --with six; (b) kaggle==2.2.6, which no longer imports six; (c) an older 1.x CLI, which predates or partly supports access_token files

## Decision

(b) uvx --from kaggle==2.2.6 under Python 3.13.13. Resolved on 2026-12-23: kagglesdk 0.1.40, requests 2.34.2, urllib3 2.8.1, protobuf 7.37.1, certifi 2026.11.20, python-dateutil 4.0.0, tqdm 4.70.2. Transitive versions are not locked by uvx.

## Why

(b) is the publisher's own release with the import fixed. (a) patches around a packaging bug by hand. (c) risks not reading access_token at all. The CLI only transports the files: the registry hashes and the shape check, not the CLI, show what arrived.

## How we would know it was wrong

The 2.2.6 download does not authenticate from ~/.kaggle/access_token, or the downloaded files differ in name or byte size from the file list Kaggle itself returns for the competition.
