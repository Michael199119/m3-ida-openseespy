"""Plot archived and computed IDA points for archetype 2131."""
import argparse
import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from avance import MODEL_DIR, output_directory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--salida', type=Path, default=output_directory())
    args = parser.parse_args()
    source_path = args.salida / 'curvas.csv'
    if not source_path.is_file():
        parser.exit(1, 'No curve table found. Run iniciar.py --estado first.\n')

    curves = defaultdict(list)
    with source_path.open(encoding='utf-8-sig', newline='') as source:
        for row in csv.DictReader(source):
            key = row['caso'], row['RSN']
            curves[key].append((float(row['Sa_g']), float(row['deriva_pct'])))
    if not curves:
        parser.exit(1, 'The curve table does not contain IDA points.\n')

    figure, axes = plt.subplots(1, 2, figsize=(10, 4), sharex=True, sharey=True,
                                constrained_layout=True)
    for axis, orientation in zip(axes, ('XY0', 'XY90')):
        for (case, _), points in curves.items():
            if case == orientation:
                intensities, drifts = zip(*sorted(points))
                axis.plot(drifts, intensities, color='#526977', linewidth=0.8, alpha=0.65)
        for threshold in (1.2, 2.5, 4.5):
            axis.axvline(threshold, linestyle='--', color='#999999', linewidth=0.8)
        axis.set(title=orientation, xlabel='Maximum interstory drift (%)',
                 xlim=(0, None), ylim=(0, None))
    axes[0].set_ylabel('Spectral acceleration at Tx (g)')
    figure.suptitle('Archetype 2131')
    output = MODEL_DIR / 'Graficas_IDA' / datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    output.mkdir(parents=True)
    for extension in ('png', 'pdf'):
        figure.savefig(output / f'IDA.{extension}', dpi=600)
    plt.close(figure)
    print(output)


if __name__ == '__main__':
    main()
