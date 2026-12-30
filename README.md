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

Each archetype has one top-level folder with the same 16 filenames. Shared helpers and additional model checks are in [support/](support/). Keep that folder next to the archetype folders when running the scripts.

| Archetype | Model files |
| --- | --- |
| [2131](2131/) | OpenSeesPy scripts, model inputs, and [run instructions](2131/RUN_INSTRUCTIONS.txt). |
| [2161](2161/) | OpenSeesPy scripts, model inputs, and [run instructions](2161/RUN_INSTRUCTIONS.txt). |
| [4131](4131/) | OpenSeesPy scripts, model inputs, and [run instructions](4131/RUN_INSTRUCTIONS.txt). |
| [4161](4161/) | OpenSeesPy scripts, model inputs, and [run instructions](4161/RUN_INSTRUCTIONS.txt). |
| [6131](6131/) | OpenSeesPy scripts, model inputs, and [run instructions](6131/RUN_INSTRUCTIONS.txt). |
| [6161](6161/) | OpenSeesPy scripts, model inputs, and [run instructions](6161/RUN_INSTRUCTIONS.txt). |

Use the requirements and launch instructions in each model folder. Record-based runs require the original ground motions from their provider. Place the authorized `Registros.zip` where the runner expects it. For archetype 2131, the archived refinement workflow also requires the original `base.zip`. The default input, `2131/parametros.csv`, corresponds to the reported crossings. The published CSVs can be inspected separately from these simulation inputs.

The six model folders share the same layout and retain their archived parameter sets. The consolidated results for 4131 use `IDA4131_Revisado`. Its inputs and the reduced-step 6131 DS3 recovery files are preserved in the [previous deposit](https://github.com/Michael199119/m3-ida-openseespy/tree/5d9726b9b67b17e310443fe6e5f5458ef7604103). The available 4131 scripts describe a separate configuration. An exact rerun of the reported revised 4131 model requires its original executable scripts and run configuration.

The HEB section-interaction calculation is in [postprocessing/heb.py](postprocessing/heb.py). The pre-run checks generate their verification tables when executed. Archived component checks and stand-alone figure scripts are available in the [earlier deposit](https://github.com/Michael199119/m3-ida-openseespy/tree/5d9726b9b67b17e310443fe6e5f5458ef7604103).


## Running the Python scripts

The same `RUN_INSTRUCTIONS.txt` is provided in all six archetype folders. Use a fresh copy for a new run. Older output directories retain their original input fingerprint and can be inspected using the corresponding archived version. Open a terminal in the folder of the model you want to run. Create a local Python 3.12 environment and install the dependencies from that folder. On Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Use `.\.venv\Scripts\python.exe -B` followed by the script and any arguments in the table below. On macOS or Linux, use `python3.12 -m venv .venv` and substitute `.venv/bin/python` for the Windows interpreter path.

| Command in any archetype folder | Purpose |
| --- | --- |
| `python -B iniciar.py` | Start the archived analysis workflow. |
| `python -B avance.py` | Check progress or crossing status. |
