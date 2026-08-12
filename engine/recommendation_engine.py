import os
import math
import pandas as pd


BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

DATA_DIR = os.path.join(
    BASE_DIR,
    "data"
)


BATTERIES_FILE = os.path.join(
    DATA_DIR,
    "batteries.csv"
)

INVERTERS_FILE = os.path.join(
    DATA_DIR,
    "inverters.csv"
)

PANELS_FILE = os.path.join(
    DATA_DIR,
    "panels.csv"
)


# =========================================================
# LOAD DATABASES
# =========================================================

def load_equipment():

    batteries = pd.read_csv(
        BATTERIES_FILE
    )

    inverters = pd.read_csv(
        INVERTERS_FILE
    )

    panels = pd.read_csv(
        PANELS_FILE
    )

    return (
        batteries,
        inverters,
        panels
    )


# =========================================================
# INVERTER RECOMMENDATION
# =========================================================

def recommend_inverter(
    required_kw
):

    _, inverters, _ = load_equipment()

    inverters["capacity_kw"] = pd.to_numeric(
        inverters["capacity_kw"],
        errors="coerce"
    )

    inverters["voltage"] = pd.to_numeric(
        inverters["voltage"],
        errors="coerce"
    )

    suitable = inverters[
        inverters["capacity_kw"] >= required_kw
    ].copy()

    if suitable.empty:

        return {
            "success": False,
            "message": (
                "No inverter in your database "
                "is large enough for this load."
            )
        }

    # Smallest suitable inverter
    suitable = suitable.sort_values(
        "capacity_kw"
    )

    row = suitable.iloc[0]

    return {
        "success": True,
        "name": row["name"],
        "capacity_kw": float(
            row["capacity_kw"]
        ),
        "voltage": int(
            row["voltage"]
        ),
        "type": row["type"],
        "price": float(row["price"])
    }


# =========================================================
# BATTERY RECOMMENDATION
# =========================================================

def recommend_battery(
    required_kwh,
    inverter_voltage,
    dod=0.90,
    efficiency=0.95
):

    batteries, _, _ = load_equipment()

    candidates = []

    for _, row in batteries.iterrows():

        battery_voltage = float(
            row["voltage"]
        )

        battery_ah = float(
            row["capacity_ah"]
        )

        if battery_voltage <= 0:
            continue

        # Check if batteries can be connected
        # in series to match inverter voltage.
        if inverter_voltage % battery_voltage != 0:
            continue

        series_count = int(
            inverter_voltage /
            battery_voltage
        )

        nominal_per_battery = (
            battery_voltage *
            battery_ah
        ) / 1000

        usable_per_battery = (
            nominal_per_battery *
            dod *
            efficiency
        )

        usable_per_string = (
            usable_per_battery *
            series_count
        )

        if usable_per_string <= 0:
            continue

        parallel_count = math.ceil(
            required_kwh /
            usable_per_string
        )

        total_units = (
            series_count *
            parallel_count
        )

        nominal_bank = (
            nominal_per_battery *
            total_units
        )

        usable_bank = (
            usable_per_battery *
            total_units
        )

        total_price = (
            float(row["price"]) *
            total_units
        )

        candidates.append({

            "name": row["name"],

            "type": row["type"],

            "unit_voltage": battery_voltage,

            "capacity_ah": battery_ah,

            "unit_nominal_kwh": round(
                nominal_per_battery,
                2
            ),

            "series_count": series_count,

            "parallel_count": parallel_count,

            "total_units": total_units,

            "nominal_bank_kwh": round(
                nominal_bank,
                2
            ),

            "usable_bank_kwh": round(
                usable_bank,
                2
            ),

            "price": total_price
        })

    if not candidates:

        return {
            "success": False,
            "message": (
                "No battery configuration in "
                "your database matches the "
                "selected inverter voltage."
            )
        }

    # Prefer the configuration with the
    # smallest usable capacity above requirement.
    candidates.sort(
        key=lambda x: (
            x["usable_bank_kwh"],
            x["price"]
        )
    )

    selected = candidates[0]

    selected["success"] = True

    selected["required_kwh"] = round(
        required_kwh,
        2
    )

    selected["dod"] = dod

    selected["efficiency"] = efficiency

    return selected


# =========================================================
# PANEL RECOMMENDATION
# =========================================================

def recommend_panels(
    required_pv_kw
):

    _, _, panels = load_equipment()

    panels["wattage"] = pd.to_numeric(
        panels["wattage"],
        errors="coerce"
    )

    candidates = []

    for _, row in panels.iterrows():

        wattage = float(
            row["wattage"]
        )

        if wattage <= 0:
            continue

        number = math.ceil(
            (required_pv_kw * 1000) /
            wattage
        )

        actual_pv_kw = (
            number * wattage
        ) / 1000

        total_price = (
            number *
            float(row["price"])
        )

        candidates.append({

            "name": row["name"],

            "brand": row["brand"],

            "wattage": wattage,

            "number_of_panels": number,

            "actual_pv_kw": round(
                actual_pv_kw,
                2
            ),

            "price": total_price
        })

    if not candidates:

        return {
            "success": False,
            "message": "No solar panels found."
        }

    # Choose the closest panel capacity
    # to the required PV.
    candidates.sort(
        key=lambda x: (
            x["actual_pv_kw"],
            x["price"]
        )
    )

    selected = candidates[0]

    selected["success"] = True

    selected["required_pv_kw"] = round(
        required_pv_kw,
        2
    )

    return selected