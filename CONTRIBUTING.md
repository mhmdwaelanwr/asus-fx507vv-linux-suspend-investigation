# Contributing

Contributions are welcome from users with the same or closely related ASUS TUF FX507 hardware, especially if they can reproduce or disprove specific wake behavior.

## Useful contributions

The most valuable reports include controlled comparisons rather than general statements such as "suspend is broken".

Please include:

```text
Exact laptop model
BIOS version
EC version if known
Linux distribution
Kernel version
NVIDIA driver version
PRIME mode
Secure Boot state
cat /sys/power/mem_sleep
Relevant GRUB/kernel parameters
Exact suspend command
Exact wake source used
Whether resume succeeded
Whether forced power-off was required
```

## Keep one variable per test

Good example:

```text
Baseline: kernel 7.0.0-30, NVIDIA 595.84, s2idle
Change: only test internal keyboard wake
Result: ...
```

Bad example:

```text
Changed kernel, NVIDIA driver, BIOS settings, GRUB flags, and wake sources at once.
```

Changing several variables at the same time makes the result difficult to interpret.

## Logs

When possible, attach or paste only the relevant portions of:

```bash
journalctl -b
journalctl -b -1
cat /sys/power/mem_sleep
cat /proc/cmdline
lspci -nnk
nvidia-smi
mokutil --sb-state
```

For failed suspend attempts requiring a forced reboot, previous-boot logs are especially useful if persistent journaling was already enabled.

Do not enable invasive debugging options just to contribute unless you understand their effects.

## ACPI / firmware evidence

If you are comparing ACPI behavior, useful items include:

- FADT flags related to Low Power S0 Idle and Power Button type;
- DSDT snippets for `PWRB`;
- `_GPE._L02` if present;
- ASUS EC dispatch methods such as `ECLV`, `CKEV`, `GEVT`, `LEVN`, or `LGPA` if they exist on your firmware;
- AML trace output showing the exact event being investigated.

Do not assume all FX507 firmware revisions use identical AML.

## Safety

`deep` suspend has caused unrecoverable resume failures on the documented machine and may require a forced shutdown.

Before reproducing risky tests:

- save all work;
- avoid filesystem-intensive background operations;
- keep a known-good kernel installed;
- document your baseline first.

## Reporting conclusions

Please separate:

1. **Observation** — what command was run and what happened.
2. **Evidence** — logs, traces, counters, or firmware table content.
3. **Interpretation** — what you think the evidence means.

This keeps the repository useful for maintainers and other hardware owners.
