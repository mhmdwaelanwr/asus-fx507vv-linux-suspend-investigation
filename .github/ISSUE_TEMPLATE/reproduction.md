---
name: FX507 suspend / wake reproduction
description: Report a controlled suspend/resume result on ASUS TUF FX507 hardware
title: "[Reproduction] "
labels: []
assignees: []
---

## Hardware

**Exact ASUS model:**

**CPU:**

**Integrated GPU:**

**Discrete GPU:**

**BIOS version:**

**EC version, if known:**

---

## Software

**Distribution:**

**Kernel:**

**NVIDIA driver:**

**PRIME mode:**

**Secure Boot:**

**Desktop/session (X11/Wayland):**

---

## Power configuration

Output of:

```bash
cat /sys/power/mem_sleep
cat /proc/cmdline
```

```text
paste here
```

---

## Test performed

**Sleep mode:** `s2idle` / `deep`

**Suspend command:**

```text
paste exact command here
```

**Wake source tested:**

- [ ] Internal Power button
- [ ] Internal laptop keyboard
- [ ] Lid open
- [ ] External USB keyboard
- [ ] RTC alarm
- [ ] Other

**Did the machine wake successfully?** Yes / No

**Was a forced power-off required?** Yes / No

---

## Exact sequence

1.
2.
3.
4.

---

## Relevant logs

Please include the smallest useful excerpt. For a failed attempt that required reboot, previous-boot logs are particularly useful.

```text
paste logs here
```

---

## What changed from your baseline?

Please list only the variable changed for this test.

```text
Example: switched only mem_sleep from s2idle to deep
```

---

## Additional observations

Add anything reproducible that may help compare your machine with the documented FX507VV behavior.
