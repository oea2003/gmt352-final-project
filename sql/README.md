# sql

| File | Purpose |
|---|---|
| `schema.sql` | Table definitions (9 tables, PostGIS notes at the bottom) |
| `seed_data.sql` | Artificial sample data, INSERT statements only, in foreign-key order |
| `queries.sql` | Seven queries supporting the use cases (Q1–Q7) |
| `query_results.txt` | Output of the seven queries on the sample database |
| `gen.py` | Script that builds `data/ankara_aq.db` (schema, artificial data, real TÜİK population data) |

**Rebuild the database**

```
python3 sql/gen.py
```

or, from SQL only:

```
sqlite3 ankara_aq.db < sql/schema.sql
sqlite3 ankara_aq.db < sql/seed_data.sql
sqlite3 ankara_aq.db < sql/queries.sql
```
