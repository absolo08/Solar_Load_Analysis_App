import math


# =========================================================
# DEFAULT ENGINEERING SETTINGS
# =========================================================

DEFAULT_INVERTER_SAFETY = 1.25

DEFAULT_BATTERY_DOD = 0.90

DEFAULT_BATTERY_EFFICIENCY = 0.95

DEFAULT_SOLAR_EFFICIENCY = 0.80

DEFAULT_PEAK_SUN_HOURS = 4.5


# =========================================================
# ENERGY
# =========================================================

def calculate_energy(load_watts, hours):
    """
    Basic energy calculation.

    watts × hours = watt-hours
    """

    return load_watts * hours


# =========================================================
# INVERTER
# =========================================================

def calculate_inverter_requirement(
    load_watts,
    safety_factor=DEFAULT_INVERTER_SAFETY
):

    required_watts = (
        load_watts * safety_factor
    )

    required_kw = required_watts / 1000

    return {
        "required_watts": round(
            required_watts,
            2
        ),
        "required_kw": round(
            required_kw,
            2
        ),
        "safety_factor": safety_factor
    }


# =========================================================
# BATTERY
# =========================================================

def calculate_battery_requirement(
    load_watts,
    backup_hours,
    dod=DEFAULT_BATTERY_DOD,
    efficiency=DEFAULT_BATTERY_EFFICIENCY
):
    """
    Battery sizing based on the desired backup
    duration at the customer's connected load.

    Example:

    3 kW load × 8 hours = 24 kWh load requirement.

    Battery bank must be larger because of DOD
    and battery efficiency.
    """

    load_kw = load_watts / 1000

    backup_energy_kwh = (
        load_kw * backup_hours
    )

    required_battery_kwh = (
        backup_energy_kwh /
        (dod * efficiency)
    )

    return {
        "load_kw": round(load_kw, 2),
        "backup_hours": backup_hours,
        "backup_energy_kwh": round(
            backup_energy_kwh,
            2
        ),
        "required_battery_kwh": round(
            required_battery_kwh,
            2
        ),
        "dod": dod,
        "efficiency": efficiency
    }


# =========================================================
# SOLAR PV
# =========================================================

def calculate_solar_requirement(
    daily_energy_kwh,
    sun_hours=DEFAULT_PEAK_SUN_HOURS,
    efficiency=DEFAULT_SOLAR_EFFICIENCY
):

    if sun_hours <= 0:
        raise ValueError(
            "Peak sun hours must be greater than zero."
        )

    required_pv_kw = (
        daily_energy_kwh /
        (sun_hours * efficiency)
    )

    return {
        "daily_energy_kwh": daily_energy_kwh,
        "sun_hours": sun_hours,
        "efficiency": efficiency,
        "required_pv_kw": round(
            required_pv_kw,
            2
        )
    }


# =========================================================
# PANEL COUNT
# =========================================================

def calculate_panel_count(
    required_pv_kw,
    panel_watt
):

    if panel_watt <= 0:
        raise ValueError(
            "Panel wattage must be greater than zero."
        )

    number = math.ceil(
        (required_pv_kw * 1000) /
        panel_watt
    )

    actual_pv_kw = (
        number * panel_watt
    ) / 1000

    return {
        "number_of_panels": number,
        "actual_pv_kw": round(
            actual_pv_kw,
            2
        )
    }


# =========================================================
# BATTERY UNIT CALCULATION
# =========================================================

def calculate_battery_configuration(
    required_kwh,
    battery_voltage,
    battery_ah,
    inverter_voltage,
    dod=DEFAULT_BATTERY_DOD,
    efficiency=DEFAULT_BATTERY_EFFICIENCY
):
    """
    Determines how many battery units are needed.

    Supports batteries that need to be connected
    in series to reach inverter voltage.
    """

    if battery_voltage <= 0:
        return None

    if battery_ah <= 0:
        return None

    if inverter_voltage % battery_voltage != 0:
        return None

    series_count = int(
        inverter_voltage / battery_voltage
    )

    nominal_per_battery_kwh = (
        battery_voltage *
        battery_ah
    ) / 1000

    usable_per_battery_kwh = (
        nominal_per_battery_kwh *
        dod *
        efficiency
    )

    usable_per_string_kwh = (
        usable_per_battery_kwh *
        series_count
    )

    parallel_count = math.ceil(
        required_kwh /
        usable_per_string_kwh
    )

    total_units = (
        series_count *
        parallel_count
    )

    nominal_bank_kwh = (
        nominal_per_battery_kwh *
        total_units
    )

    usable_bank_kwh = (
        usable_per_battery_kwh *
        total_units
    )

    return {
        "series_count": series_count,
        "parallel_count": parallel_count,
        "total_units": total_units,
        "nominal_bank_kwh": round(
            nominal_bank_kwh,
            2
        ),
        "usable_bank_kwh": round(
            usable_bank_kwh,
            2
        )
    }


# =========================================================
# BACKUP ESTIMATION
# =========================================================

def calculate_backup_time(
    battery_usable_kwh,
    load_watts
):

    if load_watts <= 0:
        return 0

    load_kw = load_watts / 1000

    return round(
        battery_usable_kwh /
        load_kw,
        2
    )