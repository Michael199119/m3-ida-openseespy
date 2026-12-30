"""Report the current threshold brackets for archetype 2131."""
import argparse
import csv
from pathlib import Path

MODEL_DIR = Path(__file__).resolve().parent


def output_directory():
    """Use the standard output directory and support existing refinement runs."""
    legacy = MODEL_DIR / 'refinados'
    current = MODEL_DIR / 'resultados'
    if not (current / 'huella.txt').is_file() and (legacy / 'huella.txt').is_file():
        return legacy
    return current


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--salida', type=Path, default=output_directory())
    args = parser.parse_args()
    path = args.salida / 'cruces.csv'
    if not path.is_file():
        parser.exit(1, 'No crossing table found. Run iniciar.py --estado first.\n')
    with path.open(encoding='utf-8-sig', newline='') as source:
        rows = list(csv.DictReader(source))
    accepted = sum(row['control'] == 'cumple' for row in rows)
    print(f'{accepted}/{len(rows)} brackets meet the 1% width criterion.')
    print(f'{len(rows) - accepted} brackets pending. Source: {path}')


if __name__ == '__main__':
    main()
