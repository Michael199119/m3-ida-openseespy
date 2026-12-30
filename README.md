# M3 steel-frame fragility study

This repository contains the available OpenSeesPy scripts, model inputs, and consolidated incremental dynamic analysis (IDA) results for six steel moment-frame archetypes subjected to bidirectional ground motions.

## Data

| File | Contents |
| --- | --- |
| `data/Cruces.csv` | 792 first crossings of the three drift thresholds, identified by archetype, record, and excitation configuration. |
| `data/Tablas_2_3_4.csv` | 36 lognormal fragility fits with dispersion, confidence intervals, exceedance probabilities, and normalized intensities. |
| `data/Puntos_IDA.csv` | 16,196 archived IDA run entries with intensity, scale factor, and run status. |
| `data/Cobertura.csv` | Coverage of the archived records. |
| `data/RUN_SUMMARY.txt` | Summary of crossing verification and source inventory. |

## Model inputs and scripts

Each archetype has one top-level folder.

| Archetype | Model files |
| --- | --- |
| [2131](2131/) | OpenSeesPy model inputs and the `refinar.py` and `recuperar.py` entry points. See [launch notes](2131/RUN_INSTRUCTIONS.txt). |
| [2161](2161/) | OpenSeesPy scripts and model inputs. |
| [4131](4131/) | Inputs for the reported model under `Revisado_inputs/` and the H1 variant under `H1/`. |
| [4161](4161/) | OpenSeesPy scripts and model inputs. |
| [6131](6131/) | Nominal-step model files and the reduced-time-step recovery files under `DS3_recovery/`, and the DS2 history inputs under `DS2_history_support/`. The shared history recovery script in `2131/` uses this last folder for 6131. |
| [6161](6161/) | OpenSeesPy scripts and model inputs. |

Use the requirements and launch instructions in each model folder. Record-based runs require the original ground motions from their provider. Place the authorized `Registros.zip` where the runner expects it. The 2131 refinement and recovery scripts also require the original `base.zip` beside the corresponding script. The published CSVs can be inspected separately from these simulation inputs.

The consolidated results for archetype 4131 use `IDA4131_Revisado`. Its numeric inputs are in [4131/Revisado_inputs](4131/Revisado_inputs/). The H1 executable snapshot represents a different variant. Exact reruns of the revised 4131 model require its original executable scripts and run configuration.

The HEB section-interaction calculation is in [postprocessing/heb.py](postprocessing/heb.py).


## Running the Python scripts

See `RUN_INSTRUCTIONS.txt` inside each executable model folder for model-specific settings. Open a terminal in the folder of the model you want to run. Create a local Python 3.12 environment and install the dependencies from that folder. On Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Use `.\.venv\Scripts\python.exe -B` followed by the script and any arguments in the table below. On macOS or Linux, use `python3.12 -m venv .venv` and substitute `.venv/bin/python` for the Windows interpreter path.

| Folder | Script and arguments |
| --- | --- |
| `2161/`, `4131/H1/`, `4161/`, `6131/`, `6161/` | `iniciar.py` to run IDA, `avance.py` to check progress, or `graficar_ida.py` to plot results. |
| `2131/` | `refinar.py` to refine IDA points, `recuperar.py --leer` to inspect saved histories, or `recuperar.py` to recover missing histories. |
| `6131/DS3_recovery/` | `tres.py` to run the three DS3 recovery cases. |
