# Hardware Profile Sweep

- scenarios: `4`
- evaluated rows: `1344672`

## Scenario `nominal`

- `vlm_one_shot` best profile: `doc_modeled_cache_hot`
  latency=`4750.539849` quality=`0.99` speedup_vs_baseline=`1.0204081632996738`
- `voice_assistant` best profile: `doc_modeled_cache_hot`
  latency=`653.117325` quality=`0.92` speedup_vs_baseline=`1.743065322911163`
- `multimodal_rag` best profile: `doc_modeled_cache_hot`
  latency=`5672.49797` quality=`0.9363` speedup_vs_baseline=`1.1036131135010347`

## Scenario `warm_cache`

- `vlm_one_shot` best profile: `doc_modeled_cache_hot`
  latency=`251.473371` quality=`0.9567` speedup_vs_baseline=`19.276353685973373`
- `voice_assistant` best profile: `doc_modeled_cache_hot`
  latency=`638.5674` quality=`0.92` speedup_vs_baseline=`1.7827815215747`
- `multimodal_rag` best profile: `doc_modeled_cache_hot`
  latency=`1158.881567` quality=`0.9363` speedup_vs_baseline=`5.401969730354681`

## Scenario `thermal_pressure`

- `vlm_one_shot` best profile: `doc_modeled_cache_hot`
  latency=`4772.099849` quality=`0.99` speedup_vs_baseline=`1.0204081632995186`
- `voice_assistant` best profile: `doc_modeled_cache_hot`
  latency=`696.127325` quality=`0.92` speedup_vs_baseline=`1.6985774276279129`
- `multimodal_rag` best profile: `doc_modeled_cache_hot`
  latency=`5737.06797` quality=`0.9363` speedup_vs_baseline=`1.1026962167924255`

## Scenario `queue_backlog`

- `vlm_one_shot` best profile: `doc_modeled_cache_hot`
  latency=`4770.139849` quality=`0.99` speedup_vs_baseline=`1.0204081632995325`
- `voice_assistant` best profile: `doc_modeled_cache_hot`
  latency=`692.217325` quality=`0.92` speedup_vs_baseline=`1.7023933357923398`
- `multimodal_rag` best profile: `doc_modeled_cache_hot`
  latency=`5731.19797` quality=`0.9363` speedup_vs_baseline=`1.102778717308905`

