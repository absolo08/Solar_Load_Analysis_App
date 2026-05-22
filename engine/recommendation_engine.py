import math

def recommend_panels(required_wh, sun_hours=5):

    system_efficiency = 0.75

    adjusted_wh = required_wh / system_efficiency

    # =========================
    # SMART PANEL SIZE SELECTION
    # =========================
    if required_wh <= 1500:
        panel_watt = 200

    elif required_wh <= 3000:
        panel_watt = 300

    elif required_wh <= 5000:
        panel_watt = 400

    elif required_wh <= 8000:
        panel_watt = 550

    else:
        panel_watt = 650

    # =========================
    # ENERGY PER PANEL
    # =========================
    energy_per_panel = panel_watt * sun_hours

    # =========================
    # NUMBER OF PANELS
    # =========================
    num_panels = math.ceil(
        adjusted_wh / energy_per_panel
    )

    return {
        "panel_watt": panel_watt,
        "num_panels": num_panels,
        "energy_per_panel_wh": energy_per_panel,
        "total_capacity_wh": num_panels * energy_per_panel
    }
import math

def recommend_battery(load_wh):

    # =========================
    # SMART VOLTAGE SELECTION
    # =========================
    if load_wh <= 1500:
        voltage = 12

    elif load_wh <= 4000:
        voltage = 24

    else:
        voltage = 48

    # =========================
    # BACKUP SETTINGS
    # =========================
    autonomy_hours = 1.5

    usable_factor = 0.85

    depth_of_discharge = 0.8

    # =========================
    # BATTERY ENERGY
    # =========================
    battery_wh = (
        load_wh * autonomy_hours
    ) / (usable_factor * depth_of_discharge)

    ah = battery_wh / voltage

    # =========================
    # ROUND TO MARKET SIZES
    # =========================
    if ah <= 100:
        ah = 100

    elif ah <= 150:
        ah = 150

    elif ah <= 200:
        ah = 200

    elif ah <= 250:
        ah = 250

    else:
        ah = math.ceil(ah)

    return {
        "battery_voltage": voltage,
        "battery_capacity_ah": ah,
        "battery_energy_kwh": round(battery_wh / 1000, 2)
    }

def recommend_inverter(load_watts):
    safety_factor = 1.4  # surge allowance

    inverter_kw = (load_watts * safety_factor) / 1000

    if inverter_kw <= 1:
        size = 1
    elif inverter_kw <= 2:
        size = 2
    elif inverter_kw <= 3:
        size = 3
    elif inverter_kw <= 5:
        size = 5
    else:
        size = math.ceil(inverter_kw)

    return {
        "inverter_size_kw": size
    }