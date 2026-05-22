def calculate_total(panel_data, battery_data, inverter_data):

    panel_watt = panel_data.get("panel_watt", 0)
    num_panels = panel_data.get("num_panels", 0)

    battery_ah = battery_data.get("battery_capacity_ah", 0)

    inverter_kw = inverter_data.get("inverter_size_kw", 0)

    # =========================
    # REAL MARKET PANEL PRICES
    # =========================
    panel_prices = {
        200: 70000,
        300: 100000,
        400: 130000,
        550: 150000,
        650: 180000
    }

    panel_unit_price = panel_prices.get(panel_watt, 150000)

    panel_cost = panel_unit_price * num_panels

    # =========================
    # BATTERY PRICING
    # =========================
    if battery_ah <= 100:
        battery_cost = 250000

    elif battery_ah <= 150:
        battery_cost = 450000

    elif battery_ah <= 200:
        battery_cost = 650000

    else:
        battery_cost = 900000

    # =========================
    # INVERTER PRICING
    # =========================
    inverter_prices = {
        1: 180000,
        2: 300000,
        3: 450000,
        5: 750000,
        10: 1500000
    }

    inverter_cost = inverter_prices.get(
        inverter_kw,
        inverter_kw * 150000
    )

    # =========================
    # TOTAL
    # =========================
    total = panel_cost + battery_cost + inverter_cost

    return {
        "panel_cost": panel_cost,
        "battery_cost": battery_cost,
        "inverter_cost": inverter_cost,
        "grand_total": total
    }