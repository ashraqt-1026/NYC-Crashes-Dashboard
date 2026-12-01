# NYC Crashes: Understanding Road Safety Through Data

An interactive dashboard about police-reported car crashes in New York City in 2024.

**Open the dashboard online: [nyc-crashes-dashboard.streamlit.app](https://nyc-crashes-dashboard.streamlit.app/)**

It answers four simple questions: **when** crashes happen, **where**, **why**, and **who** is involved.

## What you will find

| Page | What it shows |
|---|---|
| **Overview** | The year in numbers: crashes, injuries, deaths, and how serious a typical crash is |
| **When** | The busiest and most dangerous hours, weekdays versus weekends, months and seasons |
| **Where** | Which boroughs, streets and intersections have the most crashes, and a map of hot spots |
| **Why** | The most common causes, and which ones hurt or kill most often |
| **Who** | Pedestrians, cyclists and drivers, and the vehicles involved |
| **About the data** | How the data was cleaned and what it cannot tell you |

Every page starts with a short **"What the data says"** box that puts the main findings in plain words.


## Using the dashboard

- Pick a page from the list on the left.
- Narrow the results with the **Filters**: choose dates or boroughs, and every page updates.
- Hover over any chart to see the exact numbers.

## Good to know

- Only crashes reported to the police are included, so minor crashes are missing.
- There is no traffic volume in the data, so "dangerous" means crashes that tend to be more serious, not riskier trips.
- The data covers one year, so it shows patterns, not trends over time.
- Deaths are rare. Where a difference rests on few cases, the dashboard says so, because it may be chance.

## Opening the dashboard

1. Install the requirements once: `pip install -r requirements.txt`
2. Start the dashboard: `streamlit run app.py`
