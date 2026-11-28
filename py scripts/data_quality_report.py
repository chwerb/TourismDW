"""Summarize raw dataset quality; does not query the final SQL warehouse."""
import argparse
import csv
import json
from pathlib import Path
from collections import Counter
from detect_hotel_conflicts import hotel_key
from validate_prices import audit as audit_prices
from check_encoding import audit as audit_encoding


def build_report(hotels, prices, flights, cities):
    with open(hotels, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    ids = Counter(hotel_key(row['hotelid']) for row in rows)
    report = {
        'scope': 'Raw CSV audit, not final warehouse counts',
        'hotels': {'rows': len(rows), 'distinct_valid_hotel_ids': len(ids) - (None in ids),
                   'conflicting_ids': sum(n > 1 for k, n in ids.items() if k is not None),
                   'conflicting_rows': sum(n for k, n in ids.items() if k is not None and n > 1),
                   'invalid_ids': ids[None],
                   'currency_counts': dict(Counter(r['curr'].strip().upper() or '(missing)' for r in rows))},
        'hotel_prices': audit_prices(prices, 'hotel'),
        'flight_routes': audit_prices(flights, 'flight'),
        'encoding': {str(Path(p).name): audit_encoding(p) for p in (hotels, prices, flights, cities)}
    }
    with open(cities, encoding='utf-8-sig', newline='') as f:
        report['world_cities'] = {'rows': sum(1 for _ in csv.DictReader(f))}
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('hotels', 'prices', 'flights', 'cities'):
        p.add_argument('--' + name, required=True)
    p.add_argument('--output', default='quality_report.json')
    a = p.parse_args()
    result = build_report(a.hotels, a.prices, a.flights, a.cities)
    Path(a.output).write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding='utf-8')
    print('Report saved:', a.output)
