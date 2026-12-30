# M3 steel-frame fragility study

This repository contains the available OpenSeesPy scripts, model inputs, and consolidated incremental dynamic analysis (IDA) results for six steel moment-frame archetypes subjected to bidirectional ground motions.

## Data

| File | Contents |
| --- | --- |
| `data/Cruces.csv` | 792 first crossings of the three drift thresholds, identified by archetype, record, and excitation configuration. |
| `data/Tablas_2_3_4.csv` | 36 lognormal fragility fits with dispersion, confidence intervals, exceedance probabilities, and normalized intensities. |
| `data/Puntos_IDA.csv` | 16,196 archived IDA run entries with intensity, scale factor, and run status. |
| `data/Cobertura.csv` | Coverage of the archived records. |

## Model inputs and scripts

The model folders contain archived OpenSeesPy source files, numeric inputs, and available launch scripts. Use the requirements file in each model folder. For record-based runs, obtain the original ground motions from their provider and place the authorized `Registros.zip` where the runner expects it. The original acceleration time series are excluded from this repository.

The consolidated results for archetype 4131 use `IDA4131_Revisado`. Its archived numeric inputs are in `4131_Revisado_inputs/`. The executable snapshot in `4131_H1/` is a different variant. Exact reruns of the revised 4131 model require the original executable scripts and run configuration.

The `2131_refined/` and `2131_recovery/` folders include archived refinement and recovery scripts. The 6131 reduced-time-step recovery scripts are stored separately from the nominal-step scripts. The HEB section-interaction calculation is in `postprocessing/heb.py`.
