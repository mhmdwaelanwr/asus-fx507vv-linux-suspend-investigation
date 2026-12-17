## Observed baseline
Run 50126214391, job 154561123992, head 2980079af9a45de1258f7f7c05f04bd2c44f18e2. Guest rtc_cmos registered rtc0; POWERLAB_RTC_ARMED and POWERLAB_SUSPEND_ENTER appeared; kernel logged PM: suspend entry (s2idle) at 2.859583. No PM: suspend exit before bounded probe ended. CI failed. This does not establish that the RTC interrupt was delivered or that the ASUS defect was reproduced.

## Next discriminating experiments
1. Awake RTC alarm control: read alarm configuration and /proc/interrupts before and after alarm expiry; verify actual interrupt delivery without suspend.
2. Compare guest RTC configuration with HPET enabled and disabled (-no-hpet), holding kernel and initramfs constant. Record wakeup settings, serial logs, and outcomes. Do not treat a configuration change as a fix without paired controls.
