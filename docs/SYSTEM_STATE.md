# Final System State

This file records the machine state at the point the investigation was paused.

## Verified state

```text
Kernel: 7.0.0-30-generic
Fallback kernel: 7.0.0-29-generic
Sleep mode: [s2idle] deep
PRIME: on-demand
NVIDIA driver: 595.84 proprietary
Secure Boot: disabled
BIOS: FX507VV.332
EC: FX507VVEC.060
```

## GRUB

Current relevant line:

```text
GRUB_CMDLINE_LINUX_DEFAULT="quiet splash acpi=force mem_sleep_default=s2idle acpi_backlight=native"
```

Only the suspend preference was intentionally changed during this investigation:

```text
mem_sleep_default=deep
```

became:

```text
mem_sleep_default=s2idle
```

`acpi=force` and `acpi_backlight=native` were pre-existing and were left unchanged.

## Verification commands

```bash
uname -r
cat /sys/power/mem_sleep
grep GRUB_CMDLINE_LINUX_DEFAULT /etc/default/grub
prime-select query
nvidia-smi
mokutil --sb-state
```

Observed result:

```text
7.0.0-30-generic
[s2idle] deep
GRUB_CMDLINE_LINUX_DEFAULT="quiet splash acpi=force mem_sleep_default=s2idle acpi_backlight=native"
on-demand
NVIDIA-SMI 595.84 / Driver 595.84
SecureBoot disabled
```

## Working wake behavior

```text
RTC wake               ✅
Lid-open wake          ✅
External USB keyboard  ✅
Internal Power button  ❌
Internal keyboard      ⚠️ not fully characterized
```

## Packages / changes cleaned up

Removed after testing:

```text
linux-generic-6.8
linux-image-generic-6.8
linux-headers-generic-6.8
linux-image-6.8.0-138-generic
linux-modules-6.8.0-138-generic
linux-modules-extra-6.8.0-138-generic
linux-headers-6.8.0-138
linux-headers-6.8.0-138-generic
linux-tools-6.8.0-138
linux-tools-6.8.0-138-generic
acpica-tools
nvidia-firmware-595-server-595.71.05
```

Temporary persistent journaling created for failed-boot analysis was also removed.

Temporary ACPI debug directories and trace settings were cleaned up.

## Packages deliberately not removed

No blind `apt autoremove` was executed.

APT had listed packages including items such as:

```text
intel-microcode
amd64-microcode
thermald
linux-tools-common
ubuntu-fan
ubuntu-kernel-accessories
```

These were not removed simply because APT marked them as automatically installed.

## NVIDIA final state

The current driver branch is intentionally retained:

```text
nvidia-driver-595
nvidia-dkms-595
nvidia-kernel-common-595
nvidia-kernel-source-595
nvidia-firmware-595-595.84
```

The stale `595-server` firmware package from the earlier server-open branch was removed.

## Debug state

At cleanup time, temporary PM/ACPI tracing was returned to normal/off state, including:

```text
AML trace: disabled
pm_debug_messages: disabled
pm_trace: disabled
pm_test: none
```

## Recommended daily-use state

Do not force `deep` on this configuration.

Current safe behavior is:

```text
close lid → s2idle
open lid  → resume
```

If future testing changes this state, update this file before running additional experiments so there is always a known-good rollback point.
