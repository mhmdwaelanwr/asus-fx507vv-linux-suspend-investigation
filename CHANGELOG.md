# Changelog

All notable investigation milestones are documented here.

## 2026-08-26 — Evidence packaging and workaround documentation

### Added

- Dedicated `docs/WORKAROUND.md` with the exact `s2idle` configuration, verification steps, temporary test procedure, limitations, and rollback instructions.
- `logs/deep-suspend-failure.txt` with preserved failed-`deep` excerpts.
- `logs/s2idle-rtc-wake.txt` with preserved successful RTC-backed `s2idle` wake excerpts.
- `logs/pm-trace.txt` documenting the `pm_trace` hash result and why it was not treated as root cause.
- `logs/aml-trace-power-button.txt` documenting AML tracer verification and the controlled internal Power-button test.
- `acpi/README.md` with focused FADT/DSDT/EC extracts used by the investigation.
- `BUG_REPORT.md`, an upstream-ready report draft with reproduction steps and maintainer questions.

### Changed

- Expanded `README.md` with quick links, a dedicated evidence section, and direct links to the workaround and upstream report draft.

## 2026-08-26 — Initial public documentation

### Added

- Repository overview and current practical workaround.
- Full suspend/resume investigation log.
- Controlled test matrix covering kernels, GPU configurations, wake sources, and ACPI tests.
- ACPI / Embedded Controller findings.
- Final known-good system state.
- Prioritized next-step plan for future investigation.
- Reproduction issue template and contribution guidance.

### Current conclusion

- `deep` / S3 remains unreliable on the tested FX507VV configuration.
- `s2idle` resumes successfully.
- RTC wake works.
- Lid-open wake works.
- External USB keyboard wake works.
- Internal Power-button wake does not work.
- Internal laptop keyboard wake remains to be fully characterized.
- AML tracing points toward a firmware / EC / ACPI wake-routing issue for the internal Power-button path.

### Cleanup completed

- Temporary kernel `6.8.0-138` removed.
- Temporary `acpica-tools` removed.
- Stale NVIDIA `595-server` firmware removed.
- Temporary persistent journal removed.
- ACPI/PM debug tracing returned to disabled state.

## Future entries

Future experiments should be added here with:

```text
Date
Kernel
BIOS / EC version
NVIDIA version
Exact variable changed
Expected behavior
Observed behavior
Rollback status
```
