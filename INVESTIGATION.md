# Full Investigation Log

## 1. Original failure

The ASUS TUF Gaming F15 FX507VV could enter suspend, but resume was unreliable. The common failure mode was:

1. Suspend initiated by lid close or `systemctl suspend`.
2. Display turned off and the machine entered sleep.
3. Pressing the internal Power button did not resume it.
4. The machine remained unresponsive.
5. A long press / forced power-off was required.

The investigation therefore had two goals:

- determine whether the failure was caused by Linux, NVIDIA, a kernel regression, ACPI, or firmware;
- find a safe daily-use suspend mode without repeated forced shutdowns.

---

## 2. Baseline

### Hardware

```text
Model: ASUS TUF Gaming F15 FX507VV
CPU: Intel Core i7-13620H
RAM: 16 GB
iGPU: Intel Raptor Lake-P UHD Graphics, 8086:a7a8, i915
dGPU: NVIDIA GeForce RTX 4060 Laptop GPU, 10de:28e0, PCI 01:00.0
```

### Software

```text
Ubuntu 24.04.4 LTS
X11
Kernel: 7.0.0-30-generic
Fallback kernel: 7.0.0-29-generic
PRIME: on-demand
Final NVIDIA driver: 595.84 proprietary
BIOS: FX507VV.332
EC: FX507VVEC.060
Secure Boot: disabled
```

### Initial sleep configuration

The system originally preferred `deep`:

```text
s2idle [deep]
```

The kernel command line included:

```text
quiet splash acpi=force mem_sleep_default=deep acpi_backlight=native
```

`acpi=force` and `acpi_backlight=native` were pre-existing settings and were not introduced as part of this investigation.

---

## 3. `deep` vs `s2idle`

Both kernel sleep modes were tested directly.

### `deep`

```bash
sudo sh -c 'echo deep > /sys/power/mem_sleep'
sudo systemctl suspend
```

Result:

- machine entered suspend;
- resume failed;
- forced reboot required.

### `s2idle`

```bash
sudo sh -c 'echo s2idle > /sys/power/mem_sleep'
sudo systemctl suspend
```

Initial Power-button-only testing also appeared to fail, but this was later shown to be a wake-source problem rather than a failure of `s2idle` itself.

---

## 4. Kernel comparison

The failure was tested with:

```text
7.0.0-30-generic
7.0.0-29-generic
6.8.0-138-generic
```

`6.8.0-138` was installed only for comparison and later removed.

Result:

- `deep` failed across the tested kernels.

Conclusion:

- no evidence that the issue was solely a 7.0 kernel regression.

---

## 5. NVIDIA driver isolation

The system initially used Ubuntu's NVIDIA `595-server-open` path, version `595.71.05`.

The system was later switched to:

```text
nvidia-driver-595
595.84 proprietary
```

Result:

- NVIDIA loaded normally under 595.84;
- the `deep` resume failure remained.

Conclusion:

- open vs proprietary NVIDIA module flavor did not explain the complete failure.

The final system keeps the proprietary `595.84` driver because it is stable in normal use.

---

## 6. Intel-only test

PRIME was temporarily changed to Intel-only:

```bash
sudo prime-select intel
```

After reboot, NVIDIA was no longer active.

Result:

- suspend/resume failure persisted in the problematic path.

Conclusion:

- NVIDIA is not the sole root cause.

PRIME was restored afterward:

```bash
sudo prime-select on-demand
```

Final state:

```text
on-demand
```

---

## 7. NVIDIA systemd sleep integration

The NVIDIA sleep integration included:

```text
nvidia-suspend.service
nvidia-hibernate.service
nvidia-resume.service
/lib/systemd/system-sleep/nvidia
```

The services and sleep hook were temporarily disabled/moved for a controlled comparison based on a community workaround.

Result:

- the failure persisted.

The services and hook were restored.

Conclusion:

- disabling NVIDIA's systemd sleep integration was not the fix.

---

## 8. ACPI wake-source tests: XHCI / TXHC

Wake sources including XHCI and TXHC were inspected and temporarily toggled.

Result:

- disabling XHCI alone did not fix the problem;
- disabling XHCI + TXHC did not fix the problem.

The normal wake-source state was restored by reboot.

Conclusion:

- the common XHCI immediate-wake workaround did not solve this machine's failure.

---

## 9. Persistent journal for failed-boot analysis

Because failed suspend attempts often required a forced reboot, persistent journaling was temporarily enabled:

```bash
sudo mkdir -p /var/log/journal
sudo systemd-tmpfiles --create --prefix /var/log/journal
sudo journalctl --flush
```

This allowed inspection of the previous boot after a hard failure.

Typical failed `deep` logs ended at:

```text
PM: suspend entry (deep)
```

without a corresponding:

```text
PM: suspend exit
```

At the end of the investigation, the persistent journal created specifically for debugging was removed:

```bash
sudo rm -rf /var/log/journal
sudo systemctl restart systemd-journald
```

---

## 10. Relevant ACPI / graphics messages

Observed logs included:

```text
ACPI BIOS Error (bug): Could not resolve symbol [\_TZ.THRM], AE_NOT_FOUND
ACPI Error: Aborting method \_SB.IETM._OSC
```

and i915 messages such as:

```text
failed to retrieve link info, disabling eDP
Cannot find any crtc or sizes
```

These were retained as relevant platform evidence but were not treated as proof of the root cause.

---

## 11. Kernel `pm_test`

The following `pm_test` stages were exercised:

```text
devices
platform
processors
core
```

All returned successfully.

The setting was returned to:

```text
none
```

Interpretation:

- simulated suspend stages completed;
- the failure was more consistent with the actual platform sleep transition / real low-power state than with a simple device suspend callback failure.

---

## 12. BIOS defaults test

BIOS Optimized Defaults were loaded.

This unexpectedly re-enabled Secure Boot.

After reboot:

- NVIDIA failed to load;
- the desktop fell back to a low-resolution mode around 800×600.

`mokutil --sb-state` confirmed:

```text
SecureBoot enabled
```

Secure Boot was disabled again in BIOS.

After reboot:

- `nvidia-smi` worked again;
- the normal display mode returned.

Conclusion:

- the temporary graphics breakage after BIOS defaults was Secure Boot / NVIDIA module loading, not the original suspend issue.

---

## 13. ASUS EC reset

An ASUS-style EC/RTC reset was performed:

1. full shutdown;
2. disconnect peripherals;
3. AC adapter connected;
4. hold Power for about 40 seconds;
5. release;
6. boot normally.

Result:

- no change to the `deep` resume failure.

---

## 14. `pm_trace`

`pm_trace` was enabled for one controlled failure.

After reboot, the kernel reported:

```text
PM: Magic number: 0:49:526
PM: hash matches drivers/base/power/main.c:1500
usb usb3-port9: hash matches
faux: hash matches
```

The matched `usb3-port9` was inspected and was physically unused / not attached.

Observed state included:

```text
connect_type = not used
state = not attached
over_current_count = 0
runtime_status = active
```

Conclusion:

- the USB port match was likely a `pm_trace` hash collision rather than the root cause;
- no permanent USB port modification was made.

`pm_trace` was disabled afterward.

A temporary RTC clock disturbance associated with `pm_trace` diagnostics was corrected and the hardware clock was verified afterward.

---

## 15. RTC tests and an important NVIDIA detail

### Invalid direct test

Running:

```bash
sudo rtcwake -m mem -s 20
```

caused suspend to abort quickly.

The log showed:

```text
NVRM: PreserveVideoMemoryAllocations module parameter is set.
System Power Management attempted without driver procfs suspend interface.
nvidia ... nv_pmops_suspend returns -5
PM: Some devices failed to suspend
PM: suspend exit
```

Interpretation:

- direct `rtcwake -m mem` bypassed the normal NVIDIA systemd/procfs suspend path while `PreserveVideoMemoryAllocations=1` was active;
- this was not representative of normal `systemctl suspend` behavior.

### Correct RTC test

The RTC was armed without making `rtcwake` perform the suspend itself:

```bash
sudo rtcwake -m no -s 45 && sudo systemctl suspend
```

This became the safe controlled wake test.

---

## 16. Critical result: `deep` vs `s2idle` with RTC

### `deep` + RTC

With `deep` selected, an RTC alarm did not recover the machine.

The log reached:

```text
nvidia-suspend.service: Deactivated successfully
Finished nvidia-suspend.service
PM: suspend entry (deep)
```

and did not show a successful resume.

Conclusion:

- `deep` is the unreliable platform-suspend path on this configuration.

### `s2idle` + RTC

With `s2idle` selected:

```bash
sudo rtcwake -m no -s 45 && sudo systemctl suspend
```

Result:

- the RTC woke the machine successfully.

This was the turning point of the investigation.

Conclusion:

- `s2idle` itself works;
- the earlier apparent `s2idle` failure was caused by using a wake source that did not work.

---

## 17. Wake-source comparison

After establishing that `s2idle` can resume, individual wake sources were tested.

### RTC

```text
Result: works
```

### External USB keyboard

A USB HID keyboard woke the machine successfully.

```text
Result: works
```

### Lid-open

Opening the lid woke the machine successfully.

```text
Result: works
```

### Internal Power button

Pressing the internal Power button during `s2idle` did not wake the machine.

```text
Result: does not work
```

### Internal laptop keyboard

The internal keyboard was not fully characterized in the final controlled test sequence.

```text
Result: not yet confirmed
```

---

## 18. ACPI wake devices

Linux exposed wake-capable ACPI devices including:

```text
PNP0C0C:00  Power Button
PNP0C0E:00  Sleep Button
PNP0C0D:01  Lid
rtc_cmos     RTC
```

Relevant Power-button output included:

```text
input: Power Button as /devices/platform/PNP0C0C:00/input/input2
ACPI: button: Power Button [PWRB]
```

`acpi.ec_no_wakeup` was not set to block EC wake.

No fixed-event Power-button handler error was observed, so an unrelated FADT Power-button override used on some other ASUS machines was deliberately **not** applied.

---

## 19. FADT analysis

`acpica-tools` was temporarily installed to inspect ACPI tables.

Important FADT flags:

```text
Control Method Power Button (V1): 1
Control Method Sleep Button (V1): 1
RTC can wake system from S4 (V1): 1
Hardware Reduced (V5): 0
Low Power S0 Idle (V5): 1
```

Interpretation:

- the firmware explicitly advertises Low Power S0 Idle support;
- the Power button is implemented as a Control Method device;
- the machine is structurally expected to support an `s2idle`/S0ix-style path.

---

## 20. DSDT Power-button analysis

The DSDT defines the ACPI Power Button approximately as:

```text
Device (PWRB)
{
    _HID = PNP0C0C
    _UID = 0xAA
    _STA -> 0x0B
}
```

Wake/lifecycle AML also contained:

```text
if (NTPB)
    Notify(PWRB, 0x02)
```

and normal status-event handling contained:

```text
Notify(PWRB, 0x80)
```

Important distinction:

- `Notify(PWRB, ...)` is not itself the physical electrical wake signal;
- the platform must first generate a wake-capable event that causes CPU/ACPI execution to resume before AML notifications can run.

---

## 21. ASUS EC event mapping

The DSDT exposed an ASUS EC event dispatch chain.

The key event mapping showed that raw EC event:

```text
0x18
```

maps to index `0x02`, whose handler performs:

```text
Notify(PWRB, 0x80)
```

Observed chain:

```text
raw EC event
  → LEVN
  → Match(LEGA, ...)
  → LGPA(index)
  → Notify(...)
```

Therefore, while the system is awake, raw ASUS EC event `0x18` is associated with the Power-button status event.

---

## 22. GPE02 path

The DSDT contains:

```text
Scope (_GPE)
{
    Method (_L02)
    {
        \_SB.PC00.LPCB.ECLV()
    }
}
```

The EC dispatcher then calls:

```text
ECLV
  → CKEV
  → GEVT
  → LEVN
  → LGPA
```

So the observed ACPI/EC event path is:

```text
GPE02
  → _GPE._L02
  → ECLV
  → CKEV
  → GEVT
  → LEVN
  → LGPA
  → Notify(...)
```

The GPE was shown by Linux as enabled/unmasked during the investigation.

---

## 23. Controlled GPE-counter tests

A controlled RTC-only `s2idle` cycle increased the relevant GPE/SCI counters by four.

A similar cycle with one Power-button press increased them by five.

This suggested one additional platform event but did not prove that the Power-button AML method was being executed at the moment of the press.

A more direct AML trace was therefore performed.

---

## 24. PM debug messages

With PM debug enabled, a successful `s2idle` RTC wake showed:

```text
PM: suspend-to-idle
PM: Triggering wakeup from IRQ 9
ACPI: PM: ACPI fixed event wakeup
PM: resume from suspend-to-idle
```

The timing matched the RTC deadline.

Conclusion:

- the successful wake was the RTC alarm;
- the internal Power button had not resumed the system first.

---

## 25. AML tracing

The kernel supported ACPI debug tracing:

```text
CONFIG_ACPI_DEBUG=y
```

The trace interface was available through `/sys/module/acpi/parameters/`.

### Tracer validation while awake

General AML tracing was enabled temporarily.

Unplugging and reconnecting AC power produced a live EC event trace containing:

```text
Method Begin \_GPE._L02
ECLV
CKEV
GEVT
LEVN
LGPA
...
Method End \_GPE._L02
```

This proved:

- the tracer was working;
- `_GPE._L02` is genuinely part of the ASUS EC event path while awake.

### Power-button press during `s2idle`

A controlled test was then performed:

```bash
sudo sh -c 'echo s2idle > /sys/power/mem_sleep'
sudo rtcwake -m no -s 45
sudo systemctl suspend
```

After the laptop had entered `s2idle`, the internal Power button was pressed once. The RTC remained armed as a backup.

Observed result:

- no `_GPE._L02` execution appeared at the time of the Power-button press;
- the machine remained asleep;
- the RTC later woke it.

This is the strongest evidence collected in the investigation.

Interpretation:

- the expected ASUS EC/GPE AML path was not observed when the internal Power button was pressed during `s2idle`;
- the problem is therefore most consistent with firmware / embedded-controller / ACPI wake routing for that internal wake source;
- it is not a general inability of Linux to resume from `s2idle`.

This does not prove the exact electrical or firmware defect; it narrows the failure to a point before the normal AML handler becomes observable.

---

## 26. Final permanent workaround

The permanent preference was changed from:

```text
mem_sleep_default=deep
```

to:

```text
mem_sleep_default=s2idle
```

The final GRUB line is:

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

Daily-use behavior now works as:

```text
close lid → s2idle
open lid  → resume
```

An external USB keyboard can also wake the machine.

---

## 27. Cleanup performed

Temporary investigation changes were removed or restored.

### Temporary kernel removed

Removed:

```text
6.8.0-138-generic
```

Final kernels retained:

```text
7.0.0-30-generic
7.0.0-29-generic
```

### Temporary ACPI tools removed

`acpica-tools` was purged after analysis.

### Old NVIDIA firmware removed

Stale package from the previous server-open driver was removed:

```text
nvidia-firmware-595-server-595.71.05
```

Current 595.84 NVIDIA packages were retained.

### Persistent journal removed

The `/var/log/journal` directory created for debugging was removed after the investigation.

### Temporary ACPI dump directories removed

```text
/tmp/acpi-fadt
/tmp/acpi-pwrb
```

### Debug state reset

Final debug state was verified as disabled, including AML trace, PM debug, and `pm_trace`.

### No blind `apt autoremove`

`apt autoremove` was deliberately not run because APT listed packages such as microcode and thermal/platform utilities that should not be removed blindly.

---

## 28. Final verified system state

Final commands:

```bash
uname -r
cat /sys/power/mem_sleep
grep GRUB_CMDLINE_LINUX_DEFAULT /etc/default/grub
prime-select query
nvidia-smi
mokutil --sb-state
```

Final output/state:

```text
Kernel: 7.0.0-30-generic
Sleep: [s2idle] deep
PRIME: on-demand
NVIDIA: 595.84
GPU: RTX 4060 active
Secure Boot: disabled
```

---

## 29. Final technical conclusion

The evidence separates the original symptom into two issues:

### A. `deep` / S3

`deep` is unreliable on this tested FX507VV configuration. The failure persisted across multiple kernels, NVIDIA configurations, and Intel-only graphics testing, and an RTC alarm did not recover the platform once it entered the failing `deep` state.

### B. `s2idle`

`s2idle` is functional. Resume was confirmed through:

```text
RTC
external USB keyboard
lid open
```

The internal Power button does not currently wake the machine from `s2idle`.

AML tracing shows the normal ASUS EC event chain while awake, but the expected `_GPE._L02` execution was not observed when the internal Power button was pressed during `s2idle`.

The remaining Power-button issue is therefore most consistent with a firmware / EC / ACPI wake-routing problem rather than a generic Linux suspend failure.

---

## 30. Investigation status

```text
Original behavior:
Suspend → no resume → forced power-off

Current behavior:
s2idle → works
Lid-open wake → works
External USB keyboard wake → works
RTC wake → works
Internal Power-button wake → does not work
Internal keyboard wake → not fully characterized
Deep/S3 → not recommended
```

The investigation is paused here with a stable practical workaround and enough low-level evidence to resume later without repeating the full diagnostic process.
