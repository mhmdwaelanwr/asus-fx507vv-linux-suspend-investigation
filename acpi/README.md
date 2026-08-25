# ACPI / EC Extracts

This directory contains **small, investigation-relevant extracts** from the tested ASUS TUF Gaming F15 FX507VV firmware tables.

The repository intentionally does not publish a full firmware dump here. The goal is to preserve the exact ACPI structures that mattered to the suspend/resume investigation without pretending they prove more than they do.

## FADT findings

Relevant flags observed from the FADT/FACP disassembly:

```text
Control Method Power Button (V1): 1
Control Method Sleep Button (V1): 1
RTC can wake system from S4 (V1): 1
Hardware Reduced (V5): 0
Low Power S0 Idle (V5): 1
```

Important interpretation:

- the firmware advertises Low Power S0 Idle support;
- the Power button is exposed as a Control Method Power Button;
- Linux correctly sees a PNP0C0C ACPI Power Button device;
- therefore a community workaround intended for a missing fixed Power-button handler on other ASUS systems was not applied here.

## PWRB device

The DSDT contains a Power-button device equivalent to:

```asl
Device (PWRB)
{
    Name (_HID, EisaId ("PNP0C0C"))
    Name (_UID, 0xAA)

    Method (_STA, 0, NotSerialized)
    {
        Return (0x0B)
    }
}
```

## GPE02 EC dispatcher

The DSDT contains:

```asl
Scope (_GPE)
{
    Method (_L02, 0, NotSerialized)
    {
        \_SB.PC00.LPCB.ECLV ()
    }
}
```

The observed event-dispatch chain is:

```text
_GPE._L02
  → ECLV
  → CKEV
  → GEVT
  → LEVN
  → LGPA
  → Notify(...)
```

## Power-button raw EC event

The event table and dispatch logic showed that raw EC event `0x18` maps to the Power-button case while the machine is awake:

```text
raw EC event 0x18
→ LEVN
→ LGPA index 2
→ Notify(PWRB, 0x80)
```

`Notify(PWRB, 0x80)` is the normal status-change notification after the EC/ACPI event path is active. It is **not itself the physical wake signal**.

For the machine to wake from s2idle, hardware/firmware must first generate a wake-capable interrupt/GPE so execution can reach the AML notification path.

## Wake-related lifecycle observation

A separate wake lifecycle path contained logic equivalent to:

```asl
If (NTPB)
{
    Notify (PWRB, 0x02)
}
```

This should not be interpreted as the physical cause of wake. It is part of post-wake/lifecycle handling.

## Evidence from tracing

While awake, AML tracing successfully captured `_GPE._L02` and the EC dispatcher methods.

During the controlled s2idle test, one internal Power-button press did not produce the expected `_GPE._L02` execution at the time of the press. The RTC later woke the machine.

See:

- [`../logs/aml-trace-power-button.txt`](../logs/aml-trace-power-button.txt)
- [`../docs/ACPI_EC_FINDINGS.md`](../docs/ACPI_EC_FINDINGS.md)

## Current interpretation

The strongest current interpretation is an issue in the **firmware / Embedded Controller / ACPI wake-routing path for internal wake sources**.

This is intentionally phrased as an evidence-based interpretation rather than a claim that the exact firmware defect has been proven.
