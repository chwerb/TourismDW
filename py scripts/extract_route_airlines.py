import ast
import csv
import sys
from collections import defaultdict

source = sys.argv[1] if len(sys.argv) > 1 else 'europe_air_routes.csv'
target = sys.argv[2] if len(sys.argv) > 2 else 'RouteAirlines.csv'
rows = set()
attributes = defaultdict(set)
with open(source, encoding='utf-8-sig', newline='') as f:
    for route in csv.DictReader(f):
        for association in ast.literal_eval(route['airlineroutes']):
            airline = association['airline']
            route_id = int(route['id'])
            airline_id = int(airline['id'])
            code = str(association['carrier']).strip()
            name = airline['name']
            if not isinstance(name, str) or not name.strip():
                name = association['carrier_name']
            name = name.strip() if isinstance(name, str) and name.strip() else f'Unknown ({code})'
            low_cost = int(airline['is_lowcost'])
            if route_id != int(association['route_id']) or low_cost not in (0, 1) or not code or len(code) > 10 or len(name) > 200:
                raise ValueError(f'Invalid association: route {route_id}, airline {airline_id}')
            attributes[airline_id].add((code, name, low_cost))
            rows.add((route_id, airline_id, code, name, low_cost))
if any(len(values) != 1 for values in attributes.values()):
    raise ValueError('Conflicting airline attributes')
with open(target, 'w', encoding='utf-8-sig', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['RouteSourceID', 'AirlineID', 'AirlineCode', 'AirlineName', 'IsLowCost'])
    writer.writerows(sorted(rows))
print(f'{len(rows)} associations, {len(attributes)} airlines')
