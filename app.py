from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    send_from_directory
)

import os

from engine.load_engine import (
    calculate_load,
    get_appliance_list
)

from engine.sizing_engine import (
    calculate_inverter_requirement,
    calculate_battery_requirement,
    calculate_solar_requirement,
    calculate_backup_time
)

from engine.recommendation_engine import (
    recommend_inverter,
    recommend_battery,
    recommend_panels
)

from engine.pricing_engine import (
    calculate_total
)

from engine.pdf_engine import (
    generate_pdf
)


# =========================================================
# APP
# =========================================================

app = Flask(__name__)


BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

QUOTATIONS_DIR = os.path.join(
    BASE_DIR,
    "quotations"
)

os.makedirs(
    QUOTATIONS_DIR,
    exist_ok=True
)


# =========================================================
# HOME
# =========================================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# =========================================================
# APPLIANCE API
# =========================================================

@app.route(
    "/api/appliances",
    methods=["GET"]
)
def appliances():

    try:

        return jsonify({
            "success": True,
            "appliances": get_appliance_list()
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# =========================================================
# CALCULATE
# =========================================================

@app.route(
    "/calculate",
    methods=["POST"]
)
def calculate():

    try:

        data = request.get_json(
            silent=True
        )

        if not data:

            return jsonify({
                "success": False,
                "error": "No calculation data received."
            }), 400

        # -------------------------------------------------
        # CUSTOMER
        # -------------------------------------------------

        customer = data.get(
            "customer",
            {}
        )

        # -------------------------------------------------
        # INPUTS
        # -------------------------------------------------

        items = data.get(
            "items",
            []
        )

        backup_hours = float(
            data.get(
                "backup_hours",
                8
            )
        )

        sun_hours = float(
            data.get(
                "sun_hours",
                4.5
            )
        )

        accessories = float(
            data.get(
                "accessories",
                0
            )
        )

        if not items:

            return jsonify({
                "success": False,
                "error": (
                    "Please add at least "
                    "one appliance."
                )
            }), 400

        if backup_hours <= 0:

            return jsonify({
                "success": False,
                "error": (
                    "Backup hours must be "
                    "greater than zero."
                )
            }), 400

        if sun_hours <= 0:

            return jsonify({
                "success": False,
                "error": (
                    "Peak sun hours must be "
                    "greater than zero."
                )
            }), 400

        # =================================================
        # LOAD
        # =================================================

        load = calculate_load(
            items
        )

        if load["total_watts"] <= 0:

            return jsonify({
                "success": False,
                "error": (
                    "The total load is zero. "
                    "Please enter appliance quantities."
                )
            }), 400

        # =================================================
        # INVERTER
        # =================================================

        inverter_requirement = (
            calculate_inverter_requirement(
                load["total_watts"]
            )
        )

        inverter = recommend_inverter(
            inverter_requirement[
                "required_kw"
            ]
        )

        if not inverter["success"]:

            return jsonify({
                "success": False,
                "error": inverter["message"]
            }), 400

        # =================================================
        # BATTERY
        # =================================================

        battery_requirement = (
            calculate_battery_requirement(
                load["total_watts"],
                backup_hours
            )
        )

        battery = recommend_battery(
            battery_requirement[
                "required_battery_kwh"
            ],
            inverter["voltage"]
        )

        if not battery["success"]:

            return jsonify({
                "success": False,
                "error": battery["message"]
            }), 400

        # =================================================
        # BACKUP
        # =================================================

        backup_time = calculate_backup_time(
            battery["usable_bank_kwh"],
            load["total_watts"]
        )

        battery["backup_hours"] = backup_time

        # =================================================
        # SOLAR
        # =================================================

        solar_requirement = (
            calculate_solar_requirement(
                load["total_energy_kwh"],
                sun_hours
            )
        )

        solar = recommend_panels(
            solar_requirement[
                "required_pv_kw"
            ]
        )

        if not solar["success"]:

            return jsonify({
                "success": False,
                "error": solar["message"]
            }), 400

        # =================================================
        # PV / INVERTER CHECK
        # =================================================

        inverter_max_recommended_pv = (
            inverter["capacity_kw"] * 1.5
        )

        pv_ok = (
            solar["actual_pv_kw"]
            <= inverter_max_recommended_pv
        )

        pv_message = ""

        if pv_ok:

            pv_message = (
                "PV array is within the "
                "recommended inverter range."
            )

        else:

            pv_message = (
                f"PV array is {solar['actual_pv_kw']:.2f} "
                f"kWp while the conservative maximum "
                f"for this inverter is "
                f"{inverter_max_recommended_pv:.2f} kWp."
            )

        solar["pv_ok"] = pv_ok

        solar["pv_message"] = pv_message

        # =================================================
        # PRICING
        # =================================================

        pricing = calculate_total(
            solar,
            battery,
            inverter,
            accessories
        )

        # =================================================
        # SYSTEM STATUS
        # =================================================

        if pv_ok:

            status = "SUITABLE"

        else:

            status = "REQUIRES REVIEW"

        # =================================================
        # RESULT
        # =================================================

        result = {

            "success": True,

            "customer": customer,

            "load": load,

            "inverter": {
                **inverter,
                "required_kw":
                    inverter_requirement[
                        "required_kw"
                    ]
            },

            "battery": {
                **battery,
                "required_kwh":
                    battery_requirement[
                        "required_battery_kwh"
                    ]
            },

            "solar": {
                **solar,
                "required_pv_kw":
                    solar_requirement[
                        "required_pv_kw"
                    ]
            },

            "settings": {
                "backup_hours":
                    backup_hours,
                "sun_hours":
                    sun_hours
            },

            "pricing": pricing,

            "status": status
        }

        # =================================================
        # PDF
        # =================================================

        pdf_data = {
            **result
        }

        pdf_filename = generate_pdf(
            pdf_data
        )

        result["pdf"] = pdf_filename

        return jsonify(result)

    except Exception as e:

        print(
            "CALCULATION ERROR:",
            str(e)
        )

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# =========================================================
# DOWNLOAD PDF
# =========================================================

@app.route(
    "/quotations/<filename>"
)
def download_quotation(
    filename
):

    return send_from_directory(
        QUOTATIONS_DIR,
        filename,
        as_attachment=True
    )


# =========================================================
# RUN
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )