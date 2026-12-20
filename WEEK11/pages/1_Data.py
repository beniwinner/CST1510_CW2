
"""
1_Data.py - Premium Earthquake Data Explorer.

Uses EarthquakeDataset for filtering, statistics
and analysis of earthquake records.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.earthquake_dataset import EarthquakeDataset


# --------------------------------------------------
# 1. PAGE CONFIGURATION AND STYLING
# --------------------------------------------------

st.set_page_config(
    page_title="Earthquake Data Explorer",
    page_icon="🌍",
    layout="wide"
)

st.html("""
<style>
.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: #101B2D;
    border-right: 1px solid #263B53;
}

.page-hero {
    background: linear-gradient(115deg, #14243A, #10313B);
    border: 1px solid #29465A;
    border-radius: 18px;
    padding: 30px;
    margin-bottom: 28px;
}

.page-kicker {
    color: #20C7B7;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 12px;
}

.page-heading {
    color: #F1F6FC;
    font-size: 2.15rem;
    font-weight: 800;
    margin-bottom: 12px;
}

.page-description {
    color: #B4C3D6;
    font-size: 1rem;
    line-height: 1.7;
}

.section-label {
    color: #20C7B7;
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 1.7px;
    margin-bottom: 8px;
}

[data-testid="stMetric"] {
    background: #142033;
    border: 1px solid #293B53;
    border-radius: 13px;
    padding: 18px;
}

[data-testid="stMetricLabel"] {
    color: #A8B7CC;
}

[data-testid="stMetricValue"] {
    color: #EDF3FA;
}

[data-testid="stDataFrame"] {
    border: 1px solid #293B53;
    border-radius: 12px;
}

.download-panel {
    background: #142033;
    border: 1px solid #293B53;
    border-radius: 14px;
    padding: 20px;
}

.page-footer {
    color: #8294AA;
    text-align: center;
    font-size: 0.8rem;
    padding-top: 25px;
}
</style>
""")


# --------------------------------------------------
# 2. PAGE HEADER
# --------------------------------------------------

st.html("""
<div class="page-hero">
    <div class="page-kicker">DATA EXPLORATION</div>
    <div class="page-heading">🌍 Earthquake Data Explorer</div>
    <div class="page-description">
        Search, filter and explore earthquake records collected
        from the United States Geological Survey. Discover patterns
        and export the data that matters to your analysis.
    </div>
</div>
""")

require_login()


# --------------------------------------------------
# 3. LOAD DATABASE RECORDS
# --------------------------------------------------

@st.cache_data
def load_earthquake_data():
    """Retrieve earthquake records from SQLite."""

    conn = connect_database()

    try:
        return get_all_records(conn)

    finally:
        conn.close()


try:
    raw_data = load_earthquake_data()

    if raw_data.empty:
        st.warning("No earthquake records are available.")
        st.stop()

    # Create an EarthquakeDataset object.
    earthquake_data = EarthquakeDataset(raw_data)

except Exception as error:
    st.error(f"Unable to load earthquake data: {error}")
    st.stop()


# --------------------------------------------------
# 4. SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.markdown("## 🔎 Data Filters")
st.sidebar.caption("Refine the earthquake records.")

search_place = st.sidebar.text_input(
    "Search location",
    placeholder="e.g. Alaska, Fiji, Japan"
)

records = earthquake_data.get_records()

valid_magnitude = records["mag"].dropna()

magnitude_range = None

if not valid_magnitude.empty:

    min_mag = float(valid_magnitude.min())
    max_mag = float(valid_magnitude.max())

    if min_mag < max_mag:

        magnitude_range = st.sidebar.slider(
            "Magnitude range",
            min_value=min_mag,
            max_value=max_mag,
            value=(min_mag, max_mag),
            step=0.1
        )

    else:
        magnitude_range = (min_mag, max_mag)
        st.sidebar.caption(
            f"Available magnitude: {min_mag:.2f}"
        )


available_types = sorted(
    records["mag_type"]
    .dropna()
    .astype(str)
    .unique()
)

selected_types = st.sidebar.multiselect(
    "Magnitude type",
    options=available_types,
    default=available_types
)

tsunami_choice = st.sidebar.selectbox(
    "Tsunami association",
    options=["All records", "Yes", "No"]
)

st.sidebar.divider()

st.sidebar.caption(
    "Filters are applied together to refine the results."
)


# --------------------------------------------------
# 5. APPLY FILTERS THROUGH THE CLASS
# --------------------------------------------------

try:

    # Filter by location.
    filtered_data = earthquake_data.filter_by_location(
        search_place
    )

    filtered_dataset = EarthquakeDataset(filtered_data)

    # Filter by magnitude.
    if magnitude_range is not None:

        filtered_data = filtered_dataset.filter_by_magnitude(
            magnitude_range[0],
            magnitude_range[1]
        )

        filtered_dataset = EarthquakeDataset(filtered_data)

    # Filter by magnitude type.
    filtered_data = filtered_dataset.filter_by_type(
        selected_types
    )

    filtered_dataset = EarthquakeDataset(filtered_data)

    # Filter by tsunami association.
    filtered_data = filtered_dataset.filter_by_tsunami(
        tsunami_choice
    )

    filtered_dataset = EarthquakeDataset(filtered_data)

    filtered_summary = filtered_dataset.summary()

except Exception as error:
    st.error(f"Unable to filter earthquake records: {error}")
    st.stop()


# --------------------------------------------------
# 6. DATA OVERVIEW
# --------------------------------------------------

st.html(
    '<div class="section-label">DATABASE OVERVIEW</div>'
)

st.subheader("Earthquake Statistics")

col1, col2, col3, col4 = st.columns(4)

average = filtered_summary["average_magnitude"]
highest = filtered_summary["highest_magnitude"]

col1.metric(
    "Total records",
    f"{len(records):,}"
)

col2.metric(
    "Matching records",
    f"{len(filtered_data):,}",
    delta=f"{len(filtered_data) - len(records):,} from total"
)

col3.metric(
    "Average magnitude",
    f"{average:.2f}" if average is not None else "N/A"
)

col4.metric(
    "Highest magnitude",
    f"{highest:.2f}" if highest is not None else "N/A"
)


st.divider()


# --------------------------------------------------
# 7. EARTHQUAKE RECORDS TABLE
# --------------------------------------------------

st.html(
    '<div class="section-label">RECORD BROWSER</div>'
)

st.subheader("📋 Earthquake Records")

st.caption(
    f"Displaying {len(filtered_data):,} matching records "
    f"out of {len(records):,} total records."
)

if filtered_data.empty:

    st.warning(
        "No earthquake records match your selected filters. "
        "Try changing your search criteria."
    )

else:

    st.dataframe(
        filtered_data,
        width="stretch",
        hide_index=True
    )


# --------------------------------------------------
# 8. DOWNLOAD FILTERED RECORDS
# --------------------------------------------------

st.divider()

st.html(
    '<div class="section-label">DATA EXPORT</div>'
)

st.subheader("Download Earthquake Data")

st.write(
    "Export the records currently displayed in your results table."
)

csv_data = filtered_data.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="📥 Download filtered records as CSV",
    data=csv_data,
    file_name="filtered_earthquakes.csv",
    mime="text/csv",
    disabled=filtered_data.empty,
    use_container_width=False
)


# --------------------------------------------------
# 9. FOOTER
# --------------------------------------------------

st.divider()

st.html("""
<div class="page-footer">
    EARTHQUAKE MONITORING SYSTEM
    <br><br>
    CST1510 Coursework 2 | Data source: USGS
</div>
""")
