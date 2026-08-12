import os
import pandas as pd


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

APPLIANCES_FILE = os.path.join(DATA_DIR, "appliances.csv")


def load_appliances():
    """Load and clean appliance database."""

    df = pd.read_csv(APPLIANCES_FILE)

    df["name"] = (
        df["name"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    df["watts"] = pd.to_numeric(
        df["watts"],
        errors="coerce"
    ).fillna(0)

    return df


def get_appliance_list():
    """Return appliances for the frontend."""

    df = load_appliances()

    return [
        {
            "name": row["name"],
            "display_name": row["name"].replace("_", " "),
            "watts": float(row["watts"])
        }
        for _, row in df.iterrows()
    ]


def calculate_load(items):
    """
    Calculate connected load and daily energy.

    Each item must contain:

        name
        qty
        hours
    """

    appliances_df = load_appliances()

    total_watts = 0
    total_energy_wh = 0

    details = []

    for item in items:

        name = str(
            item.get("name", "")
        ).strip().lower()

        qty = float(
            item.get("qty", 0)
        )

        hours = float(
            item.get("hours", 0)
        )

        if qty <= 0:
            continue

        if hours < 0:
            hours = 0

        match = appliances_df[
            appliances_df["name"] == name
        ]

        if match.empty:
            continue

        watts = float(
            match.iloc[0]["watts"]
        )

        appliance_load = watts * qty

        energy_wh = appliance_load * hours

        total_watts += appliance_load
        total_energy_wh += energy_wh

        details.append({
            "name": name,
            "display_name": name.replace("_", " "),
            "qty": qty,
            "watts_each": watts,
            "load_watts": appliance_load,
            "hours": hours,
            "energy_wh": energy_wh,
            "energy_kwh": energy_wh / 1000
        })

    return {
        "total_watts": round(total_watts, 2),
        "total_kw": round(total_watts / 1000, 2),
        "total_energy_wh": round(total_energy_wh, 2),
        "total_energy_kwh": round(
            total_energy_wh / 1000,
            2
        ),
        "details": details
    }