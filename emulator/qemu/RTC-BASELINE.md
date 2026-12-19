## Observed baseline
Run 50126214391, job 154561123992, head 2980079af9a45de1258f7f7c05f04bd2c44f18e2. Guest rtc_cmos registered rtc0; POWERLAB_RTC_ARMED and POWERLAB_SUSPEND_ENTER appeared; kernel logged PM: suspend entry (s2idle) at 2.859583. No PM: suspend exit before bounded probe ended. CI failed. This does not establish that the RTC interrupt was delivered or that the ASUS defect was reproduced.

## Next discriminating experiments
1. Awake RTC alarm control: read alarm configuration and /proc/interrupts before and after alarm expiry; verify actual interrupt delivery without suspend.
2. Compare guest RTC configuration with HPET enabled and disabled (-no-hpet), holding kernel and initramfs constant. Record wakeup settings, serial logs, and outcomes. Do not treat a configuration change as a fix without paired controls.

## Diagnostic matrix results
Run 50127952002, job 154567206393, head 24b3541c7316dda9052e28a80501edd052ecdefb. Awake rtc0 IRQ8 count 3 -> 622; this is IRQ activity, not proof of alarm-specific delivery. HPET enabled and disabled both entered s2idle but neither returned within 100 seconds. Disabling HPET alone did not recover this virtual baseline. One run per case, not three. Next compare RTC-disabled awake IRQ activity and QMP power-button injection after suspend entry. Preserve no_console_suspend logs.

Run 50129204306: awake armed IRQ8 1 -> 622; unarmed 1 -> 1. Alarm-associated IRQ activity is observed while awake, not proof of alarm-specific wake delivery. Both HPET variants again failed to return within 100 seconds. Next: inject QMP powerdown after confirmed suspend entry; retain RTC fallback and record host timing.
