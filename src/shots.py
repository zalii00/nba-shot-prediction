"""Load NBA shot data. A season is named by the year it ends: 2025 = 2024-25."""
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean" / "shots.parquet"
SEASONS = (2023, 2024, 2025)

# Court coordinates are in feet. The hoop's center is at x = 0, y = 5.25.
HOOP_X, HOOP_Y = 0.0, 5.25


def load_season(year):
    """Read one season's zip file into a DataFrame."""
    path = RAW / f"NBA_{year}_Shots.csv.zip"
    if not path.exists():
        raise FileNotFoundError(
            f"{path.name} is missing from data/raw. "
            "See docs/data_dictionary.md for where to download it."
        )
    # Each zip also holds a hidden Mac file, so name the CSV explicitly.
    with zipfile.ZipFile(path) as z, z.open(f"NBA_{year}_Shots.csv") as f:
        return pd.read_csv(f)


def load_shots(seasons=SEASONS):
    """Load seasons into one table and add an exact distance and an angle.

    dist_ft:   feet from the hoop's center (SHOT_DISTANCE is rounded down).
    angle_deg: 0 = straight on, 90 = level with the hoop, over 90 = behind it.
    """
    df = pd.concat([load_season(y) for y in seasons], ignore_index=True)
    # The 2024-25 file has no position columns, so drop them everywhere.
    df = df.drop(columns=["POSITION", "POSITION_GROUP"], errors="ignore")
    df["GAME_DATE"] = pd.to_datetime(df["GAME_DATE"], format="%m-%d-%Y")
    dx, dy = df["LOC_X"] - HOOP_X, df["LOC_Y"] - HOOP_Y
    df["dist_ft"] = np.hypot(dx, dy)
    df["angle_deg"] = np.degrees(np.arctan2(dx.abs(), dy))
    df["made"] = df["SHOT_MADE"].astype(int)
    return df


def load_clean():
    """Load the cleaned table that notebooks/02_clean_and_shot_chart.ipynb saves."""
    if not CLEAN.exists():
        raise FileNotFoundError("Run notebooks/02_clean_and_shot_chart.ipynb first to create the clean data.")
    return pd.read_parquet(CLEAN)


if __name__ == "__main__":
    shots = load_shots()
    print(f"     {len(shots):,} shots loaded, {shots['made'].mean():.1%} made")
