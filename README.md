# M3 steel-frame fragility study

This repository contains the available OpenSeesPy scripts, model inputs, and consolidated incremental dynamic analysis (IDA) results for six steel moment-frame archetypes subjected to bidirectional ground motions.

## Data

| File | Contents |
| --- | --- |
| [data/Cruces.csv](data/Cruces.csv) | 792 first crossings of the three drift thresholds, identified by archetype, record, and excitation configuration. |
| [data/Tablas_2_3_4.csv](data/Tablas_2_3_4.csv) | 36 lognormal fragility fits with dispersion, confidence intervals, exceedance probabilities, and normalized intensities. |
| [data/Puntos_IDA.csv](data/Puntos_IDA.csv) | 16,196 archived IDA run entries with intensity, scale factor, and run status. |
| [data/Cobertura.csv](data/Cobertura.csv) | Coverage of the archived records. |
| [data/RUN_SUMMARY.txt](data/RUN_SUMMARY.txt) | Summary of crossing verification and source inventory. |
| [data/Tabla_C2.csv](data/Tabla_C2.csv) | Typical floor, roof and total seismic masses in metric tonnes. |
| [data/Tabla_F2.csv](data/Tabla_F2.csv) | Minimum and maximum dimensionless amplitude factors by archetype and orientation. |
| [data/Tabla_G1.csv](data/Tabla_G1.csv) | Nominal plastic axial and biaxial bending resistances of the five HEB profiles. |
| [data/Figura_8.csv](data/Figura_8.csv) | Paired XY0-to-XY90 changes with 95% percentile bootstrap intervals, in percent. |

## Reproducing the reported results

Run these commands from the repository root in a Python 3.12 environment. The numerical check requires only NumPy. The plotting command also uses SciPy and Matplotlib. Both commands work without the accelerogram archives or OpenSeesPy.

```sh
python -m pip install numpy==2.3.5 scipy==1.17.0 matplotlib==3.10.8
python postprocessing/verify.py
python postprocessing/figures.py figures
```

The plotting command creates a new directory for Figures 8, 12 and 13. To export copies of Tables C2, F2, G1 and the Figure 8 data, run `python postprocessing/verify.py --export tables` with an unused directory name.

- **Tables 2–4.** The check interpolates each recorded bracket against `Puntos_IDA.csv` and verifies all 36 fits using 22 crossings per fit. The median is the geometric mean. The dispersion is the population standard deviation of log intensities. The approximate 95% interval is the median multiplied by exp(±1.96 β/√22). Probabilities and ratios use the unrounded estimates and the reference ordinate `Sa_ref`. The `V9_*` fields contain display values. Two DS1 probabilities that round to 100.00% appear as `>99.99%`.
- **Figure 8.** Pair the two orientations by RSN. Report 100 times the geometric mean of the XY90/XY0 ratios minus 100. The calculation resamples 22 paired records with replacement 10,000 times, with ascending RSNs and NumPy seed 4782542. The interval uses the 2.5th and 97.5th percentiles.
- **Figures 12 and 13.** The curves use the same lognormal fits as Table 2 for XY0 and XY90, respectively.
- **Table C2.** Each diaphragm mass is checked against the summed nodal masses. The total uses unrounded level masses, counted once per level. The mass files already contain the assigned masses. Adding a separate slab contribution to them would double count it. These files do not itemize the original load takeoff.
- **Table F2.** Extrema use the `Factor` column across all 16,196 archived entries, including runs stopped at a limit. These factors differ from the reference factors in Table F1.
- **Table G1.** [heb.py](postprocessing/heb.py) integrates the fiber forces using the section geometry in each model folder and a nominal yield stress of 248.21128 MPa (248.21 MPa in the paper). The interaction index uses a 0.5° increment over 0° to 90° for absolute axial load ratios below one.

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

For new dynamic analyses, place the authorized `Registros.zip` in each model folder. Archetype 2131 also requires the original `base.zip`. The repository does not distribute those archives.

For 4131, all 132 reported crossings can be interpolated from the `IDA4131_H1` entries in the inventory. The [current 4131 parameters](4131/parametros.csv) match the [archived H1 parameter file](https://github.com/MichaelRodriguezRomero/m3-ida-openseespy/blob/5d9726b9b67b17e310443fe6e5f5458ef7604103/4131/H1/parametros.csv). The separate historical `Revisado_inputs` folder contains different beam parameters. The [6131 DS3 recovery scripts](https://github.com/MichaelRodriguezRomero/m3-ida-openseespy/tree/5d9726b9b67b17e310443fe6e5f5458ef7604103/6131/DS3_recovery) are also archived.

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
