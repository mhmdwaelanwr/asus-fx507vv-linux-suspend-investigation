# Practical Workaround

This page documents the **current stable workaround** for the tested ASUS TUF Gaming F15 FX507VV configuration.

It is a workaround, not a confirmed firmware-level fix.

## Problem

With `deep` / S3 selected, the machine could enter suspend but repeatedly failed to resume and required a forced power-off.

The tested machine resumes reliably from `s2idle` through several wake sources, including lid-open, RTC, and an external USB keyboard.

## Recommended configuration

Edit `/etc/default/grub` so the existing kernel command line prefers `s2idle` instead of `deep`.

The final tested line is:

```text
GRUB_CMDLINE_LINUX_DEFAULT="quiet splash acpi=force mem_sleep_default=s2idle acpi_backlight=native"
```

Only `mem_sleep_default=s2idle` is part of this workaround. `acpi=force` and `acpi_backlight=native` were already present on the investigated system and should not be copied blindly to another machine.

After editing GRUB, regenerate the configuration:

```bash
sudo update-grub
sudo reboot
```

## Verify after reboot

```bash
cat /sys/power/mem_sleep
```

Expected result:

```text
[s2idle] deep
```

The brackets indicate the active default.

A full baseline check used during this investigation was:

```bash
uname -r
cat /sys/power/mem_sleep
grep GRUB_CMDLINE_LINUX_DEFAULT /etc/default/grub
prime-select query
nvidia-smi
mokutil --sb-state
```

Known-good tested state:

```text
Kernel: 7.0.0-30-generic
Sleep: [s2idle] deep
PRIME: on-demand
NVIDIA: 595.84 proprietary
Secure Boot: disabled
```

## Confirmed daily-use behavior

| Action / wake source | Result |
|---|---:|
| Suspend using `s2idle` | ✅ Works |
| Open lid | ✅ Wakes |
| External USB keyboard | ✅ Wakes |
| RTC alarm | ✅ Wakes |
| Internal Power button | ❌ Does not wake in tested configuration |
| Internal laptop keyboard | ⚠️ Not yet fully characterized |
| `deep` / S3 | ❌ Hard resume failure |

The practical workflow is therefore:

```text
Close lid → suspend using s2idle
Open lid  → resume normally
```

## Temporary one-boot test before making it permanent

If someone wants to test the mode without editing GRUB first:

```bash
sudo sh -c 'echo s2idle > /sys/power/mem_sleep'
cat /sys/power/mem_sleep
sudo systemctl suspend
```

This change lasts only until reboot.

For safer controlled testing, an RTC backup wake can be armed first:

```bash
sudo rtcwake -m no -s 45 && sudo systemctl suspend
```

This RTC method successfully recovered `s2idle` during this investigation. It did **not** recover the broken `deep` suspend path.

## Rollback

To return to the previous tested preference, replace:

```text
mem_sleep_default=s2idle
```

with:

```text
mem_sleep_default=deep
```

then run:

```bash
sudo update-grub
sudo reboot
```

However, on the investigated FX507VV, `deep` repeatedly caused a hard resume failure. Rollback to `deep` is therefore documented for completeness and is **not recommended for normal use on this tested machine**.

## Important limitations

This workaround does not fix the internal Power-button wake path.

The investigation found that Linux can resume from `s2idle`; the remaining Power-button behavior appears to be tied to the ASUS firmware / EC / ACPI wake path rather than to a general inability to resume.

See:

- [Full investigation](../INVESTIGATION.md)
- [Controlled test matrix](TEST_MATRIX.md)
- [ACPI / EC findings](ACPI_EC_FINDINGS.md)
- [Known-good system state](SYSTEM_STATE.md)
