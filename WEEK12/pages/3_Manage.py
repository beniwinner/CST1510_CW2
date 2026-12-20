
"""
3_Manage.py - Earthquake Records Management.

Administrators can add, update and delete earthquake records.
Ordinary users have read-only access.
"""

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import (
    get_all_records,
    add_record,
    update_record,
    delete_record
)
from app_model.session import require_login, require_admin


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Earthquake Records Management",
    page_icon="⚙️",
    layout="wide"
)

require_login()

is_admin = st.session_state.get("role") == "admin"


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

.page-kicker, .section-label {
    color: #20C7B7;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 1.7px;
    margin-bottom: 10px;
}

.page-heading {
    color: #F1F6FC;
    font-size: 2.1rem;
    font-weight: 800;
    margin-bottom: 12px;
}

.page-description {
    color: #B4C3D6;
    line-height: 1.7;
}

[data-testid="stMetric"] {
    background: #142033;
    border: 1px solid #293B53;
    border-radius: 13px;
    padding: 18px;
}

[data-testid="stForm"] {
    background: #142033;
    border: 1px solid #293B53;
    border-radius: 14px;
    padding: 22px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #293B53;
    border-radius: 12px;
}

.page-footer {
    color: #8294AA;
    text-align: center;
    font-size: 0.8rem;
    padding-top: 25px;
}
</style>
""")

st.html("""
<div class="page-hero">
    <div class="page-kicker">DATABASE ADMINISTRATION</div>
    <div class="page-heading">
        ⚙️ Earthquake Records Management
    </div>
    <div class="page-description">
        Review, search and maintain earthquake records.
        Administrators can create, update and remove records
        using the management tools below.
    </div>
</div>
""")


# --------------------------------------------------
# 3. DATABASE FUNCTIONS
# --------------------------------------------------

def load_records():
    """Retrieve earthquake records from SQLite."""

    conn = connect_database()

    try:
        return get_all_records(conn)

    finally:
        conn.close()


def refresh_records():
    """Refresh cached data and rerun the page."""

    st.cache_data.clear()
    st.rerun()


def save_record(values):
    """Insert a record after checking administrator permissions."""

    require_admin()

    conn = connect_database()

    try:
        add_record(conn, values)

    finally:
        conn.close()


def change_record(row_id, column, value):
    """Update a record after checking administrator permissions."""

    require_admin()

    conn = connect_database()

    try:
        return update_record(conn, int(row_id), column, value)

    finally:
        conn.close()


def remove_record(row_id):
    """Delete a record after checking administrator permissions."""

    require_admin()

    conn = connect_database()

    try:
        return delete_record(conn, int(row_id))

    finally:
        conn.close()


try:
    df = load_records()

except Exception as error:
    st.error(f"Could not load earthquake records: {error}")
    st.stop()


# --------------------------------------------------
# 4. DATABASE OVERVIEW
# --------------------------------------------------

st.html('<div class="section-label">DATABASE OVERVIEW</div>')
st.subheader("Record Statistics")

total_records = len(df)

if not df.empty:
    average_magnitude = pd.to_numeric(
        df["mag"], errors="coerce"
    ).mean()

    highest_magnitude = pd.to_numeric(
        df["mag"], errors="coerce"
    ).max()

    average_depth = pd.to_numeric(
        df["depth_km"], errors="coerce"
    ).mean()
else:
    average_magnitude = None
    highest_magnitude = None
    average_depth = None

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total records", f"{total_records:,}")
col2.metric(
    "Average magnitude",
    f"{average_magnitude:.2f}" if pd.notna(average_magnitude) else "N/A"
)
col3.metric(
    "Highest magnitude",
    f"{highest_magnitude:.2f}" if pd.notna(highest_magnitude) else "N/A"
)
col4.metric(
    "Average depth",
    f"{average_depth:.2f} km" if pd.notna(average_depth) else "N/A"
)

st.divider()


# --------------------------------------------------
# 5. RECORD BROWSER
# --------------------------------------------------

st.html('<div class="section-label">RECORD BROWSER</div>')
st.subheader("Existing Earthquake Records")

search_text = st.text_input(
    "Search by location",
    placeholder="Enter an earthquake location..."
)

if search_text.strip():
    displayed_records = df[
        df["place"].fillna("").astype(str).str.contains(
            search_text.strip(),
            case=False,
            regex=False
        )
    ]
else:
    displayed_records = df

st.caption(
    f"Showing {len(displayed_records):,} records "
    f"out of {total_records:,}."
)

if displayed_records.empty:
    st.info("No matching earthquake records were found.")
else:
    st.dataframe(
        displayed_records,
        width="stretch",
        hide_index=True
    )

st.download_button(
    label="📥 Download records as CSV",
    data=displayed_records.to_csv(index=False).encode("utf-8"),
    file_name="earthquake_records.csv",
    mime="text/csv"
)

st.divider()


# --------------------------------------------------
# 6. RECORD MANAGEMENT
# --------------------------------------------------

st.html('<div class="section-label">RECORD OPERATIONS</div>')
st.subheader("Manage Earthquake Records")

if not is_admin:

    st.info(
        "You have read-only access. Adding, updating and deleting "
        "records is restricted to administrators."
    )

else:

    st.success(
        f"Administrator access enabled for "
        f"{st.session_state.get('username', 'Administrator')}."
    )

    add_tab, update_tab, delete_tab = st.tabs(
        ["➕ Add Record", "✏️ Update Record", "🗑️ Delete Record"]
    )


    # --------------------------------------------------
    # 7. ADD RECORD
    # --------------------------------------------------

    with add_tab:

        st.subheader("Add a New Earthquake")

        with st.form("add_record_form"):

            date_value = st.date_input("Earthquake date")
            time_value = st.time_input("Earthquake time")

            place = st.text_input(
                "Location",
                placeholder="Enter earthquake location"
            )

            mag = st.number_input(
                "Magnitude",
                min_value=0.0,
                max_value=10.0,
                value=2.5,
                step=0.1
            )

            mag_type = st.text_input(
                "Magnitude type",
                value="ml"
            )

            depth = st.number_input(
                "Depth (km)",
                min_value=0.0,
                value=10.0,
                step=1.0
            )

            latitude = st.number_input(
                "Latitude",
                min_value=-90.0,
                max_value=90.0,
                value=0.0,
                step=0.0001,
                format="%.4f"
            )

            longitude = st.number_input(
                "Longitude",
                min_value=-180.0,
                max_value=180.0,
                value=0.0,
                step=0.0001,
                format="%.4f"
            )

            significance = st.number_input(
                "Significance",
                min_value=0,
                value=0,
                step=1
            )

            tsunami = st.selectbox(
                "Tsunami associated?",
                options=[0, 1],
                format_func=lambda x: "Yes" if x == 1 else "No"
            )

            add_submitted = st.form_submit_button(
                "Add earthquake record",
                use_container_width=True
            )

        if add_submitted:

            try:
                require_admin()

                if not place.strip() or not mag_type.strip():
                    raise ValueError(
                        "Location and magnitude type are required."
                    )

                timestamp = pd.Timestamp.combine(
                    date_value,
                    time_value
                )

                values = {
                    "time": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                    "place": place.strip(),
                    "mag": float(mag),
                    "mag_type": mag_type.strip(),
                    "depth_km": float(depth),
                    "latitude": float(latitude),
                    "longitude": float(longitude),
                    "significance": int(significance),
                    "tsunami": int(tsunami)
                }

                save_record(values)

                st.success("Earthquake record added successfully.")
                refresh_records()

            except Exception as error:
                st.error(f"Could not add record: {error}")


    # --------------------------------------------------
    # 8. UPDATE RECORD
    # --------------------------------------------------

    with update_tab:

        st.subheader("Update an Existing Earthquake")

        if df.empty:

            st.warning("There are no records available to update.")

        else:

            selected_id = st.selectbox(
                "Select record ID",
                options=df["row_id"].tolist(),
                key="update_record_id"
            )

            selected_row = df[
                df["row_id"] == selected_id
            ].iloc[0]

            st.markdown("**Selected record details**")

            detail_col1, detail_col2, detail_col3 = st.columns(3)

            detail_col1.write(f"**Location:** {selected_row['place']}")
            detail_col2.write(f"**Magnitude:** {selected_row['mag']}")
            detail_col3.write(f"**Date:** {selected_row['time']}")

            editable_columns = [
                "time",
                "place",
                "mag",
                "mag_type",
                "depth_km",
                "latitude",
                "longitude",
                "significance",
                "tsunami"
            ]

            available_columns = [
                column for column in editable_columns
                if column in df.columns
            ]

            selected_column = st.selectbox(
                "Select field to update",
                options=available_columns,
                key="update_column"
            )

            current_value = selected_row[selected_column]

            with st.form("update_record_form"):

                if selected_column == "tsunami":

                    current_tsunami = (
                        int(current_value)
                        if pd.notna(current_value)
                        and int(current_value) in (0, 1)
                        else 0
                    )

                    new_value = st.selectbox(
                        "Tsunami association",
                        options=[0, 1],
                        index=current_tsunami,
                        format_func=lambda x: "Yes" if x == 1 else "No"
                    )

                else:

                    new_value = st.text_input(
                        f"New value for {selected_column}",
                        value=(
                            ""
                            if pd.isna(current_value)
                            else str(current_value)
                        )
                    )

                update_submitted = st.form_submit_button(
                    "Update selected record",
                    use_container_width=True
                )

            if update_submitted:

                try:

                    require_admin()

                    if selected_column == "time":

                        value_to_save = pd.to_datetime(
                            new_value,
                            errors="raise"
                        ).strftime("%Y-%m-%d %H:%M:%S")

                    elif selected_column in (
                        "mag", "depth_km", "latitude", "longitude"
                    ):

                        value_to_save = float(new_value)

                    elif selected_column in ("significance", "tsunami"):

                        value_to_save = int(new_value)

                    else:

                        value_to_save = new_value.strip()

                        if not value_to_save:
                            raise ValueError("The field cannot be empty.")

                    if selected_column == "mag" and not 0 <= value_to_save <= 10:
                        raise ValueError("Magnitude must be between 0 and 10.")

                    if selected_column == "depth_km" and value_to_save < 0:
                        raise ValueError("Depth cannot be negative.")

                    if selected_column == "latitude" and not -90 <= value_to_save <= 90:
                        raise ValueError("Latitude must be between -90 and 90.")

                    if selected_column == "longitude" and not -180 <= value_to_save <= 180:
                        raise ValueError("Longitude must be between -180 and 180.")

                    if selected_column == "significance" and value_to_save < 0:
                        raise ValueError("Significance cannot be negative.")

                    if selected_column == "tsunami" and value_to_save not in (0, 1):
                        raise ValueError("Tsunami must be 0 or 1.")

                    changed = change_record(
                        selected_id,
                        selected_column,
                        value_to_save
                    )

                    if changed:
                        st.success("Earthquake record updated successfully.")
                        refresh_records()
                    else:
                        st.warning("No record was updated.")

                except Exception as error:
                    st.error(f"Could not update record: {error}")


    # --------------------------------------------------
    # 9. DELETE RECORD
    # --------------------------------------------------

    with delete_tab:

        st.subheader("Delete an Earthquake Record")

        if df.empty:

            st.warning("There are no records available to delete.")

        else:

            delete_id = st.selectbox(
                "Select record ID to delete",
                options=df["row_id"].tolist(),
                key="delete_record_id"
            )

            delete_row = df[
                df["row_id"] == delete_id
            ].iloc[0]

            with st.container(border=True):

                st.write(f"**Record ID:** {delete_id}")
                st.write(f"**Location:** {delete_row['place']}")
                st.write(f"**Magnitude:** {delete_row['mag']}")
                st.write(f"**Date:** {delete_row['time']}")

            st.warning(
                "Deleting a record permanently removes it from the database."
            )

            with st.form("delete_record_form"):

                confirm_delete = st.checkbox(
                    "I understand that this deletion is permanent."
                )

                confirmation_text = st.text_input(
                    "Type DELETE to confirm"
                )

                delete_submitted = st.form_submit_button(
                    "Delete selected record",
                    use_container_width=True
                )

            if delete_submitted:

                try:

                    require_admin()

                    if not confirm_delete:
                        raise ValueError(
                            "Please tick the confirmation box."
                        )

                    if confirmation_text.strip() != "DELETE":
                        raise ValueError(
                            "Please type DELETE exactly as shown."
                        )

                    deleted = remove_record(delete_id)

                    if deleted:
                        st.success("Earthquake record deleted successfully.")
                        refresh_records()
                    else:
                        st.warning("The selected record was not found.")

                except Exception as error:
                    st.error(f"Could not delete record: {error}")


# --------------------------------------------------
# 10. FOOTER
# --------------------------------------------------

st.divider()

st.html("""
<div class="page-footer">
    <strong>EARTHQUAKE MONITORING SYSTEM</strong>
    <br><br>
    CST1510 Coursework 2 | Database Administration | Source: USGS
</div>
""")
