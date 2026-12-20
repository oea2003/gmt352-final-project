# GMT 352 – Geographical Information Systems: Final Project

**Hacettepe University, Faculty of Engineering, Department of Geomatics Engineering**
**Instructor:** Dr. Berk Anbaroğlu
**Student:** Özgür Ege Akgün – 2220674016

## Project title

Citizen-Science-Supported Air Quality Monitoring Database for Ankara

## Problem definition

Official air quality stations cover a city only sparsely, so exposure at neighbourhood level (schools, hospitals, dense traffic areas) is often unknown. This project designs a spatial database that combines official station measurements with citizen-contributed low-cost sensor measurements, flags data quality, and supports queries and alerts for policy makers, researchers and citizens.

## UN SDG linkage

- **SDG 11 – Sustainable Cities and Communities**
- **Indicator 11.6.2:** Annual mean levels of fine particulate matter (e.g. PM2.5 and PM10) in cities (population weighted)

The database stores measurements, locations and population context so that population-weighted PM2.5 averages and exceedance statistics can be computed per district and neighbourhood.

## Related Scopus paper

Mahajan, S., Chung, M.-K., Martinez, J., Olaya, Y., Helbing, D., & Chen, L.-J. (2022). *Translating citizen-generated air quality data into evidence for shaping policy.* Humanities and Social Sciences Communications. https://doi.org/10.1057/s41599-022-01135-2

## Real-life dataset

District populations of Ankara (TÜİK ADNKS, 2025): `data/ankara_district_population_2025.csv`. Measurements, stations, sensors, alerts, users and reports are artificial sample data.

## Repository structure

| Folder | Content |
|---|---|
| `docs/` | Verification notes and (later) the final report |
| `diagrams/` | ER, use-case, class and state-machine diagrams |
| `sql/` | `schema.sql`, `seed_data.sql`, `queries.sql`, `query_results.txt`, `gen.py` |
| `data/` | Real-life dataset (CSV) and the sample database `ankara_aq.db` |

## Rebuild the database

```
python3 sql/gen.py
```

or with SQL only:

```
sqlite3 ankara_aq.db < sql/schema.sql
sqlite3 ankara_aq.db < sql/seed_data.sql
sqlite3 ankara_aq.db < sql/queries.sql
```

## Technologies

SQLite (sample database), PostgreSQL + PostGIS (planned for the spatial deployment)
