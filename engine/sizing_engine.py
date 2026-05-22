import math


def calculate_energy(load_watts, hours):
    return load_watts * hours


# BATTERY SIZING

def battery_size(load_wh, backup_hours, voltage, dod=0.9, efficiency=0.9):

    battery_wh = load_wh * backup_hours

    return battery_wh / (voltage * dod * efficiency)


# PANEL SIZING

def solar_size(load_wh, panel_watt, sun_hours):

    return load_wh / (panel_watt * sun_hours)


# INVERTER SIZING

def inverter_size(load_watts):

    inverter_kw = (load_watts * 1.25) / 1000

    return round(inverter_kw, 2)