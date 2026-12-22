Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-22T03:30:02Z | session S-0001 | phase 0 (working towards G0: Harness ready) ==
Tasks: 5/70 done. Ledger: 87 events.
In flight:
  T0.1 [blocked] lead: Verify the bootstrap Hari did by hand -- BLOCKED: Acceptance needs a private git remote; none exists. Hari accepted the H9 default (Q-009 answered, D-
Ready to start (dependencies met):
  none
Last handover (2026-12-22T03:30:02Z by lead):
  Hari answered four open sub-choices in chat (2026-12-21); recorded as D-0015 (H2: prompted arms through OpenRouter, key from OPENROUTER_API_KEY, openrouter/free never used, llm-engineer must verify provider pinning and per-call logging), D-0016 (H4: Apache-2.0, files added before G7; lead picked because Hari said either works), D-0017 (H5: employer restriction cleared on Hari's word; affiliation still open), D-0018 (H10: new dedicated GCS bucket in project charged-thought-483401-j6; never ComplyChip's compliance-test-v1, which holds customer documents under SOC 2/GDPR, nor its service-account key). Each supersedes D-0006/8/9/14. Checked: OPENROUTER_API_KEY not set in the agents' shell; gclou
  NEXT: Still waiting for Hari to push main to a private remote (T0.1). Then follow the earlier handover's steps to G0 and T1.1-T1.4. Put D-0015 into the T4.1/T4.3 briefs and D-0018 into the T3.4 brief (bucket created only with Hari's go-ahead).
  RISKS: OPENROUTER_API_KEY must be exported before T4.3. D-0018 puts research assets in ComplyChip's audited project and billing; Hari may prefer V1 or a separate project. D-0017 rests on Hari's 'should be good'. Affiliation line open. Q-011..Q-013 unanswered.
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-013 Harness gap from the T0.2 audit (finding 4, docs/reviews/task-T0.2__integrity-auditor__r1.md): policy.json gives the lead no write_scope, so the guard lets the 
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
