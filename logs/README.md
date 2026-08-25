# Captured Evidence

This directory contains **short excerpts preserved during the investigation**.

They are intentionally separated from the explanatory Markdown documents so readers can distinguish:

- observed output;
- controlled-test outcome;
- later interpretation.

These files are **not complete raw journal archives**. When the investigation resumes, full raw logs from new reproductions should be added where practical, preferably with the exact kernel, BIOS/EC version, NVIDIA version, sleep mode, and test procedure recorded beside them.

## Files

- [`deep-suspend-failure.txt`](deep-suspend-failure.txt) — preserved `deep` / S3 failure excerpts.
- [`s2idle-rtc-wake.txt`](s2idle-rtc-wake.txt) — successful RTC-backed s2idle wake excerpts.
- [`pm-trace.txt`](pm-trace.txt) — pm_trace output and false-positive / hash-collision interpretation.
- [`aml-trace-power-button.txt`](aml-trace-power-button.txt) — AML tracer verification and controlled internal Power-button s2idle result.

## Future raw evidence

For future reproductions, useful raw artifacts include:

```text
journalctl -b -1
/proc/cmdline
/sys/power/mem_sleep
lspci -nnk
ACPI trace output
/sys/firmware/acpi/interrupts/gpe02 counters
nvidia-smi
/proc/driver/nvidia/params
```

Do not publish secrets, machine-unique credentials, private paths, or unrelated personal data in raw logs.
