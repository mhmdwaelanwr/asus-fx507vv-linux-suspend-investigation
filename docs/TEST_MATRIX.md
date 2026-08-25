# Controlled Test Matrix

This matrix records the major comparisons performed during the investigation. A failed test means the tested condition did not solve the original suspend/resume problem; it does not necessarily mean the component itself is defective.

| Area | Test | Result | Interpretation |
|---|---|---:|---|
| Sleep mode | `deep` on kernel 7.0.0-30 | ❌ | Entered suspend, resume failed |
| Sleep mode | `s2idle` + RTC wake | ✅ | `s2idle` resume path works |
| Wake source | `s2idle` + lid open | ✅ | Lid is a working wake source |
| Wake source | `s2idle` + external USB keyboard | ✅ | USB/xHCI wake path works |
| Wake source | `s2idle` + internal Power button | ❌ | Button does not wake system |
| Wake source | Internal laptop keyboard | ⚠️ | Not fully characterized yet |
| Kernel | 7.0.0-30 + problematic `deep` path | ❌ | Failure reproduced |
| Kernel | 7.0.0-29 + problematic `deep` path | ❌ | Failure reproduced |
| Kernel | 6.8.0-138 + problematic `deep` path | ❌ | Failure reproduced; temporary kernel later removed |
| GPU stack | NVIDIA server-open 595.71.05 | ❌ | Did not solve failure |
| GPU stack | NVIDIA proprietary 595.84 | ❌ for `deep` | Driver works normally, but deep failure remains |
| GPU isolation | PRIME Intel-only | ❌ | NVIDIA not sole cause |
| NVIDIA PM | NVIDIA systemd sleep services disabled temporarily | ❌ | Community workaround did not solve this machine |
| Wake routing | XHCI disabled temporarily | ❌ | No fix |
| Wake routing | XHCI + TXHC disabled temporarily | ❌ | No fix |
| BIOS | Optimized Defaults | ❌ | Did not fix suspend; also re-enabled Secure Boot |
| EC | ASUS-style 40-second EC reset | ❌ | No change to deep failure |
| Kernel PM | `pm_test=devices` | ✅ | Simulated stage returned |
| Kernel PM | `pm_test=platform` | ✅ | Simulated stage returned |
| Kernel PM | `pm_test=processors` | ✅ | Simulated stage returned |
| Kernel PM | `pm_test=core` | ✅ | Simulated stage returned |
| RTC | `deep` + RTC backup alarm | ❌ | RTC did not recover failing deep state |
| RTC | `s2idle` + RTC backup alarm | ✅ | RTC resumed system |
| ACPI trace | `_GPE._L02` while awake | ✅ observed | ASUS EC event path confirmed alive |
| ACPI trace | Power press during `s2idle` | ❌ expected `_L02` not observed | Points toward internal wake-routing/firmware path |

## High-confidence deductions

1. The problem is not limited to one tested kernel.
2. NVIDIA is not the sole root cause because Intel-only testing did not remove the problematic behavior.
3. `s2idle` itself is functional because RTC, lid, and USB keyboard wake all succeed.
4. `deep`/S3 is the unreliable suspend path on this tested configuration.
5. The internal Power-button failure is separate from the general ability to resume from `s2idle`.
6. AML tracing narrows the Power-button problem to a point before the expected ASUS EC/GPE handler becomes observable during `s2idle`.

## Important non-conclusions

The investigation does **not** prove:

- a specific defective EC firmware instruction;
- that NVIDIA has no interaction with power management at all;
- that every FX507VV unit behaves identically;
- that the internal keyboard uses exactly the same failing route as the Power button.

Those require additional controlled testing.
