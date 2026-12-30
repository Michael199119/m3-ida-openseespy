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

Each archetype has one top-level folder.

| Archetype | Model files |
| --- | --- |
| [2131](2131/) | OpenSeesPy model inputs and the `refinar.py` and `recuperar.py` entry points. See [launch notes](2131/LEER_PRIMERO.txt). |
| [2161](2161/) | OpenSeesPy scripts and model inputs. |
| [4131](4131/) | Inputs for the reported model under `Revisado_inputs/` and the H1 variant under `H1/`. |
| [4161](4161/) | OpenSeesPy scripts and model inputs. |
| [6131](6131/) | Nominal-step model files and the reduced-time-step recovery files under `DS3_recovery/`. |
| [6161](6161/) | OpenSeesPy scripts and model inputs. |

Use the requirements and launch instructions in each model folder. Record-based runs require the original ground motions from their provider. Place the authorized `Registros.zip` where the runner expects it. The 2131 refinement and recovery scripts also require the original `base.zip` beside the corresponding script. The published CSVs can be inspected separately from these simulation inputs.

The consolidated results for archetype 4131 use `IDA4131_Revisado`. Its numeric inputs are in [4131/Revisado_inputs](4131/Revisado_inputs/). The H1 executable snapshot represents a different variant. Exact reruns of the revised 4131 model require its original executable scripts and run configuration.

The HEB section-interaction calculation is in [postprocessing/heb.py](postprocessing/heb.py).
