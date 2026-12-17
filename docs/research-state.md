# Research checkpoint

Date: 2026-12-17. Baseline reviewed: `af03d3f22927a8c284c447a71d1cc78fd3116be2`.

## Observations and limits

- Existing ACPI_EC_FINDINGS.md records an awake EC dispatch trace and a failed internal power-button wake during s2idle followed by RTC recovery. Absence of the expected AML trace does not distinguish absent EC signaling, GPE masking, IRQ delivery, deferred handling, or tracing limitations.
- Keep deep/S3 resume failure separate from s2idle power-button wake failure. Low Power S0 Idle capability does not establish actual S0ix residency.
- Original evidence is unchanged. No new hardware result or root cause is claimed.

## Lab milestone L01: synthetic AML dispatch

Status: blocked on runtime dependencies. Local environment inspection found no iasl, acpiexec, qemu-system-x86_64, Docker, or /dev/kvm. Package-index update attempt timed out. No AML experiment executed.

Acceptance criteria:
1. Provision ACPICA tools (iasl and acpiexec), record exact versions and OS. Use a disposable workspace, never override host ACPI tables.
2. Write an original synthetic ASL table with a PNP0C0C device and a dispatch method accepting an integer event. Define an observable notification counter or interpreter notification output. Event 0x18 should generate exactly one 0x80 notification; an unrelated event must not generate that notification. Label this a model, not extracted ASUS firmware.
3. Compile with iasl, run both cases in acpiexec, assert outcomes and preserve complete stdout/stderr and exit codes. Add a negative control that fails when the expected mapping is deliberately changed.
4. Run the same tests in CI on a temporary branch, record dependency versions, and merge only after successful verification. Use bounded execution and no host suspend or privileged operations.
5. Next milestone: QEMU Q35/OVMF guest with controlled ACPI event injection. Separate interpreter behavior from guest IRQ/GPE delivery and physical platform wake behavior. TCG may be used without KVM, but cannot validate ASUS EC hardware or S0ix residency.

## Resume queue

- L01: provision ACPICA, implement and verify synthetic dispatch test.
- L02: CI and reproducible dependency manifest; retain test artifacts.
- H01: identify internal keyboard transport and collect read-only wake configuration on the real device with user cooperation (see NEXT_STEPS.md).
- H02: design paired RTC-only and power-button-plus-RTC experiments with GPE/IRQ counters and trace coverage controls. Do not claim RTC recovery is guaranteed.
- Review Linux ACPI EC, button, sleep and suspend paths at the exact tested kernel revisions before attributing failure to firmware.

## Reference entry points (pending source review)

- https://github.com/acpica/acpica
- https://github.com/qemu/qemu
- https://github.com/tianocore/edk2
- https://github.com/torvalds/linux/tree/master/drivers/acpi
- https://docs.kernel.org/admin-guide/pm/sleep-states.html

Completion requires physical validation; synthetic success alone is not a fix. Next cycle must read current HEAD and this checkpoint before continuing.
