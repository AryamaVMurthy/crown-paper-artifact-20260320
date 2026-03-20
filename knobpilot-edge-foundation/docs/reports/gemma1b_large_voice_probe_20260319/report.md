# Live Scheduler Streams

- status: `pass`
- policy count: `3`
- failing policy count: `3`
- stream length: `1`

## static_retained_voice

- status: `fail`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy static_retained_voice selected manifest voice-assistant-hybrid-small for step step-001-voice-cold, and the device run failed with status error: Command failed with rc=1: adb install -r /home/aryamavmurthy/work/VLM_App/android-app/app/build/outputs/apk/debug/app-debug.apk
See log: /home/aryamavmurthy/work/VLM_App/android-app/app/build/outputs/apk/debug/install_app_debug.log`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`error` predicted_ms=`696.864` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## static_large_gemma1b_npu

- status: `fail`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy static_large_gemma1b_npu selected manifest voice-assistant-npu-large for step step-001-voice-cold, and the device run failed with status error: Command failed with rc=1: adb install -r /home/aryamavmurthy/work/VLM_App/android-app/app/build/outputs/apk/debug/app-debug.apk
See log: /home/aryamavmurthy/work/VLM_App/android-app/app/build/outputs/apk/debug/install_app_debug.log`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-npu-large` bundle=`serial` status=`error` predicted_ms=`4758.787` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## static_large_gemma1b_cpu

- status: `fail`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy static_large_gemma1b_cpu selected manifest voice-assistant-cpu-large for step step-001-voice-cold, and the device run failed with status error: Command failed with rc=1: adb install -r /home/aryamavmurthy/work/VLM_App/android-app/app/build/outputs/apk/debug/app-debug.apk
See log: /home/aryamavmurthy/work/VLM_App/android-app/app/build/outputs/apk/debug/install_app_debug.log`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-cpu-large` bundle=`serial` status=`error` predicted_ms=`3167.5908` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

