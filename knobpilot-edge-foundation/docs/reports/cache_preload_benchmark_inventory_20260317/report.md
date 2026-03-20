# Cache and Preload Benchmark Inventory

## Cache Benchmarks

- `fastvlm.cpu` status=`pass` best=`warm_cache` best_speedup_vs_baseline=`1.332956` warm_vs_cold=`1.115323`
- `fastvlm.npu` status=`fail` best=`cold_cache` best_speedup_vs_baseline=`1.008676` warm_vs_cold=`0.996946`
- `gemma1b.cpu` status=`pass` best=`warm_cache` best_speedup_vs_baseline=`8.389624` warm_vs_cold=`1.944220`
- `gemma1b.npu` status=`pass` best=`warm_cache` best_speedup_vs_baseline=`1.043866` warm_vs_cold=`1.023439`
- `gemma270.cpu` status=`pass` best=`warm_cache` best_speedup_vs_baseline=`2.063372` warm_vs_cold=`1.372275`
- `gemma270.npu` status=`pass` best=`nocache` best_speedup_vs_baseline=`1.000000` warm_vs_cold=`1.035907`

## Preload Modes

- `no_preload` workload=`multimodal_rag` first=`6697.407507011292` followup=`6411.653724018084` followup_vs_first=`1.044568`
- `no_preload` workload=`vlm_one_shot` first=`5622.560809017159` followup=`5118.796658993233` followup_vs_first=`1.098415`
- `no_preload` workload=`voice_assistant` first=`671.169` followup=`642.141` followup_vs_first=`1.045205`
- `smart_preload` workload=`multimodal_rag` first=`6626.60604401174` followup=`6676.858592007082` followup_vs_first=`0.992474`
- `smart_preload` workload=`vlm_one_shot` first=`5102.764606999699` followup=`5236.373769992497` followup_vs_first=`0.974484`
- `smart_preload` workload=`voice_assistant` first=`662.2139999999999` followup=`650.719` followup_vs_first=`1.017665`
