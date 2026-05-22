import pandas as pd

appliances_df = pd.read_csv("data/appliances.csv")
appliances_df["name"] = appliances_df["name"].str.lower().str.strip()


def calculate_load(items):

    total_watts = 0

    for item in items:

        name = item["name"].lower().strip()

        match = appliances_df[
            appliances_df["name"] == name
        ]

        if match.empty:
            continue

        watts = match.iloc[0]["watts"]

        total_watts += watts * item["qty"]

    return total_watts