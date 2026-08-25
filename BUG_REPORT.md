# Upstream Bug Report Draft

This is a ready-to-adapt bug report for Ubuntu, Linux power-management / ACPI maintainers, ASUS Linux communities, or another relevant upstream tracker.

Do not submit it unchanged if new tests have been performed. Update the versions and attach current logs first.

---

## Suggested title

**ASUS TUF Gaming F15 FX507VV: deep/S3 fails to resume; s2idle resumes via RTC/lid/USB but internal Power button does not wake**

## Summary

On an ASUS TUF Gaming F15 FX507VV running Ubuntu 24.04.4 LTS, `deep` / S3 suspend repeatedly enters sleep but fails to resume, requiring a forced power-off.

`s2idle` works as a suspend/resume mechanism: the laptop can resume through an RTC alarm, lid-open, and an external USB keyboard. However, the internal ACPI Power button does not wake the machine from s2idle in the tested configuration.

Controlled AML tracing shows the ASUS EC/GPE02 event-dispatch path executing normally while the system is awake, but the expected `_GPE._L02` execution was not observed when the internal Power button was pressed during s2idle. The system later resumed from the armed RTC alarm.

The issue persisted across multiple kernels, NVIDIA module variants, and Intel-only graphics testing, so the current evidence does not support a simple NVIDIA-only or single-kernel explanation.

## Hardware

```text
Model: ASUS TUF Gaming F15 FX507VV
CPU: Intel Core i7-13620H
RAM: 16 GB
iGPU: Intel Raptor Lake-P UHD Graphics, 8086:a7a8, i915
dGPU: NVIDIA GeForce RTX 4060 Laptop GPU, 10de:28e0
BIOS: FX507VV.332
EC: FX507VVEC.060
```

## Software

```text
Distribution: Ubuntu 24.04.4 LTS
Session: X11
Primary tested kernel: 7.0.0-30-generic
Fallback tested kernel: 7.0.0-29-generic
Additional temporary test kernel: 6.8.0-138-generic
NVIDIA final driver: 595.84 proprietary
PRIME: on-demand
Secure Boot: disabled
```

## Current sleep configuration / workaround

```text
GRUB_CMDLINE_LINUX_DEFAULT="quiet splash acpi=force mem_sleep_default=s2idle acpi_backlight=native"
```

Only `mem_sleep_default=s2idle` is part of the workaround. `acpi=force` and `acpi_backlight=native` were pre-existing settings.

```bash
cat /sys/power/mem_sleep
```

returns:

```text
[s2idle] deep
```

## Reproduction: deep failure

```bash
sudo sh -c 'echo deep > /sys/power/mem_sleep'
sudo systemctl suspend
```

Observed:

```text
PM: suspend entry (deep)
```

The machine does not return to a working state and requires a forced power-off. A controlled deep test with an RTC alarm also failed to recover the system.

## Reproduction: s2idle works via RTC

```bash
sudo sh -c 'echo s2idle > /sys/power/mem_sleep'
sudo rtcwake -m no -s 45 && sudo systemctl suspend
```

Observed successful wake excerpt:

```text
PM: suspend-to-idle
PM: Triggering wakeup from IRQ 9
ACPI: PM: ACPI fixed event wakeup
PM: resume from suspend-to-idle
```

## Wake-source matrix

| Test | Result |
|---|---:|
| `deep` suspend/resume | FAIL — hard resume failure |
| `s2idle` + RTC wake | PASS |
| `s2idle` + lid-open wake | PASS |
| `s2idle` + external USB keyboard | PASS |
| `s2idle` + internal Power button | FAIL — no wake |
| Internal laptop keyboard | Not fully characterized yet |

## Variables already tested

The same underlying problem was tested across:

- kernel `7.0.0-30-generic`;
- kernel `7.0.0-29-generic`;
- temporary kernel `6.8.0-138-generic`;
- NVIDIA 595 server-open branch;
- NVIDIA 595.84 proprietary branch;
- Intel-only PRIME mode;
- NVIDIA systemd sleep integration temporarily disabled and restored;
- XHCI/TXHC ACPI wake-source changes;
- BIOS optimized defaults;
- ASUS-style 40-second EC reset;
- kernel `pm_test` stages: devices, platform, processors, core;
- `pm_trace`;
- RTC-controlled suspend tests;
- FADT / DSDT inspection;
- ACPI AML method tracing.

## ACPI / firmware findings

FADT flags include:

```text
Control Method Power Button (V1): 1
Control Method Sleep Button (V1): 1
RTC can wake system from S4 (V1): 1
Hardware Reduced (V5): 0
Low Power S0 Idle (V5): 1
```

The Power button is exposed as PNP0C0C / `PWRB`.

The DSDT routes EC events through:

```text
_GPE._L02
→ ECLV
→ CKEV
→ GEVT
→ LEVN
→ LGPA
→ Notify(...)
```

Raw EC event `0x18` maps to the Power-button status-change case while awake:

```text
0x18 → LGPA index 2 → Notify(PWRB, 0x80)
```

During a controlled s2idle test with an RTC backup alarm, the internal Power button was pressed once. No expected `_GPE._L02` AML execution was observed at the time of the press. The system remained asleep until the RTC alarm fired.

This suggests that the wake event may be lost or not armed before the normal AML PWRB notification path, potentially in firmware / EC / ACPI wake routing. This is an interpretation of the evidence, not a claim that the exact firmware defect has been proven.

## pm_test result

The following kernel suspend simulation stages returned successfully:

```text
devices
platform
processors
core
```

The real `deep` transition remained the failing case.

## Requested maintainer guidance

Useful questions for upstream maintainers:

1. Is there a known ASUS FX507 / Intel Raptor Lake issue with `deep` resume on this platform?
2. Is the absence of `_GPE._L02` execution at internal Power-button press during s2idle consistent with an EC/firmware wake-routing issue?
3. Are there additional kernel tracing points that can determine whether GPE02 is armed/masked across s2idle entry?
4. Should this be reported primarily against ACPI, platform/x86 ASUS support, EC handling, or firmware?
5. Is there a safe kernel-side quirk worth testing before attempting any DSDT override?

## Repository evidence

The complete investigation, controlled test matrix, ACPI notes, captured excerpts, workaround, and known-good rollback state are maintained in this repository:

```text
https://github.com/mhmdwaelanwr/asus-fx507vv-linux-suspend-investigation
```

Recommended attachments / references:

- `INVESTIGATION.md`
- `docs/TEST_MATRIX.md`
- `docs/ACPI_EC_FINDINGS.md`
- `docs/SYSTEM_STATE.md`
- `logs/deep-suspend-failure.txt`
- `logs/s2idle-rtc-wake.txt`
- `logs/aml-trace-power-button.txt`
- `acpi/README.md`

---

## Before submitting

Collect fresh output where possible:

```bash
uname -a
cat /proc/cmdline
cat /sys/power/mem_sleep
lspci -nnk
prime-select query
nvidia-smi
mokutil --sb-state
```

If persistent journal logging is enabled for a new reproduction, attach the relevant previous-boot suspend section rather than only the short excerpts preserved in this repository.
