def calculate_total(
    panel_data,
    battery_data,
    inverter_data,
    accessories=0
):

    panel_cost = float(
        panel_data.get("price", 0)
    )

    battery_cost = float(
        battery_data.get("price", 0)
    )

    inverter_cost = float(
        inverter_data.get("price", 0)
    )

    accessories = float(
        accessories or 0
    )

    grand_total = (
        panel_cost +
        battery_cost +
        inverter_cost +
        accessories
    )

    return {

        "panel_cost": round(
            panel_cost,
            2
        ),

        "battery_cost": round(
            battery_cost,
            2
        ),

        "inverter_cost": round(
            inverter_cost,
            2
        ),

        "accessories_cost": round(
            accessories,
            2
        ),

        "grand_total": round(
            grand_total,
            2
        )
    }