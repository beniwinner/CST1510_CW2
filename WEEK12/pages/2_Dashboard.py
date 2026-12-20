
"""
2_Dashboard.py - Premium Earthquake Analytics Dashboard.

Uses EarthquakeDataset to calculate statistics and prepare
visualisations, including an interactive global earthquake map.
"""

import html

import pandas as pd
import pydeck as pdk
import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.earthquake_dataset import EarthquakeDataset


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Earthquake Analytics",
    page_icon="📊",
    layout="wide"
)

require_login()


# --------------------------------------------------
# 2. CUSTOM PRESENTATION
# --------------------------------------------------

st.html("""
<style>

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background-color: #101B2D;
    border-right: 1px solid #263B53;
}

.page-hero {
    background: linear-gradient(115deg, #14243A, #10313B);
    border: 1px solid #29465A;
    border-radius: 18px;
    padding: 32px;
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

.chart-panel {
    background: #142033;
    border: 1px solid #293B53;
    border-radius: 15px;
    padding: 20px;
    margin-bottom: 15px;
}

.insight-panel {
    background: linear-gradient(115deg, #14243A, #10313B);
    border: 1px solid #29465A;
    border-radius: 15px;
    padding: 24px;
    margin-top: 12px;
}

.insight-heading {
    color: #20C7B7;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 1.5px;
    margin-bottom: 12px;
}

.insight-text {
    color: #EDF3FA;
    font-size: 1rem;
    line-height: 1.8;
}

[data-testid="stMetric"] {
    background: #142033;
    border: 1px solid #293B53;
    border-radius: 13px;
    padding: 19px;
    min-height: 115px;
}

[data-testid="stMetricLabel"] {
    color: #A8B7CC;
}

[data-testid="stMetricValue"] {
    color: #EDF3FA;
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
# 3. PAGE HEADER
# --------------------------------------------------

st.html("""
<div class="page-hero">
    <div class="page-kicker">SEISMIC DATA INTELLIGENCE</div>
    <div class="page-heading">
        📊 Earthquake Analytics Dashboard
    </div>
    <div class="page-description">
        Understand global earthquake activity through statistical
        indicators, geographical visualisation, magnitude distributions,
        depth analysis and daily activity trends.
    </div>
</div>
""")


# --------------------------------------------------
# 4. LOAD EARTHQUAKE DATA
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

    earthquake_data = EarthquakeDataset(raw_data)

except Exception as error:

    st.error(f"Unable to load earthquake data: {error}")
    st.stop()


# --------------------------------------------------
# 5. EARTHQUAKE OVERVIEW
# --------------------------------------------------

summary = earthquake_data.summary()

st.html(
    '<div class="section-label">KEY PERFORMANCE INDICATORS</div>'
)

st.subheader("Earthquake Overview")

col1, col2, col3, col4 = st.columns(4)

average_mag = summary["average_magnitude"]
highest_mag = summary["highest_magnitude"]
average_depth = summary["average_depth"]

with col1:
    st.metric(
        "Total earthquakes",
        f"{summary['total_records']:,}"
    )

with col2:
    st.metric(
        "Average magnitude",
        f"{average_mag:.2f}" if average_mag is not None else "N/A"
    )

with col3:
    st.metric(
        "Highest magnitude",
        f"{highest_mag:.2f}" if highest_mag is not None else "N/A"
    )

with col4:
    st.metric(
        "Average depth",
        f"{average_depth:.2f} km"
        if average_depth is not None else "N/A"
    )


st.divider()


# --------------------------------------------------
# 6. GLOBAL EARTHQUAKE MAP
# --------------------------------------------------

st.html(
    '<div class="section-label">GEOGRAPHICAL ANALYSIS</div>'
)

st.subheader("Global Earthquake Distribution")

st.caption(
    "Explore the geographical distribution of earthquakes "
    "using their recorded USGS coordinates. Larger markers "
    "represent stronger earthquakes."
)

map_records = earthquake_data.map_data()

if not map_records.empty:

    # Prepare map data.
    map_records = map_records.copy()

    map_records["time"] = map_records["time"].astype(str)

    # Assign marker colours according to magnitude.
    def magnitude_colour(magnitude):

        if pd.isna(magnitude):
            return [150, 150, 150, 190]

        if magnitude < 3:
            return [32, 199, 183, 190]

        elif magnitude < 4:
            return [100, 210, 120, 200]

        elif magnitude < 5:
            return [245, 205, 70, 210]

        elif magnitude < 6:
            return [245, 145, 55, 220]

        else:
            return [235, 65, 75, 230]

    map_records["color"] = map_records["mag"].apply(
        magnitude_colour
    )

    # Larger magnitudes receive larger markers.
    map_records["radius"] = (
        25000 + map_records["mag"].fillna(0) * 25000
    )

    # Map filter.
    minimum_available = float(map_records["mag"].min())
    maximum_available = float(map_records["mag"].max())

    selected_range = st.slider(
        "Filter map by earthquake magnitude",
        min_value=minimum_available,
        max_value=maximum_available,
        value=(minimum_available, maximum_available),
        step=0.1,
        key="map_magnitude_filter"
    )

    filtered_map = map_records[
        map_records["mag"].between(
            selected_range[0],
            selected_range[1]
        )
    ].copy()

    map_col1, map_col2 = st.columns(2)

    with map_col1:
        st.metric(
            "Earthquakes displayed on map",
            f"{len(filtered_map):,}"
        )

    with map_col2:
        st.metric(
            "Strongest displayed magnitude",
            (
                f"{filtered_map['mag'].max():.2f}"
                if not filtered_map.empty else "N/A"
            )
        )

    if not filtered_map.empty:

        earthquake_layer = pdk.Layer(
            "ScatterplotLayer",
            data=filtered_map,
            get_position="[longitude, latitude]",
            get_fill_color="color",
            get_radius="radius",
            pickable=True,
            auto_highlight=True,
            opacity=0.8,
            stroked=True,
            get_line_color=[255, 255, 255, 150],
            line_width_min_pixels=1
        )

        initial_view = pdk.ViewState(
            latitude=15,
            longitude=0,
            zoom=0.5,
            pitch=0
        )

        deck = pdk.Deck(
            layers=[earthquake_layer],
            initial_view_state=initial_view,
            map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
            tooltip={
                "html": """
                    <div style="padding: 8px;">
                        <b>{place}</b><br/>
                        Magnitude: {mag}<br/>
                        Depth: {depth_km} km<br/>
                        Time: {time}<br/>
                        Latitude: {latitude}<br/>
                        Longitude: {longitude}
                    </div>
                """,
                "style": {
                    "backgroundColor": "#142033",
                    "color": "#EDF3FA",
                    "border": "1px solid #20C7B7",
                    "borderRadius": "8px"
                }
            }
        )

        st.pydeck_chart(
            deck,
            use_container_width=True,
            height=560
        )

        st.markdown("**Magnitude colour guide**")

        legend_col1, legend_col2, legend_col3 = st.columns(3)

        with legend_col1:
            st.markdown("🟢 Below 4.0")

        with legend_col2:
            st.markdown("🟡 4.0 – 4.9")

        with legend_col3:
            st.markdown("🟠 5.0 – 5.9")

        st.markdown("🔴 6.0 and above")

    else:
        st.info(
            "No earthquakes match the selected magnitude range."
        )

else:

    st.warning(
        "Geographical coordinates are not available in the "
        "database. Refresh the database using load_data.py."
    )


st.divider()


# --------------------------------------------------
# 7. MAGNITUDE ANALYSIS
# --------------------------------------------------

st.html(
    '<div class="section-label">MAGNITUDE ANALYSIS</div>'
)

st.subheader("Earthquake Magnitude Distribution")

st.caption(
    "Frequency of earthquake magnitudes recorded in the dataset."
)

magnitude_data = earthquake_data.magnitude_distribution()

if not magnitude_data.empty:

    with st.container(border=True):

        st.bar_chart(
            magnitude_data,
            height=330
        )

else:

    st.info("No valid magnitude information is available.")


# Magnitude categories
st.subheader("Earthquake Magnitude Categories")

st.caption(
    "Distribution of earthquake records across six magnitude ranges."
)

category_data = earthquake_data.magnitude_categories()

if not category_data.empty:

    with st.container(border=True):

        st.bar_chart(
            category_data,
            height=300
        )

else:

    st.info("No magnitude category information is available.")


st.divider()


# --------------------------------------------------
# 8. EARTHQUAKE DEPTH ANALYSIS
# --------------------------------------------------

st.html(
    '<div class="section-label">DEPTH ANALYSIS</div>'
)

st.subheader("Earthquake Depth Patterns")

st.caption(
    "Relationship between earthquake magnitude and depth."
)

depth_data = earthquake_data.depth_analysis()

if not depth_data.empty:

    with st.container(border=True):

        st.scatter_chart(
            depth_data,
            x="depth_km",
            y="mag",
            height=380
        )

    depth_counts = earthquake_data.depth_categories()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Shallow earthquakes",
            depth_counts["Shallow"]
        )

    with col2:
        st.metric(
            "Intermediate earthquakes",
            depth_counts["Intermediate"]
        )

    with col3:
        st.metric(
            "Deep earthquakes",
            depth_counts["Deep"]
        )

else:

    st.info("Insufficient depth information for analysis.")


st.divider()


# --------------------------------------------------
# 9. EARTHQUAKE ACTIVITY OVER TIME
# --------------------------------------------------

st.html(
    '<div class="section-label">TEMPORAL ANALYSIS</div>'
)

st.subheader("Earthquake Activity Over Time")

st.caption(
    "Number of earthquakes recorded on each date."
)

daily_activity = earthquake_data.daily_activity()

if not daily_activity.empty:

    with st.container(border=True):

        st.line_chart(
            daily_activity,
            height=350
        )

else:

    st.info("No valid date information is available.")


st.divider()


# --------------------------------------------------
# 10. MAGNITUDE TYPES AND TSUNAMI STATISTICS
# --------------------------------------------------

st.html(
    '<div class="section-label">ADDITIONAL INSIGHTS</div>'
)

st.subheader("Earthquake Characteristics")

col1, col2 = st.columns(2)

records = earthquake_data.get_records()

with col1:

    st.markdown("**Magnitude Types**")

    magnitude_types = (
        records["mag_type"]
        .dropna()
        .astype(str)
        .value_counts()
        .rename("Number of earthquakes")
    )

    if not magnitude_types.empty:

        with st.container(border=True):

            st.bar_chart(
                magnitude_types,
                height=300
            )

    else:

        st.info("Magnitude type information is unavailable.")


with col2:

    st.markdown("**Tsunami-associated Earthquakes**")

    tsunami_data = earthquake_data.tsunami_summary()

    with st.container(border=True):

        st.metric(
            "Associated earthquakes",
            f"{tsunami_data['count']:,}"
        )

        st.metric(
            "Percentage of valid records",
            f"{tsunami_data['percentage']:.2f}%"
        )


st.divider()


# --------------------------------------------------
# 11. KEY FINDINGS
# --------------------------------------------------

st.html(
    '<div class="section-label">DATA INTERPRETATION</div>'
)

st.subheader("Key Findings")

strongest = earthquake_data.strongest_earthquake()

if strongest is not None:

    strongest_location = strongest.get(
        "place",
        "Location unavailable"
    )

    if pd.isna(strongest_location) or not strongest_location:
        strongest_location = "Location unavailable"

    strongest_location = html.escape(
        str(strongest_location)
    )

    if highest_mag is not None:

        strongest_text = (
            f"The highest recorded magnitude is {highest_mag:.2f}. "
            f"The strongest recorded earthquake is associated with "
            f"{strongest_location}."
        )

    else:
        strongest_text = (
            "Strongest earthquake information is unavailable."
        )

    depth_text = (
        f"The average recorded earthquake depth is "
        f"{average_depth:.2f} km."
        if average_depth is not None
        else "Average depth is unavailable."
    )

    average_magnitude_text = (
        f"{average_mag:.2f}"
        if average_mag is not None
        else "unavailable"
    )

    st.html(
        f"""
        <div class="insight-panel">
            <div class="insight-heading">
                EARTHQUAKE DATA SUMMARY
            </div>
            <div class="insight-text">
                The dataset contains
                <strong>{summary['total_records']:,} earthquake records</strong>.
                The average recorded magnitude is
                <strong>{average_magnitude_text}</strong>.

                <br><br>

                {strongest_text}

                <br><br>

                {depth_text}
            </div>
        </div>
        """
    )

else:

    st.info("Insufficient data to generate key findings.")


# --------------------------------------------------
# 12. FOOTER
# --------------------------------------------------

st.divider()

st.html("""
<div class="page-footer">
    <strong>EARTHQUAKE MONITORING SYSTEM</strong>
    <br><br>
    CST1510 Coursework 2 | Earthquake Analytics | Source: USGS
</div>
""")
