# EXP-005/006: Virtual EC and GPE/IRQ

Status: planned, not executed. Prerequisite: verified guest boot and ACPI input in EXP-003/004 (PR #4, run 50123520626).

## EXP-005
Inspect the exact QEMU version source for ACPI EC support and Q35 GPE/SCI plumbing. Choose a supported virtual device or implement an isolated synthetic EC model on a research branch. Define event queue, query acknowledgement, event 0x18 and unrelated event controls. Do not assume QEMU has an ASUS-compatible EC. Verify event consumption and no duplicate notifications.

## EXP-006
Trace synthetic event injection, GPE status/enable, SCI delivery, Linux ACPI handler and input event independently. Require positive control, disabled-GPE negative control, unrelated event and bounded timeouts. Record guest kernel config, QEMU version, source commit, ACPI table dumps, trace logs and artifact hashes. Distinguish awake delivery from suspend wake. Never run host suspend or change host firmware.

## Gate
No merge of unverified implementation. A synthetic success cannot establish the physical ASUS root cause. First resolve guest driver availability and event decoding in EXP-003/004; record exact package versions and hashes.
