
"""
earthquake_dataset.py - Earthquake dataset management.

EarthquakeDataset stores earthquake records and provides
methods for filtering, analysing and summarising the data.
"""

import pandas as pd


class EarthquakeDataset:
    """Manage and analyse earthquake records."""

    REQUIRED_COLUMNS = [
        "time",
        "place",
        "mag",
        "mag_type",
        "depth_km",
        "significance",
        "tsunami"
    ]

    MAGNITUDE_CATEGORIES = [
        "Below 3",
        "3 to 3.9",
        "4 to 4.9",
        "5 to 5.9",
        "6 to 6.9",
        "7 and above"
    ]

    def __init__(self, records):
        """Create an earthquake dataset object."""

        if not isinstance(records, pd.DataFrame):
            raise TypeError("Records must be a pandas DataFrame.")

        missing = [
            column for column in self.REQUIRED_COLUMNS
            if column not in records.columns
        ]

        if missing:
            raise ValueError(f"Missing columns: {missing}")

        self.records = records.copy()

        self.records["time"] = pd.to_datetime(
            self.records["time"],
            errors="coerce"
        )

        for column in [
            "mag",
            "depth_km",
            "significance",
            "tsunami"
        ]:
            self.records[column] = pd.to_numeric(
                self.records[column],
                errors="coerce"
            )

        # Convert coordinates when they are available.
        for column in ["latitude", "longitude"]:
            if column in self.records.columns:
                self.records[column] = pd.to_numeric(
                    self.records[column],
                    errors="coerce"
                )

    def get_records(self):
        """Return all earthquake records."""

        return self.records.copy()

    def filter_by_location(self, location):
        """Filter earthquake records by location."""

        if not location.strip():
            return self.get_records()

        return self.records[
            self.records["place"].fillna("").astype(str).str.contains(
                location.strip(),
                case=False,
                regex=False
            )
        ].copy()

    def filter_by_magnitude(self, minimum, maximum):
        """Filter records by magnitude range."""

        return self.records[
            self.records["mag"].between(minimum, maximum)
        ].copy()

    def filter_by_type(self, magnitude_types):
        """Filter records by magnitude type."""

        return self.records[
            self.records["mag_type"].isin(magnitude_types)
        ].copy()

    def filter_by_tsunami(self, associated):
        """Filter records by tsunami association."""

        if associated == "Yes":
            return self.records[
                self.records["tsunami"] == 1
            ].copy()

        if associated == "No":
            return self.records[
                self.records["tsunami"] == 0
            ].copy()

        return self.get_records()

    def summary(self):
        """Calculate the main earthquake statistics."""

        magnitudes = self.records["mag"].dropna()
        depths = self.records["depth_km"].dropna()

        return {
            "total_records": len(self.records),
            "average_magnitude": (
                magnitudes.mean() if not magnitudes.empty else None
            ),
            "highest_magnitude": (
                magnitudes.max() if not magnitudes.empty else None
            ),
            "average_depth": (
                depths.mean() if not depths.empty else None
            )
        }

    def magnitude_distribution(self):
        """Calculate the distribution of earthquake magnitudes."""

        return (
            self.records["mag"]
            .dropna()
            .round(1)
            .value_counts()
            .sort_index()
            .rename("Number of earthquakes")
        )

    def magnitude_categories(self):
        """Group earthquakes into magnitude categories."""

        valid_magnitudes = self.records["mag"].dropna()

        grouped = pd.cut(
            valid_magnitudes,
            bins=[
                -float("inf"),
                3,
                4,
                5,
                6,
                7,
                float("inf")
            ],
            labels=self.MAGNITUDE_CATEGORIES,
            right=False
        )

        counts = grouped.value_counts(sort=False)

        counts.index.name = "Magnitude category"
        counts.name = "Number of earthquakes"

        return counts.to_frame()

    def depth_analysis(self):
        """Return earthquake magnitude and depth information."""

        return self.records[
            ["mag", "depth_km"]
        ].dropna().copy()

    def depth_categories(self):
        """Count shallow, intermediate and deep earthquakes."""

        depths = self.records["depth_km"].dropna()

        return {
            "Shallow": int((depths < 70).sum()),
            "Intermediate": int(
                (
                    (depths >= 70) &
                    (depths <= 300)
                ).sum()
            ),
            "Deep": int((depths > 300).sum())
        }

    def daily_activity(self):
        """Calculate the number of earthquakes per day."""

        data = self.records.dropna(
            subset=["time"]
        ).copy()

        if data.empty:
            return pd.Series(
                dtype="int64",
                name="Number of earthquakes"
            )

        data["date"] = data["time"].dt.date

        return (
            data.groupby("date")
            .size()
            .rename("Number of earthquakes")
        )

    def tsunami_summary(self):
        """Calculate tsunami-associated earthquake statistics."""

        valid = self.records["tsunami"].dropna()

        count = int((valid == 1).sum())

        percentage = (
            count / len(valid) * 100
            if len(valid) > 0
            else 0
        )

        return {
            "count": count,
            "percentage": percentage
        }

    def strongest_earthquake(self):
        """Return the strongest earthquake record."""

        valid = self.records.dropna(
            subset=["mag"]
        )

        if valid.empty:
            return None

        return valid.loc[
            valid["mag"].idxmax()
        ].copy()

    def map_data(self):
        """Return earthquake records with valid geographic coordinates."""

        if not {"latitude", "longitude"}.issubset(
            self.records.columns
        ):
            return pd.DataFrame()

        data = self.records.dropna(
            subset=["latitude", "longitude"]
        ).copy()

        data = data[
            data["latitude"].between(-90, 90)
            & data["longitude"].between(-180, 180)
        ]

        return data
