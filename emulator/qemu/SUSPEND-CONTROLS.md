# Paired suspend controls

Use identical guest kernel, initramfs, Q35 configuration and wake settings. Record hashes and QEMU version.

| Case | RTC alarm | QMP powerdown | Expected observation to test |
| --- | --- | --- | --- |
| A | armed | absent | suspend return near alarm |
| B | disabled | absent | no return within observation window |
| C | delayed fallback | after confirmed suspend entry | return before fallback or fallback-only return |
| D | disabled | awake guest | KEY_POWER press/release positive control |

Record host monotonic timestamps for serial markers and QMP responses. Require kernel suspend entry/exit, not merely a successful sysfs write. Distinguish QMP command acceptance from guest event delivery. Use at least three repetitions per case and report individual outcomes, including timeouts. A timeout is a bounded observation, not proof of permanent failure. Never suspend the CI host.

The existing RTC probe is preliminary case A, without causal attribution. Cases B/C are not yet implemented. Virtual Q35 behavior cannot establish ASUS EC firmware behavior. Do not infer S3 results from s2idle.
