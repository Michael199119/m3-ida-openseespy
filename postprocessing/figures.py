"""Render Figures 8, 12 and 13 from the consolidated first crossings."""
import argparse
from pathlib import Path

import matplotlib as mpl
import numpy as np
from scipy.special import ndtr

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter

if __package__:
    from .verify import CASES, DRIFTS, MODELS, check_fits, crossings, inventory, orientation
else:
    from verify import CASES, DRIFTS, MODELS, check_fits, crossings, inventory, orientation

COLORS = ("#006ab4", "#008644", "#d5102e")
LABELS = ("DS1 (1.2%)", "DS2 (2.5%)", "DS3 (4.5%)")


def paired_plot(logs, output):
    estimates = {(m, ds): tuple(map(float, values))
                 for m, ds, _, *values in orientation(logs)[1:]}
    fig, axes = plt.subplots(1, 3, figsize=(7.1, 2.85), sharey=True)
    fig.subplots_adjust(left=.067, bottom=.185, top=.9, right=.99, wspace=.066)
    for j, (ax, ds) in enumerate(zip(axes, DRIFTS)):
        ax.set_title(LABELS[j], weight="bold", fontsize=11, pad=5)
        ax.set_yticks(range(6), MODELS)
        ax.set_ylim(5.53, -.55)
        ax.set_xlim(-22, 22)
        ax.set_xticks(range(-20, 21, 10))
        ax.tick_params(pad=2)
        ax.axvline(0, ls="--", lw=.85, color="#555555")
        ax.grid(axis="y", color="#e4e4e4", lw=.58)
        ax.set_axisbelow(True)
        for i, model in enumerate(MODELS):
            est, low, high = estimates[model, ds]
            ax.errorbar(est, i, xerr=[[est-low], [high-est]], fmt="o", ms=4.45,
                        lw=1.2, capsize=3.2, markeredgewidth=.9, color=COLORS[j])
    fig.text(.53, .028, "Change in crossing intensity from XY0 to XY90 (%)",
             ha="center", fontsize=10.9)
    fig.savefig(output / "Figura_08.png", dpi=500)
    plt.close(fig)


def fragility_plot(logs, case, number, output):
    fig, axes = plt.subplots(3, 2, figsize=(7.5, 9), sharex=True, sharey=True)
    fig.subplots_adjust(left=.115, bottom=.132, top=.969, right=.975,
                        wspace=.14, hspace=.245)
    for panel, model, ax in zip("abcdef", MODELS, axes.flat):
        ax.set_title(f"({panel}) {model} · {case}", weight="bold", fontsize=11.2, pad=5)
        ax.set_xlim(0, 3)
        ax.set_ylim(0, 1.02)
        ax.set_xticks(np.arange(0, 3.01, .5))
        ax.set_yticks(np.arange(0, 1.01, .2))
        ax.xaxis.set_major_formatter(FormatStrFormatter("%.1f"))
        ax.yaxis.set_major_formatter(FormatStrFormatter("%.1f"))
        ax.grid(color="#e6e6e6", lw=.55)
        ax.set_axisbelow(True)
        ax.tick_params(pad=3, labelsize=10.1)
        for j, (ds, style) in enumerate(zip(DRIFTS, ("-", "--", "-."))):
            values = logs[model, case, ds]
            mu, beta = values.mean(), values.std(ddof=0)
            x = np.sort(np.r_[np.linspace(.0001, 3, 1600), np.exp(mu)])
            y = ndtr((np.log(x) - mu) / beta)
            ax.plot(x, y, color=COLORS[j], lw=1.9, ls=style, label=LABELS[j])
    fig.text(.027, .55, "Exceedance probability", rotation=90, va="center", fontsize=12.3)
    fig.text(.54, .069, r"$S_a(T_x, 5\%)$ (g)", ha="center", fontsize=12.4)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="lower center",
               bbox_to_anchor=(.54, .004), ncol=3, frameon=False,
               fontsize=11, handlelength=2.5)
    fig.savefig(output / f"Figura_{number}_{case}.png", dpi=450)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for the three PNG files")
    args = parser.parse_args()
    peaks, _ = inventory()
    logs = crossings(peaks)
    check_fits(logs)
    args.output.mkdir(parents=True, exist_ok=False)
    mpl.rcParams.update({"font.family": ["Liberation Serif", "DejaVu Serif"],
                         "font.size": 10.5, "mathtext.fontset": "stix",
                         "axes.linewidth": .72, "xtick.major.size": 3, "ytick.major.size": 3})
    paired_plot(logs, args.output)
    for number, case in enumerate(CASES, 12):
        fragility_plot(logs, case, number, args.output)


if __name__ == "__main__":
    main()
