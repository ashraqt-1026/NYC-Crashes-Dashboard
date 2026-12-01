# NYC Motor Vehicle Crashes 2024: Streamlit dashboard

## Run it
```
pip install -r requirements.txt
streamlit run app.py
```
The app opens with a 10,000-crash **sample** (21 Nov to 31 Dec) so it works straight away.
For the full year, copy your file to `data/nyc_collisions_2024.csv` (or upload it from the sidebar, under *Data source*).
The first run cleans the file (a few seconds for 91k rows) and saves the result in `data/cache/`.

## Pages
| Page | Question | What is on it |
|---|---|---|
| Overview | The whole picture | KPI cards, insights, crashes per day, injuries per crash |
| When | Hours, days, seasons | Weekday x hour heat map, busiest vs most dangerous hour, deadliest time of day, weekday vs weekend, months and seasons |
| Where | Boroughs, streets, hot spots | Boroughs (count, per resident, per crash), interactive map, streets, intersections |
| Why | Causes | Common vs dangerous causes, fatal rate by cause, causes through the day |
| Who | Road users and vehicles | Pedestrians / cyclists / motorists, vehicle types, bikes and motorcycles, vehicle combinations |
| About the data | Trust | Cleaning steps, accuracy of recovered boroughs, limits |

Sidebar filters (dates, boroughs, only reported boroughs) apply to every page. The "What the data says" box on each page is computed from the filtered data.

## Code layout
```
app.py                 sidebar, filters, page routing
modules/config.py      paths, orders, population, vehicle groups, colors
modules/cleaning.py    cleaning steps (one small function per step)
modules/loading.py     finds the file, cleans once, caches the result
modules/metrics.py     tables: rates with 95% intervals, per-day, boroughs, streets, vehicles
modules/charts.py      every chart
modules/insights.py    the sentences in the insight boxes
modules/ui.py          styling, KPI cards, insight boxes
views/                 one file per page
scripts/prepare_data.py  optional: clean a file from the terminal
```

## Which approach came from where
| Problem | Choice | Why |
|---|---|---|
| Dates, features, flags | Analysis_V2 | Same features, plus season from Car_crashes |
| (0,0) coordinates | Analysis_V2 | Also drops points outside the NYC box |
| Street names | Analysis_V2 house-number removal + code.ipynb East/West expansion | code.ipynb removes spaces before stripping house numbers, which leaves names like `4921avenue`; Analysis_V2's rule avoids that |
| Missing borough | Map k-NN first (Analysis_V2), street/intersection match only for crashes with no coordinates (code.ipynb) | Map is more accurate and covers every row with coordinates; streets cover the rest |
| Causes | Vehicle 1 only; "Unspecified", "Does Not Apply", stray numbers are missing | Using vehicles 2 to 5 recovered no extra crashes in Analysis_V2 |
| Vehicle types | Analysis_V2 groups, with bicycle / e-bike / e-scooter / moped / motorcycle kept separate | Part 2 of Analysis_V2 showed they behave very differently |
| Vehicle combinations, intersections | code.ipynb, using grouped vehicle types and sorted street pairs | Grouped types give readable combinations |
| Seasons | Car_crashes, but compared per day | Seasons have different lengths |
| Rates | Wilson 95% intervals, n shown on hover | Deaths are rare, so many rankings are weak |

## Notes
- Nothing here is tied to Colab or Google Drive.
- The street map and density map need an internet connection for map tiles. Use "Top cells, plain" on the Where page when offline.
- The sample covers only 6 weeks, so month and season charts show little until the full file is loaded.
