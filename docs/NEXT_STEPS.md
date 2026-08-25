# Next Steps

The investigation is intentionally paused at a stable state. These are the most useful follow-up experiments if work resumes later.

## Priority 1 — characterize the internal laptop keyboard

The internal keyboard was not fully tested in the same controlled way as the Power button.

Recommended sequence:

1. Identify the exact input device and transport used by the internal keyboard.
2. Record wake-related sysfs state before suspend.
3. Arm an RTC backup wake.
4. Enter `s2idle`.
5. Press one internal key exactly once.
6. After RTC recovery, inspect PM, input, GPE, and AML traces.

Do not assume in advance that the keyboard uses the same path as `PWRB`.

---

## Priority 2 — NVIDIA S0ix capability / parameter

One follow-up worth testing is NVIDIA's S0ix support path, especially the state of:

```text
NVreg_EnableS0ixPowerManagement
```

Before changing anything, record:

```bash
grep -i S0ix /proc/driver/nvidia/params
grep 'Video Memory Self Refresh' /proc/driver/nvidia/gpus/0000\:01\:00.0/power
```

If a future test enables this parameter, document:

- exact driver version;
- previous value;
- new value;
- whether lid/USB/Power/internal-keyboard wake behavior changes;
- whether GPU memory preservation and suspend logs remain clean.

This should be treated as a controlled experiment, not assumed to be the fix.

---

## Priority 3 — retest after BIOS / EC update

Current tested firmware:

```text
BIOS: FX507VV.332
EC: FX507VVEC.060
```

If ASUS publishes a newer BIOS or EC firmware:

1. record the old versions;
2. update through the normal ASUS-supported procedure;
3. verify Secure Boot and NVIDIA state after the update;
4. keep `s2idle` as the baseline;
5. retest internal Power-button wake first;
6. only then consider a controlled `deep` retest with no unsaved work.

---

## Priority 4 — test newer kernels without replacing the known-good baseline

Future kernel testing should keep the known-good kernel installed.

For each new kernel, record:

```text
kernel version
NVIDIA driver version
mem_sleep setting
s2idle RTC result
s2idle lid result
s2idle USB result
s2idle Power-button result
internal-keyboard result
deep result, only if intentionally tested
```

Avoid changing multiple variables at the same time.

---

## Priority 5 — prepare an upstream-quality bug report

The repository already contains enough evidence for a strong report. A future report should include:

- exact laptop model and BIOS/EC versions;
- `lspci -nnk` for both GPUs and relevant bridges/controllers;
- `/proc/cmdline`;
- `/sys/power/mem_sleep`;
- `journalctl -b -1` excerpt from a failed `deep` attempt;
- successful `s2idle` RTC wake log;
- ACPI FADT flags;
- DSDT snippets for `PWRB`, `_GPE._L02`, `ECLV`, `LEVN`, and `LGPA`;
- AML trace proving `_GPE._L02` is active while awake;
- AML trace showing no expected `_L02` execution at internal Power-button press during `s2idle`;
- the controlled test matrix.

The report should clearly separate **observed facts** from **interpretation**.

---

## Priority 6 — compare with another FX507VV unit if possible

A second machine with the same exact model would be valuable.

If another FX507VV is available, compare:

```text
BIOS version
EC version
DSDT checksum/content
kernel version
Power-button wake from s2idle
internal-keyboard wake from s2idle
```

If the second unit behaves differently with identical software, the evidence for unit/firmware-specific behavior becomes stronger.

---

## Experiments to avoid repeating without new evidence

These were already tested and did not solve the original problem:

- repeatedly switching between the already tested 7.0 and 6.8 kernels;
- Intel-only as a generic cure;
- NVIDIA server-open vs proprietary as a generic cure;
- disabling NVIDIA sleep services;
- toggling XHCI/TXHC again without a new reason;
- repeating BIOS defaults;
- repeating the 40-second EC reset;
- forcing `deep` for normal daily use.

---

## Known-good rollback point

Before every future experiment, verify:

```bash
uname -r
cat /sys/power/mem_sleep
prime-select query
nvidia-smi
mokutil --sb-state
```

Expected baseline:

```text
7.0.0-30-generic
[s2idle] deep
on-demand
NVIDIA 595.84
SecureBoot disabled
```

If a future experiment breaks normal operation, return to this documented baseline before continuing.
