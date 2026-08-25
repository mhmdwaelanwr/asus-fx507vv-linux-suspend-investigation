# ACPI / EC Findings

This document isolates the low-level ACPI and embedded-controller observations from the broader suspend investigation.

## Firmware capabilities

The FADT reported:

```text
Control Method Power Button (V1): 1
Control Method Sleep Button (V1): 1
RTC can wake system from S4 (V1): 1
Hardware Reduced (V5): 0
Low Power S0 Idle (V5): 1
```

The important point is that the firmware explicitly advertises **Low Power S0 Idle** support.

Linux therefore exposes both:

```text
s2idle
deep
```

and the practical investigation confirmed that `s2idle` is the usable path on this machine.

---

## Power-button device

Linux identifies the internal Power button as:

```text
PNP0C0C:00
Power Button [PWRB]
```

Observed kernel output included:

```text
input: Power Button as /devices/platform/PNP0C0C:00/input/input2
ACPI: button: Power Button [PWRB]
```

The DSDT defines a Control Method Power Button approximately as:

```text
Device (PWRB)
{
    _HID = PNP0C0C
    _UID = 0xAA
    _STA -> 0x0B
}
```

This is important because a workaround intended for machines whose firmware incorrectly advertises a fixed hardware Power button was **not** applicable here.

---

## Power-button notifications

Two relevant notification forms were found in AML:

```text
Notify(PWRB, 0x80)
```

and:

```text
Notify(PWRB, 0x02)
```

`0x80` is associated with a normal status-change event. `0x02` appears in wake/lifecycle handling.

These AML notifications should not be confused with the physical wake signal itself. The platform must first generate a wake-capable event before the CPU can execute the AML that performs `Notify()`.

---

## Raw ASUS EC event mapping

The DSDT contains an event-dispatch table and methods that map raw embedded-controller events to higher-level ACPI notifications.

The relevant observation was:

```text
raw EC event 0x18
→ event table index 0x02
→ LGPA(0x02)
→ Notify(PWRB, 0x80)
```

This ties raw ASUS EC event `0x18` to the ACPI Power-button status event while the system is awake.

---

## GPE02 dispatch path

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

The EC dispatcher then follows this chain:

```text
_GPE._L02
  → ECLV
  → CKEV
  → GEVT
  → LEVN
  → LGPA
  → Notify(...)
```

The GPE was observed as enabled/unmasked by Linux during testing.

---

## AML tracer validation

Before using AML tracing for suspend analysis, the tracer was verified while the laptop was awake.

An ordinary EC-triggering event such as AC adapter unplug/replug produced a trace containing:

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

Therefore:

- the AML tracer was functioning;
- `_GPE._L02` genuinely handles ASUS EC events on this machine.

---

## Power-button test during `s2idle`

A controlled test used an RTC alarm as a guaranteed fallback wake source:

```bash
sudo sh -c 'echo s2idle > /sys/power/mem_sleep'
sudo rtcwake -m no -s 45
sudo systemctl suspend
```

After the machine entered `s2idle`, the internal Power button was pressed once.

Observed behavior:

- the machine did not wake;
- no expected `_GPE._L02` execution appeared at the time of the press;
- the RTC alarm later woke the machine normally.

The successful RTC wake was visible through PM logs similar to:

```text
PM: Triggering wakeup from IRQ 9
ACPI: PM: ACPI fixed event wakeup
PM: resume from suspend-to-idle
```

---

## Interpretation

The data supports the following model:

```text
While awake:
Power button
  → ASUS EC event
  → GPE02
  → _GPE._L02
  → EC dispatcher
  → PWRB notification

During tested s2idle:
Power button
  → expected wake path is not observed
  X
  → no _GPE._L02 trace at press time
```

The strongest current interpretation is therefore:

> The internal Power-button wake failure occurs before the normal ASUS EC/GPE AML handler becomes observable, making firmware / EC / ACPI wake routing the most likely remaining area.

This is intentionally narrower than claiming a proven firmware defect. AML tracing shows where the expected software-visible path stops appearing; it does not expose the exact electrical or firmware instruction responsible.

---

## Why other wake sources matter

The following all wake `s2idle` successfully:

```text
RTC
lid open
external USB keyboard
```

This matters because it proves:

- the machine can leave `s2idle`;
- Linux can restore the system;
- the display can return;
- the general resume path is functional.

The internal Power-button failure is therefore a **wake-source-specific** issue, not evidence that `s2idle` itself is broken.

---

## Internal keyboard

The internal laptop keyboard was not fully traced or characterized in the final test sequence.

It should not yet be claimed that it uses exactly the same failing EC path as the Power button.

A future investigation should first identify its actual kernel/ACPI/input-device path, then test it under `s2idle` with RTC backup and tracing.
