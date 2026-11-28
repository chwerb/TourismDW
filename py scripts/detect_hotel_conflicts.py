"""Export all records sharing a hotel identifier; do not choose a winner."""
import argparse
import csv
from collections import Counter


def hotel_key(value):
    try:
        number = int(value.strip())
        return number if -(2**63) <= number < 2**63 else None
    except (ValueError, AttributeError):
        return None


def audit(source, target):
    with open(source, encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)
    counts = Counter(hotel_key(row['hotelid']) for row in rows)
    conflicts = {k for k, n in counts.items() if k is not None and n > 1}
    rejected = [row for row in rows if hotel_key(row['hotelid']) in conflicts]
    with open(target, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields + ['ConflictCount'])
        writer.writeheader()
        for row in rejected:
            writer.writerow({**row, 'ConflictCount': counts[hotel_key(row['hotelid'])]})
    return {'rows': len(rows), 'conflicting_ids': len(conflicts),
            'conflicting_rows': len(rejected), 'invalid_ids': counts[None]}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source')
    p.add_argument('output')
    args = p.parse_args()
    print(audit(args.source, args.output))
