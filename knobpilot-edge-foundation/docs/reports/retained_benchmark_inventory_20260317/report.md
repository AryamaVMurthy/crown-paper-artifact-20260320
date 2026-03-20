# Retained Benchmark Inventory

## Status Snapshots

- live acceptance: `pass`
- live device status: `pass`
- holdout acceptance: `pass`
- holdout device status: `pass`

## Cache And Preload

- cache run count: `6`
- preload row count: `6`

## GQA

- row count: `50`
- accuracy: `0.640000`
- mean latency ms: `157.641844`
- p50 latency ms: `133.120677`
- p95 latency ms: `214.440730`

## Measured Bundle

- acceptance: `pass`
- pass count: `15`
- fail count: `0`
- simulator latency MAPE: `4.038019613324152`
- simulator memory MAPE: `0.5474547726408432`
- simulator sample count: `18`
- workload comparison rows: `3`

## Warm And Reset

- FastVLM warm best: `vlm-one-shot-cpu-small` speedup=`0.9629835896901878`
- Voice warm best: `voice-assistant-hybrid-small` speedup=`0.9912171072607496`
- FastVLM reset best: `vlm-one-shot-npu-small` mean_latency_ms=`5637.013664803817`

## Scheduler Policies

- `scheduler_support_cache_aware` status=`pass` steps=`4` latency_ms=`17630.4598` regret_ms=`0.0`
- `scheduler_support_cache_oblivious` status=`pass` steps=`4` latency_ms=`17697.5534` regret_ms=`0.0`
- `scheduler_support_oblivious` status=`fail` steps=`1` latency_ms=`0.0` regret_ms=`0.0`
- `static_isolated_best` status=`fail` steps=`4` latency_ms=`12426.5781` regret_ms=`0.0`

## Hardware Profiles

- scenario=`nominal` workload=`multimodal_rag` best_speedup_vs_baseline=`2.2044437877444705` profile=`measured_cpu_cache_warm`
- scenario=`nominal` workload=`vlm_one_shot` best_speedup_vs_baseline=`2.063372000588685` profile=`measured_cpu_cache_warm`
- scenario=`nominal` workload=`voice_assistant` best_speedup_vs_baseline=`3.1837573962138936` profile=`measured_cpu_cache_warm`
- scenario=`queue_backlog` workload=`multimodal_rag` best_speedup_vs_baseline=`2.1951274775910425` profile=`measured_cpu_cache_warm`
- scenario=`queue_backlog` workload=`vlm_one_shot` best_speedup_vs_baseline=`2.063372001170831` profile=`measured_cpu_cache_warm`
- scenario=`queue_backlog` workload=`voice_assistant` best_speedup_vs_baseline=`3.0429371389571584` profile=`measured_cpu_cache_warm`
- scenario=`thermal_pressure` workload=`multimodal_rag` best_speedup_vs_baseline=`2.194209845395368` profile=`measured_cpu_cache_warm`
- scenario=`thermal_pressure` workload=`vlm_one_shot` best_speedup_vs_baseline=`2.063372001316215` profile=`measured_cpu_cache_warm`
- scenario=`thermal_pressure` workload=`voice_assistant` best_speedup_vs_baseline=`3.0300337609890655` profile=`measured_cpu_cache_warm`
- scenario=`warm_cache` workload=`multimodal_rag` best_speedup_vs_baseline=`8.534493198983379` profile=`measured_cpu_cache_warm`
- scenario=`warm_cache` workload=`vlm_one_shot` best_speedup_vs_baseline=`19.276353685973373` profile=`doc_modeled_cache_hot`
- scenario=`warm_cache` workload=`voice_assistant` best_speedup_vs_baseline=`3.32241547537627` profile=`measured_cpu_cache_warm`

## Workload Comparisons

- workload=`vlm_one_shot` latency_speedup=`1.0` candidate=`vlm-one-shot-cpu-small`
- workload=`voice_assistant` latency_speedup=`1.6720317126474598` candidate=`voice-assistant-hybrid-small`
- workload=`multimodal_rag` latency_speedup=`1.2490644701911413` candidate=`multimodal-rag-mixed-cpu`
