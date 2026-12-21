---
name: lab-wrapup
description: End-of-session routine with handover note, integrity check, tracker refresh, commit and push. Use before stopping work, or when Hari types /lab-wrapup.
---

# Wrapping up a session

1. `./h check`. If anything fails, fix it or say so in the handover. Do not leave a failure unmentioned.
2. Any decision made but not yet recorded? Record it now (`./h decision add`).
3. Any vast.ai machine still up? `bash tools/vast.sh status`. Bring it down unless a registered job
   needs it and a note says so.
4. Write the handover for someone who has never seen this session:

```
./h handover --actor lead \
  --summary "What changed. What was verified and how (run IDs, test counts). What is in flight and who has it." \
  --next "The exact first action for the next session, as a command if possible." \
  --risks "Doubts, open review points, anything that looked odd, anything waiting on Hari."
```

5. `./h render`, then `git add -A && git commit -m "lab: <what this session did>" && git push`.
6. Tell Hari in two or three sentences: what moved, what is blocked, what he needs to decide.
   Point him to `harness/status.html`.
