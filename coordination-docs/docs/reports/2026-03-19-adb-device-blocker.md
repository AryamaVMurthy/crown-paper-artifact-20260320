# ADB Device Blocker for Gemma1B Large Live Runs

**Date:** March 19, 2026

## Summary

The next-stage live `Gemma1B` large-workload runs are currently blocked by a host-to-device USB / adb connectivity failure, not by a scheduler bug and not by a measured workload failure.

## Evidence

### Before the failure

An earlier `adb devices` check in this session showed:

- serial: `b360f38e`

### During live probe

The first direct voice probe failed while trying to install the Whisper instrumentation APK:

- `adb install -r .../app-debug.apk`
- captured message: `adb: no devices/emulators found`

### Reproduction after failure

All direct adb probes reproduced the same issue:

- `adb shell pm list instrumentation` -> `adb: no devices/emulators found`
- `adb install -r ...app-debug.apk` -> `adb: no devices/emulators found`
- `adb devices -l` -> empty attached-device list
- `lsusb` -> Qualcomm device no longer present on the USB bus

### Host kernel evidence

`dmesg` shows the Qualcomm device disconnecting and then failing enumeration:

- `usb 3-1: USB disconnect, device number 20`
- repeated `device descriptor read/64, error -71`
- `usb usb3-port1: unable to enumerate USB device`

This is the strongest root-cause evidence available in the current environment.

### Sysfs and recovery-path evidence

The upstream USB port object still exists in sysfs:

- `/sys/bus/usb/devices/3-0:1.0/usb3-port1`

It exposes the expected port control files:

- `disable`
- `power/control`
- `state`

However:

- the failed device node `/sys/bus/usb/devices/3-1` is absent
- the recovery knobs are root-owned in sysfs
- `sudo -n true` fails because a password is required in this environment

One safe non-root re-enumeration attempt was made:

- `udevadm trigger --action=change /sys/bus/usb/devices/3-0:1.0/usb3-port1`

That had no effect:

- `lsusb` still did not show the Qualcomm device
- `adb devices -l` remained empty
- no new successful attach appeared in the kernel log

## Interpretation

The blocker is at the physical USB / host-controller layer:

- the device was previously visible
- adb then lost it
- the kernel can no longer enumerate it reliably
- the remaining host-side port reset controls require root or a physical replug

This means:

- no fresh live `Gemma1B` large-workload numbers can be claimed honestly right now
- the scheduler and runner work completed in this slice remains valid
- the paper should remain frozen until the device comes back and the large-workload closures are rerun

## Corrective Action

Before rerunning the large `Gemma1B` probes:

1. restore stable USB connectivity for the Qualcomm device
2. verify `adb devices -l` shows serial `b360f38e`
3. verify `adb shell pm list instrumentation` works again
4. rerun:
   - `--policy-family gemma1b_large_voice_probe --scenario voice_repeat_hot`
   - `--policy-family gemma1b_large_rag_probe --scenario rag_repeat_hot`

Only after those live runs pass should the paper be updated with any new `Gemma1B` large-workload claims.
