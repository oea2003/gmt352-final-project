# Real-life dataset

**ankara_district_population_2025.csv** – population of the 25 districts of Ankara, 31 Dec 2025.
Source: TÜİK (Turkish Statistical Institute), Address Based Population Registration System (ADNKS), table "İBBS-Düzey1, İBBS-Düzey2, İl ve İlçe Nüfusları". Values were taken from the Ankara Chamber of Commerce (ATO) publication "Rakamlarla Ankara" (11 Dec 2026), Table 5, which cites TÜİK. The 25 values sum to the published provincial total of 5,910,320.

Use in the database: `district.population` is loaded from this file, and the artificial neighbourhood populations are scaled so that each district's neighbourhoods add up to the real district total (see `sql/gen.py`). This makes the population-weighted PM2.5 indicator (SDG 11.6.2, query Q2) rest on real population figures.

Still artificial: neighbourhood names and sizes, stations, sensors, measurements, alerts, users and citizen reports.
