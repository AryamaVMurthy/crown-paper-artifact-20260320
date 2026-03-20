# Hardware Profile Sweep

- scenarios: `4`
- evaluated rows: `864432`

## Scenario `nominal`

- `vlm_one_shot` best profile: `measured_cpu_cache_warm`
  latency=`2349.30475` quality=`0.99` speedup_vs_baseline=`2.063372000588685`
- `voice_assistant` best profile: `measured_cpu_cache_warm`
  latency=`357.57315` quality=`0.92` speedup_vs_baseline=`3.1837573962138936`
- `multimodal_rag` best profile: `measured_cpu_cache_warm`
  latency=`2839.828886` quality=`0.9363` speedup_vs_baseline=`2.2044437877444705`

## Scenario `warm_cache`

- `vlm_one_shot` best profile: `doc_modeled_cache_hot`
  latency=`251.473371` quality=`0.9567` speedup_vs_baseline=`19.276353685973373`
- `voice_assistant` best profile: `measured_cpu_cache_warm`
  latency=`342.65015` quality=`0.92` speedup_vs_baseline=`3.32241547537627`
- `multimodal_rag` best profile: `measured_cpu_cache_warm`
  latency=`733.522542` quality=`0.9363` speedup_vs_baseline=`8.534493198983379`

## Scenario `thermal_pressure`

- `vlm_one_shot` best profile: `measured_cpu_cache_warm`
  latency=`2359.966908` quality=`0.99` speedup_vs_baseline=`2.063372001316215`
- `voice_assistant` best profile: `measured_cpu_cache_warm`
  latency=`390.235309` quality=`0.92` speedup_vs_baseline=`3.0300337609890655`
- `multimodal_rag` best profile: `measured_cpu_cache_warm`
  latency=`2883.153204` quality=`0.9363` speedup_vs_baseline=`2.194209845395368`

## Scenario `queue_backlog`

- `vlm_one_shot` best profile: `measured_cpu_cache_warm`
  latency=`2358.997621` quality=`0.99` speedup_vs_baseline=`2.063372001170831`
- `voice_assistant` best profile: `measured_cpu_cache_warm`
  latency=`387.266022` quality=`0.92` speedup_vs_baseline=`3.0429371389571584`
- `multimodal_rag` best profile: `measured_cpu_cache_warm`
  latency=`2879.214629` quality=`0.9363` speedup_vs_baseline=`2.1951274775910425`

