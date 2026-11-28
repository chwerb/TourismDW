# TourismDW — Python utilities

Python 3.9+; standard library only. Run from the repository root with the four source CSVs in `data/`. These tools do not modify the source datasets. Adjust paths to match your filenames.

## Original ETL preprocessing

```sh
python scripts/extract_route_airlines.py data/europe_air_routes.csv data/RouteAirlines.csv
```

Import the resulting CSV into `staging.RouteAirlines` using SSIS.

## Supplementary quality audits

The following utilities were added for reproducibility and portfolio documentation. The original ETL implemented the core cleaning rules in SQL and SSIS. These Python checks are not an exact reproduction of SQL Server conversion, collation, dimension matching or final rejection counts.

```sh
python scripts/detect_hotel_conflicts.py data/Hotel_details.csv HotelConflicts.csv
python scripts/validate_prices.py hotel "data/hotel_price_min_max - Formula.csv" --output InvalidHotelPrices.csv
python scripts/validate_prices.py flight data/europe_air_routes.csv --output InvalidFlightRoutes.csv
python scripts/check_encoding.py data/worldcities.csv
python scripts/data_quality_report.py --hotels data/Hotel_details.csv --prices "data/hotel_price_min_max - Formula.csv" --flights data/europe_air_routes.csv --cities data/worldcities.csv --output quality_report.json
```

Encoding markers are only warnings, not proof of corruption. Flight currency and price units are not established by numeric validation. Do not publish raw datasets or rejected records unless redistribution is permitted. Keep generated audit files private if necessary.
