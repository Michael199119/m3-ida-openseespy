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

### Simulation inputs and reproducibility

Follow the same setup procedure for all six archetypes. Obtain the original ground-motion records from their providers and consult the [archived reproduction notes](https://github.com/MichaelRodriguezRomero/m3-ida-openseespy/blob/f9b946b25d7974c86efe12e84559363daa40ce91/README.md#simulation-inputs) for model-specific inputs and run configurations. The consolidated IDA results are available in [data/](data/).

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
