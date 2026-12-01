"""NYC crash dashboard. Run with:  streamlit run app.py"""
import pandas as pd
import streamlit as st

from modules import config, loading, ui
from views import about, overview, when, where, who, why

st.set_page_config(page_title="NYC Crashes", page_icon="🚦", layout="wide")
ui.inject_css()

PAGES = {"Overview": ":material/dashboard:", "When": ":material/schedule:", "Where": ":material/location_on:",
         "Why": ":material/search:", "Who": ":material/groups:", "About the data": ":material/info:"}


# ---- load the data (cleaned once, then read from disk) ----
@st.cache_data(show_spinner="Cleaning the data. This only happens the first time.")
def load_default(path):
    return loading.load_from_path(path)


@st.cache_data(show_spinner="Cleaning the uploaded file...")
def load_upload(data, name):
    return loading.load_from_upload(data, name)


# ---- sidebar: brand, then pages, then filters, then data source ----
ui.brand()
nav_box = st.sidebar.container()
st.sidebar.divider()
filter_box = st.sidebar.container()
st.sidebar.divider()
source_box = st.sidebar.container()

ui.side_label("Pages", nav_box)
page = nav_box.radio("Page", list(PAGES), format_func=lambda p: f"{PAGES[p]} {p}", label_visibility="collapsed")

with source_box.expander("Data source"):
    uploaded = st.file_uploader("Use another CSV file", type="csv")

source = loading.find_source()
if uploaded is not None:
    df, report = load_upload(uploaded.getvalue(), uploaded.name)
else:
    df, report = load_default(str(source))

if report["source_label"] == config.SAMPLE_FILE.name:
    source_box.warning(f"Showing the bundled **sample** ({len(df):,} crashes, {report['date_min']} to {report['date_max']}). "
                       "Put the full CSV in `data/` or upload it above.")

# ---- filters ----
ui.side_label("Filters", filter_box)
first, last = df["date"].min().date(), df["date"].max().date()
dates = filter_box.date_input("Dates", value=(first, last), min_value=first, max_value=last)
start, end = (dates[0], dates[1]) if len(dates) == 2 else (dates[0], dates[0])

picked = filter_box.multiselect("Boroughs", config.BOROUGHS, default=config.BOROUGHS, format_func=str.title)
only_reported = filter_box.checkbox("Only reported boroughs", value=False,
                                    help="Leaves out crashes whose borough was recovered from the map or street names.")

mask = (df["date"] >= pd.Timestamp(start)) & (df["date"] <= pd.Timestamp(end))
if len(picked) < len(config.BOROUGHS):
    mask &= df["borough"].isin(picked)
if only_reported:
    mask &= df["borough_source"] == "reported"
filtered = df[mask]

filter_box.markdown(f'<div class="side-count">{len(filtered):,} of {len(df):,} crashes selected</div>', unsafe_allow_html=True)

# ---- show the chosen page ----
if page == "Overview":
    overview.show(filtered, start, end)
elif page == "When":
    when.show(filtered, start, end)
elif page == "Where":
    where.show(filtered, start, end)
elif page == "Why":
    why.show(filtered, start, end)
elif page == "Who":
    who.show(filtered, start, end)
else:
    about.show(df, report)