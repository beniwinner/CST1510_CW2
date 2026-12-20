
"""
earthquake_source.py - USGS earthquake data collection.

USGSEarthquakeSource handles API retrieval,
data conversion, cleaning and CSV storage.
"""

from pathlib import Path

import pandas as pd
import requests


class USGSEarthquakeSource:
    """Retrieve and prepare earthquake data from USGS."""

    def __init__(
        self,
        url,
        params,
        records_key="features",
        rename=None,
        keep=None,
        must_have=None,
        timeout=30
    ):
        """Store the settings required to retrieve earthquake data."""

        self.url = url
        self.params = params.copy()
        self.records_key = records_key
        self.rename = rename or {}
        self.keep = keep or []
        self.must_have = must_have or []
        self.timeout = timeout

    def get_data(self):
        """Request earthquake data from the USGS API."""

        response = requests.get(
            self.url,
            params=self.params,
            timeout=self.timeout
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            raise ValueError("Unexpected API response format.")

        if self.records_key not in data:
            raise ValueError(
                f"API response does not contain '{self.records_key}'."
            )

        if not isinstance(data[self.records_key], list):
            raise ValueError("Earthquake records have an invalid format.")

        if not data[self.records_key]:
            raise ValueError("The API returned no earthquake records.")

        return data

    def make_table(self, data):
        """Convert the JSON response into a pandas DataFrame."""

        records = data[self.records_key]

        return pd.json_normalize(
            records,
            sep="_"
        )

    def tidy_data(self, df):
        """Rename, select and clean earthquake columns."""

        df = df.rename(
            columns=self.rename
        ).copy()

        required_columns = [
            "time",
            "mag",
            "geometry_coordinates"
        ]

        missing = [
            column for column in required_columns
            if column not in df.columns
        ]

        if missing:
            raise ValueError(
                f"Required API columns are missing: {missing}"
            )

        # GeoJSON coordinates are:
        # [longitude, latitude, depth]

        def extract_coordinate(coordinates, position):

            if (
                isinstance(coordinates, (list, tuple))
                and len(coordinates) >= 3
            ):
                return coordinates[position]

            return None

        df["longitude"] = df["geometry_coordinates"].apply(
            lambda coordinates: extract_coordinate(coordinates, 0)
        )

        df["latitude"] = df["geometry_coordinates"].apply(
            lambda coordinates: extract_coordinate(coordinates, 1)
        )

        df["depth_km"] = df["geometry_coordinates"].apply(
            lambda coordinates: extract_coordinate(coordinates, 2)
        )

        # Convert Unix timestamps from milliseconds.
        df["time"] = pd.to_datetime(
            df["time"],
            unit="ms",
            errors="coerce"
        ).dt.strftime("%Y-%m-%d %H:%M:%S")

        # Convert numerical fields.
        for column in [
            "mag",
            "depth_km",
            "latitude",
            "longitude",
            "significance",
            "tsunami"
        ]:

            if column in df.columns:

                df[column] = pd.to_numeric(
                    df[column],
                    errors="coerce"
                )

        missing_output_columns = [
            column for column in self.keep
            if column not in df.columns
        ]

        if missing_output_columns:
            raise ValueError(
                f"Required output columns missing: {missing_output_columns}"
            )

        df = df[self.keep].copy()

        # Remove records missing required values.
        df = df.dropna(
            subset=self.must_have
        )

        # Remove duplicate records.
        df = df.drop_duplicates()

        return df.reset_index(drop=True)

    def save_data(self, df, path):
        """Save cleaned earthquake records as a CSV file."""

        path = Path(path)

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        df.to_csv(
            path,
            index=False
        )

        return path

    def run(self, path):
        """Retrieve, process and save earthquake data."""

        data = self.get_data()

        table = self.make_table(data)

        cleaned_data = self.tidy_data(table)

        self.save_data(
            cleaned_data,
            path
        )

        return cleaned_data
