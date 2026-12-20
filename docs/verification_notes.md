# Database verification notes (20 Dec 2026)

## Checks passed
- SQLite integrity check OK; 0 foreign-key violations.
- `sql/gen.py` rebuilds exactly the same database (random.seed(352)); `schema.sql` + `seed_data.sql` loads into an empty database with foreign keys ON and gives identical table contents.
- Row counts: district 25, neighborhood 260, pollutant 6, station 220, sensor 356, measurement 18,200, alert 3,928, app_user 300, citizen_report 450 (23,745 rows).
- All coordinates inside the Ankara bounding box; all PM values > 0; measurement period 24 Nov – 7 Dec 2026.
- Alerts reference valid measurements only, created_at = measured_at, resolved_at set only for resolved alerts and after created_at.
- Citizen reports come only from consenting users with role "citizen".
- ER diagram matches the schema (9 entities, same attributes).

## Fixed
- Old `seed_data.sql` contained CREATE TABLE statements and tables in alphabetical order, so it failed after `schema.sql`. It is now INSERT-only, in foreign-key order.
- District populations are now real TÜİK ADNKS 2025 figures (`data/ankara_district_population_2025.csv`); neighbourhood populations are scaled to add up to them.
- 5 sensors had a calibration date before their station's install date; corrected.
- Q1: added `n_stations` and a minimum of 3 stations per district. Q2: added the share of Ankara's population covered. Q4: now a true same-neighbourhood comparison. Q6: SQL now matches its comment (>= 3 reports). Q7: reference date taken from the data instead of hard-coded.

## Known limitations (state them in the report)
- Measurements, stations, sensors, alerts, users, reports and neighbourhood names/sizes are artificial.
- `district` (25 rows) and `pollutant` (6 rows) are lookup tables below 200 rows. Ask the instructor whether lookup tables are exempt from the 200-row rule.
- Six districts (Akyurt, Ayaş, Bala, Evren, Güdül, Haymana) have no neighbourhoods in the sample, so Q2 covers about 56% of Ankara's population.
- Station `status` is the current status; 2,296 measurements come from stations now in maintenance or offline (historical data).
- Class diagram has attributes (OfficialStation.agency, LowCostStation.owner) that are not in the schema; use-case diagram arrows overlap and could be tidied.
- Official station names and coordinates are approximate and not from an official station export.
