# NYC Crashes Dashboard

An interactive data analysis dashboard exploring **New York City motor vehicle crashes in 2024**.

The project transforms raw crash records into an interactive dashboard that helps users explore crash patterns, geographical distribution, contributing factors, and their impact on different road users.

## Features

- **Overview:** Key statistics and general crash insights.
- **When:** Explore crash patterns by hour, weekday, month, and season.
- **Where:** Analyze geographical distribution, boroughs, streets, and intersections.
- **Why:** Explore contributing factors and their relationship with crash severity.
- **Who:** Analyze injuries and fatalities across road users and vehicle types.
- **About the Data:** Explore the data-cleaning process, methodology, and limitations.

The dashboard also includes interactive filters that allow users to explore the data based on their selected date range and borough.

## Dataset

The project uses the Motor Vehicle Collisions – Crashes dataset provided by NYC Open Data.

Source: NYC Open Data – Motor Vehicle Collisions

Data period: January 1 – December 31, 2024

Records: 91,317 police-reported crashes.


## Tech Stack

- **Python** – Core programming language.
- **Pandas & NumPy** – Data manipulation and numerical operations.
- **Streamlit** – Interactive dashboard development.
- **Plotly** – Interactive data visualizations.
- **Scikit-learn** – Machine learning and data analysis utilities.

## Dependencies

The project uses the following Python packages:

```text
streamlit>=1.40
pandas>=2.0
numpy>=1.24
plotly>=6.0
scikit-learn>=1.3
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/ashraqt-1026/NYC-Crashes-Dashboard.git
cd NYC-Crashes-Dashboard
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```