"""NYC crash dashboard. Run with:  streamlit run app.py"""
import pandas as pd
import streamlit as st

from modules import config, loading, ui
from views import about, overview, when, where, who, why

st.set_page_config(page_title="NYC Crashes 2024", page_icon="🚦", layout="wide")
ui.inject_css()


# ---- load the data (cleaned once, then read from disk) ----
@st.cache_data(show_spinner="Cleaning the data. This only happens the first time.")
def load_default(path):
    return loading.load_from_path(path)


@st.cache_data(show_spinner="Cleaning the uploaded file...")
def load_upload(data, name):
    return loading.load_from_upload(data, name)


# ---- sidebar: title, page, data source, filters ----
st.sidebar.markdown("# NYC Crashes")
st.sidebar.caption("Motor vehicle collisions, 2024")

page = st.sidebar.radio("Page", ["Overview", "When", "Where", "Why", "Who", "About the data"], label_visibility="collapsed")

with st.sidebar.expander("Data source"):
    uploaded = st.file_uploader("Use another CSV file", type="csv")

source = loading.find_source()
if uploaded is not None:
    df, report = load_upload(uploaded.getvalue(), uploaded.name)
else:
    df, report = load_default(str(source))

if report["source_label"] == config.SAMPLE_FILE.name:
    st.sidebar.warning("Showing the 10,000-crash **sample** (21 Nov to 31 Dec). Put the full CSV in `data/` or upload it above.")

st.sidebar.markdown("---")
st.sidebar.markdown("**Filters**")

first, last = df["date"].min().date(), df["date"].max().date()
dates = st.sidebar.date_input("Dates", value=(first, last), min_value=first, max_value=last)
start, end = (dates[0], dates[1]) if len(dates) == 2 else (dates[0], dates[0])

picked = st.sidebar.multiselect("Boroughs", config.BOROUGHS, default=config.BOROUGHS, format_func=str.title)
only_reported = st.sidebar.checkbox("Only reported boroughs", value=False,
                                    help="Leaves out crashes whose borough was recovered from the map or street names.")

# ---- apply the filters ----
mask = (df["date"] >= pd.Timestamp(start)) & (df["date"] <= pd.Timestamp(end))
if len(picked) < len(config.BOROUGHS):
    mask &= df["borough"].isin(picked)
if only_reported:
    mask &= df["borough_source"] == "reported"
filtered = df[mask]

st.sidebar.caption(f"{len(filtered):,} of {len(df):,} crashes selected")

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
