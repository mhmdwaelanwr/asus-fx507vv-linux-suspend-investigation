# ASUS TUF Gaming F15 FX507VV — Linux Suspend/Resume Investigation

A reproducible investigation of suspend/resume behavior on an **ASUS TUF Gaming F15 FX507VV** running Ubuntu Linux.

The investigation started with a severe failure mode: the laptop could enter suspend, but attempting to resume often left the machine unresponsive and required a forced power-off.

The main finding is that **`deep`/S3 is unreliable on this machine, while `s2idle` resumes successfully through several wake sources**. The internal Power button still does not wake the laptop from `s2idle` in the tested configuration.

> This repository documents observed behavior, controlled tests, ACPI/EC analysis, and a practical workaround. It does **not** claim a complete firmware-level fix.

## Hardware / software

| Component | Tested configuration |
|---|---|
| Laptop | ASUS TUF Gaming F15 FX507VV |
| CPU | Intel Core i7-13620H |
| Integrated GPU | Intel Raptor Lake-P UHD Graphics (`8086:a7a8`, `i915`) |
| Discrete GPU | NVIDIA GeForce RTX 4060 Laptop GPU (`10de:28e0`) |
| RAM | 16 GB |
| Distribution | Ubuntu 24.04.4 LTS |
| Primary kernel | `7.0.0-30-generic` |
| Fallback kernel | `7.0.0-29-generic` |
| NVIDIA driver | `595.84` proprietary |
| PRIME mode | `on-demand` |
| BIOS | FX507VV.332 |
| EC | FX507VVEC.060 |
| Secure Boot | Disabled |
| Session | X11 |

## Current result

| Behavior | Result |
|---|---:|
| `deep` suspend | ❌ Hard resume failure |
| `s2idle` suspend/resume | ✅ Works |
| RTC wake from `s2idle` | ✅ Works |
| Lid-open wake from `s2idle` | ✅ Works |
| External USB keyboard wake | ✅ Works |
| Internal Power-button wake | ❌ Does not wake |
| Internal laptop keyboard wake | ⚠️ Not fully characterized yet |

## Practical workaround

The machine is currently configured to prefer `s2idle`:

```text
GRUB_CMDLINE_LINUX_DEFAULT="quiet splash acpi=force mem_sleep_default=s2idle acpi_backlight=native"
```

After reboot:

```bash
cat /sys/power/mem_sleep
```

returns:

```text
[s2idle] deep
```

The working daily-use path is therefore:

```text
Close lid → suspend using s2idle
Open lid  → resume successfully
```

`acpi=force` and `acpi_backlight=native` were already present in the machine's configuration and are **not** presented here as part of the suspend workaround.

## What was ruled out

The failure was tested across multiple independent variables:

- Kernels `7.0.0-30`, `7.0.0-29`, and temporary `6.8.0-138`.
- NVIDIA server-open vs proprietary NVIDIA driver.
- NVIDIA active vs Intel-only PRIME mode.
- NVIDIA systemd suspend integration enabled vs temporarily disabled.
- XHCI/TXHC wake-source changes.
- BIOS optimized defaults.
- ASUS-style EC reset.
- Kernel `pm_test` stages.
- `pm_trace`.
- RTC-controlled wake tests.
- ACPI FADT/DSDT inspection.
- AML method tracing of the ASUS EC event path.

The evidence does not support treating this as a simple NVIDIA-only or single-kernel regression.

## Most important low-level finding

While the machine is awake, ASUS EC events are observed through this ACPI path:

```text
_GPE._L02
  → ECLV
  → CKEV
  → GEVT
  → LEVN
  → LGPA
  → Notify(...)
```

For the Power button, the DSDT maps raw EC event `0x18` to the ACPI Power Button device (`PWRB`).

During an `s2idle` test with an RTC alarm as a safety wake source, pressing the internal Power button did **not** produce the expected `_GPE._L02` AML trace at the time of the press. The system later resumed from the RTC alarm.

This points toward an issue in the **firmware / embedded-controller / ACPI wake-routing path for internal wake sources**, rather than a general inability of Linux to resume from `s2idle`.

## Documentation

- [Full investigation](INVESTIGATION.md)
- [Controlled test matrix](docs/TEST_MATRIX.md)
- [ACPI / EC findings](docs/ACPI_EC_FINDINGS.md)
- [Final system state](docs/SYSTEM_STATE.md)
- [Next experiments](docs/NEXT_STEPS.md)
- [Changelog](CHANGELOG.md)

## Safety note

Some suspend tests can leave the machine unable to resume and require a forced shutdown. Do not reproduce `deep` tests on important unsaved work. RTC backup wake is useful for `s2idle` testing, but did not recover the tested `deep` failure.

## License

The original documentation and investigation material in this repository is licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)** unless otherwise noted.

You may share and adapt the material, including commercially, provided appropriate attribution is given and changes are indicated.

See [LICENSE](LICENSE) for the repository license notice and the official CC BY 4.0 legal terms.

## Status

**Investigation paused with a stable practical workaround.** Future testing can continue from the documented state without repeating the entire isolation process.
