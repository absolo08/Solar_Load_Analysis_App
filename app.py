from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# =========================
# HOME PAGE
# =========================
@app.route("/")
def home():
    return render_template("index.html")


# =========================
# CALCULATION ROUTE
# =========================
@app.route("/calculate", methods=["POST"])
def calculate():

    data = request.get_json()

    items = data["items"]
    hours = data["hours"]

    # LOAD
    load_watts = sum(i["qty"] * i["watt"] for i in items)

    # ENERGY
    total_energy_wh = load_watts * hours
    total_energy_kwh = round(total_energy_wh / 1000, 2)

    # PANEL
    panel_watt = 650
    sun_hours = 5
    system_efficiency = 0.75

    adjusted_energy = total_energy_wh / system_efficiency
    num_panels = -(-adjusted_energy // (panel_watt * sun_hours))  # ceiling

    panel = {
        "panel_watt": panel_watt,
        "num_panels": int(num_panels)
    }

    # BATTERY
    battery_voltage = 48
    battery_capacity_ah = round(total_energy_wh / (battery_voltage * 0.8))

    battery = {
        "battery_voltage": battery_voltage,
        "battery_capacity_ah": battery_capacity_ah
    }

    # INVERTER
    inverter_size_kw = round((load_watts / 1000) * 1.25, 2)

    inverter = {
        "inverter_size_kw": inverter_size_kw
    }

    # PRICING
    panel_price = 120000
    battery_price_per_ah = 1500
    inverter_price_per_kw = 200000
    accessories = 50000

    panels_cost = panel["num_panels"] * panel_price
    battery_cost = battery_capacity_ah * battery_price_per_ah
    inverter_cost = inverter_size_kw * inverter_price_per_kw

    grand_total = panels_cost + battery_cost + inverter_cost + accessories

    pricing = {
        "panels_cost": panels_cost,
        "battery_cost": battery_cost,
        "inverter_cost": inverter_cost,
        "accessories_cost": accessories,
        "grand_total": grand_total
    }

    return jsonify({
        "load_watts": load_watts,
        "total_energy_wh": total_energy_wh,
        "total_energy_kwh": total_energy_kwh,
        "panel": panel,
        "battery": battery,
        "inverter": inverter,
        "pricing": pricing,
        "pdf": "quotation.pdf"
    })


# =========================
# RUN SERVER
# =========================
if __name__ == "__main__":
    app.run(debug=True)