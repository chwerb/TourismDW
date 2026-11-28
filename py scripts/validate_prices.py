"""Audit numeric prices and flight fields without modifying source files."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
from collections import Counter


def number(value):
    try:
        n = Decimal(value.strip())
        return n if n.is_finite() else None
    except (InvalidOperation, AttributeError, ValueError):
        return None


def positive(value, integer=False):
    n = number(value)
    return n is not None and n > 0 and (not integer or n == n.to_integral_value())


def audit(source, kind, output=None):
    counts = Counter()
    with open(source, encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        rejected = []
        for row in reader:
            counts['rows'] += 1
            reasons = []
            if kind == 'hotel':
                lo, hi = number(row['min']), number(row['max'])
                if lo is None or lo <= 0:
                    reasons.append('invalid_min_price')
                if hi is None or lo is None or hi < lo:
                    reasons.append('invalid_max_price')
            else:
                for column in ('price', 'common_duration', 'flights_per_week'):
                    if not positive(row[column], integer=column != 'price'):
                        reasons.append('invalid_' + column)
                for column in ('iata_from', 'iata_to'):
                    if len(row[column].strip()) != 3:
                        reasons.append('invalid_' + column)
            if reasons:
                counts['rejected_rows'] += 1
                counts.update(reasons)
                if output:
                    rejected.append({**row, 'RejectReason': ';'.join(reasons)})
            else:
                counts['valid_rows'] += 1
        if output:
            with open(output, 'w', encoding='utf-8-sig', newline='') as out:
                writer = csv.DictWriter(out, fieldnames=reader.fieldnames + ['RejectReason'])
                writer.writeheader()
                writer.writerows(rejected)
    return dict(counts)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('kind', choices=['hotel', 'flight'])
    p.add_argument('source')
    p.add_argument('--output', help='Optional rejected rows CSV')
    a = p.parse_args()
    print(audit(a.source, a.kind, a.output))
