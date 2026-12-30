"""Verify archived IDA results and reproduce the supplementary tables."""
import argparse
import csv
import json
import math
from collections import defaultdict
from itertools import product
from pathlib import Path
from statistics import NormalDist

import numpy as np

if __package__:
    from .heb import evaluate
else:
    from heb import evaluate

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
MODELS = ("2131", "2161", "4131", "4161", "6131", "6161")
CASES = ("XY0", "XY90")
DRIFTS = {"DS1": 0.012, "DS2": 0.025, "DS3": 0.045}


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def check(condition, context):
    if not condition:
        raise ValueError(f"Mismatch: {context}")


def inventory():
    peaks = defaultdict(list)
    factors = defaultdict(list)
    for row in read_csv(DATA / "Puntos_IDA.csv"):
        m, case = row["Marco"], row["Caso"]
        factor = float(row["Factor"])
        check(math.isfinite(factor) and factor > 0, (m, case, factor))
        factors[m, case].append(factor)
        key = m, case, int(row["RSN"]), round(float(row["Sa_g"]), 9)
        peaks[key].append(float(row["Pico"]))
    check(set(factors) == set(product(MODELS, CASES)), "inventory groups")
    check(sum(map(len, factors.values())) == 16196, "run count")
    table = [["Configuration", *MODELS]]
    for case in CASES:
        for label, func in [("Min.", min), ("Max.", max)]:
            values = [f"{func(factors[m, case]):.3f}" for m in MODELS]
            table.append([f"{case} – {label}", *values])
    return peaks, table


def crossings(peaks):
    # Multiple archived runs can share an intensity. Check all candidate brackets.
    samples = defaultdict(dict)
    for row in read_csv(DATA / "Cruces.csv"):
        m, case, ds = row["Marco"], row["Caso"], row["DS"]
        rsn = int(row["RSN"])
        lo, hi, sa = (float(row[k]) for k in ("Inferior_g", "Superior_g", "Cruce_g"))
        d = DRIFTS[ds]
        low = peaks[m, case, rsn, round(lo, 9)]
        high = peaks[m, case, rsn, round(hi, 9)]
        matches = any(
            a < d <= b and abs(lo + (hi - lo) * (d - a) / (b - a) - sa) < 1e-10
            for a, b in product(low, high)
        )
        check(0 < lo <= sa <= hi and lo < hi and matches, (m, case, ds, rsn))
        group = samples[m, case, ds]
        check(rsn not in group, ("duplicate", m, case, ds, rsn))
        group[rsn] = sa
    check(set(samples) == set(product(MODELS, CASES, DRIFTS)), "crossing groups")
    ids = sorted(next(iter(samples.values())))
    check(len(ids) == 22 and all(sorted(s) == ids for s in samples.values()), "RSNs")
    return {key: np.log([s[i] for i in ids]) for key, s in samples.items()}


def check_fits(logs):
    seen = set()
    for row in read_csv(DATA / "Tablas_2_3_4.csv"):
        key = row["Marco"], row["Caso"], row["DS"]
        check(key not in seen and int(row["n"]) == 22, key)
        seen.add(key)
        values = logs[key]
        mu, beta = values.mean(), values.std(ddof=0)
        median = math.exp(mu)
        ref = float(row["Sa_ref"])
        prob = 100 * NormalDist(mu, beta).cdf(math.log(ref))
        margin = 1.96 * beta / math.sqrt(len(values))
        computed = dict(Mediana_g=median, Beta=beta, P_pct=prob, Razon=median / ref,
                        IC_inf=math.exp(mu - margin), IC_sup=math.exp(mu + margin))
        for name, value in computed.items():
            check(abs(float(row[name]) - value) < 1e-10, (key, name))
        pct = f"{prob:.2f}%"
        display = dict(V9_med=f"{median:.3f}", V9_beta=f"{beta:.3f}",
                       V9_P=">99.99%" if pct == "100.00%" else pct,
                       V9_razon=f"{median / ref:.3f}", Control="OK")
        for name, value in display.items():
            check(row[name] == value, (key, name, row[name], value))
    check(seen == set(logs), "fit coverage")


def orientation(logs):
    rows = [["Marco", "DS", "n", "Change_pct", "CI_low_pct", "CI_high_pct"]]
    ids = np.random.default_rng(4782542).integers(0, 22, size=(10000, 22))
    for ds, m in product(DRIFTS, MODELS):
        diff = logs[m, "XY90", ds] - logs[m, "XY0", ds]
        change = 100 * np.expm1(diff.mean())
        boot = 100 * np.expm1(diff[ids].mean(axis=1))
        low, high = np.percentile(boot, [2.5, 97.5])
        rows.append([m, ds, "22", *(f"{x:.6f}" for x in (change, low, high))])
    return rows


def model_tables():
    masses = [["Marco", "Stories", "Typical_floor_t", "Roof_t", "Total_t"]]
    profiles = {}
    for m in MODELS:
        folder = ROOT / m
        levels = [a[0] for a in json.loads((folder / "masas.json").read_text())]
        nodes = json.loads((folder / "nodal.json").read_text())
        check(len(levels) == int(m[0]) and len(set(levels[:-1])) == 1, m)
        for i, mass in enumerate(levels, 1):
            total = math.fsum(v for k, v in nodes.items() if int(k) // 100 == i)
            check(abs(total - mass) < 1e-8, ("diaphragm", m, i))
        masses.append([m, str(len(levels)), f"{levels[0]:.3f}",
                       f"{levels[-1]:.3f}", f"{math.fsum(levels):.3f}"])
        section, = (r for r in read_csv(folder / "geometria.csv")
                    if r["Perfil"].startswith("HEB"))
        geometry = {k: float(section[k]) for k in ("d", "b", "tw", "tf", "r")}
        name = section["Perfil"]
        check(profiles.setdefault(name, geometry) == geometry, name)
    capacities = [["HEB", "P0_kN", "Mpy_kNm", "Mpz_kNm"]]
    for name, geometry in sorted(profiles.items()):
        zero = np.zeros(1)
        result = evaluate(geometry, zero, zero, zero)
        capacities.append([name, *(f"{x:.2f}" for x in result[:3])])
    return masses, capacities


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", type=Path, help="also write calculated tables to a new directory")
    args = parser.parse_args()
    peaks, factors = inventory()
    logs = crossings(peaks)
    check_fits(logs)
    masses, capacities = model_tables()
    outputs = {"Tabla_F2.csv": factors, "Figura_8.csv": orientation(logs),
               "Tabla_C2.csv": masses, "Tabla_G1.csv": capacities}
    if args.export:
        args.export.mkdir(parents=True, exist_ok=False)
    for name, rows in outputs.items():
        if args.export:
            with (args.export / name).open("w", newline="", encoding="utf-8") as out:
                csv.writer(out, lineterminator="\n").writerows(rows)
        with (DATA / name).open(encoding="utf-8-sig", newline="") as src:
            check(list(csv.reader(src)) == rows, name)
    print("Verified 16,196 run entries, 792 interpolated crossings, 36 fits, "
          "Tables C2/F2/G1 and 18 paired orientation comparisons.")


if __name__ == "__main__":
    main()
