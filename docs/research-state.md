# Research checkpoint — 2026-12-17

Original baseline: af03d3f22927a8c284c447a71d1cc78fd3116be2. Preserve original evidence. No physical root cause established. Separate deep/S3 failure from s2idle internal button failure.

## Verified cloud experiments
- EXP001 synthetic AML: PR #2 merged, run 50122152778 passed positive, unrelated and mutation controls.
- EXP002 Q35 QMP: PR #3 merged, run 50122503264 passed command acceptance, not guest delivery.
- EXP003/004 guest boot and awake KEY_POWER press/release: PR #4 merged, run 50124153562 passed.
- EXP005/006 abstract Python EC/GPE model: PR #5 merged, run 50125330202 four tests passed. Actual QEMU EC/SCI integration remains open.
- EXP007 preliminary RTC s2idle: PR #6 open, run 50126214391 failed to observe resume within 100 seconds. RTC armed and kernel suspend entry observed; console suspended. Not proof of missing IRQ or ASUS defect.
- Current diagnostic matrix head 24b3541c7316dda9052e28a80501edd052ecdefb, run 50127952002 pending at checkpoint: awake IRQ snapshots, HPET on/off, no_console_suspend.

## Resume queue
Read current main and PR #6 head first. Inspect matrix raw logs and artifacts, compare RTC IRQ counts, preserve failures. Add RTC-disabled and power-button-plus-fallback controls and repeat. Actual QEMU EC/GPE delivery remains open; do not substitute abstract model results. Review exact Linux/QEMU source versions. Physical keyboard transport and paired wake traces require user cooperation. Never suspend CI host or modify physical firmware. Merge only verified changes.

Earlier local dependency availability claims were not independently verified here; cloud CI evidence supersedes them. No physical fix or S0ix residency claim.

## Latest handoff
Run 50127952002: awake IRQ8 3 -> 622; HPET on/off both timed out. Run 50129204306: armed awake IRQ8 1 -> 622, unarmed 1 -> 1; both HPET variants again timed out. These are virtual guest observations, not ASUS root cause. PR #6 head 07496c29d8639ec99f3f1e983867df3dbc3ae0e7 adds QMP powerdown after suspend entry; run 50130581619 pending. Check actual raw logs and distinguish QMP acceptance, wake source and resume. RTC fallback attribution still unverified. Prioritize negative suspend control, source review and physical evidence; avoid repeatedly rerunning unchanged failing cases. Reconcile main before merging PR #6.

## 2026-12-19 checkpoint
Supersedes pending status above. Main evidence ledger commit d86bc49277edb88ab794a4126fba2f0008825450. Run 50130581619 failed overall; QMP button case returned from s2idle while RTC-only cases did not. See cumulative ledger for exact markers and limitations. PR #6 stays draft. Next implement independent no-alarm suspend controls and explicit phase/wake-source instrumentation with tests; do not claim ASUS reproduction. Physical validation and actual EC/SCI integration remain open. Completion requires physical causal evidence and repeatable validated fix.
