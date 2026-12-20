
"""
fetch_data.py - Week 11: Collect earthquake data using a class.

Uses USGSEarthquakeSource to retrieve, clean and save
earthquake records from the USGS API.

Run with:
python fetch_data.py
"""

from pathlib import Path

from requests.exceptions import RequestException

from app_model.earthquake_source import USGSEarthquakeSource


# --------------------------------------------------
# 1. USGS API SETTINGS
# --------------------------------------------------

URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"

PARAMS = {
    "format": "geojson",
    "minmagnitude": 2.5,
    "limit": 500,
    "orderby": "time"
}

RECORDS_KEY = "features"

RENAME = {
    "properties_mag": "mag",
    "properties_place": "place",
    "properties_time": "time",
    "properties_magType": "mag_type",
    "properties_sig": "significance",
    "properties_tsunami": "tsunami",
}

KEEP = [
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

MUST_HAVE = ["mag"]

RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"


# --------------------------------------------------
# 2. CREATE USGS SOURCE OBJECT
# --------------------------------------------------

usgs_source = USGSEarthquakeSource(
    url=URL,
    params=PARAMS,
    records_key=RECORDS_KEY,
    rename=RENAME,
    keep=KEEP,
    must_have=MUST_HAVE,
    timeout=30
)


# --------------------------------------------------
# 3. COLLECT AND SAVE EARTHQUAKE DATA
# --------------------------------------------------

def main():
    """Run the data collection process."""

    print("=" * 50)
    print("USGS EARTHQUAKE DATA COLLECTION")
    print("=" * 50)

    try:

        print("\nConnecting to the USGS API...")

        table = usgs_source.run(RAW_FILE)

        print("\nEarthquake data preview:")
        print(table.head())

        print("\nDataset information:")
        table.info()

        print(f"\nTotal records collected: {len(table)}")
        print(f"Data saved to: {RAW_FILE}")

        print("\nData collection completed successfully.")

    except RequestException as error:

        print(f"\nAPI connection failed: {error}")

    except (ValueError, KeyError, OSError) as error:

        print(f"\nData processing failed: {error}")


# --------------------------------------------------
# 4. RUN PROGRAM
# --------------------------------------------------

if __name__ == "__main__":
    main()
