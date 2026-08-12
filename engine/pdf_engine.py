from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from reportlab.lib import colors

from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)

from reportlab.lib.pagesizes import A4

from datetime import datetime

import os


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


def money(value):

    return f"₦{float(value):,.0f}"


def generate_pdf(data):

    filename = (
        f"quote_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        f".pdf"
    )

    filepath = os.path.join(
        QUOTATIONS_DIR,
        filename
    )

    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleCustom",
        parent=styles["Title"],
        fontSize=20,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "HeadingCustom",
        parent=styles["Heading2"],
        fontSize=13,
        spaceBefore=12,
        spaceAfter=8
    )

    content = []

    customer = data.get(
        "customer",
        {}
    )

    load = data.get(
        "load",
        {}
    )

    inverter = data.get(
        "inverter",
        {}
    )

    battery = data.get(
        "battery",
        {}
    )

    solar = data.get(
        "solar",
        {}
    )

    pricing = data.get(
        "pricing",
        {}
    )

    # =====================================================
    # TITLE
    # =====================================================

    content.append(
        Paragraph(
            "SOLAR SYSTEM DESIGN & QUOTATION",
            title_style
        )
    )

    content.append(
        Paragraph(
            f"Date: "
            f"{datetime.now().strftime('%d/%m/%Y')}",
            styles["BodyText"]
        )
    )

    content.append(Spacer(1, 10))

    # =====================================================
    # CUSTOMER
    # =====================================================

    content.append(
        Paragraph(
            "CUSTOMER INFORMATION",
            heading_style
        )
    )

    customer_table = Table([
        [
            "Customer",
            customer.get(
                "name",
                "N/A"
            )
        ],
        [
            "Phone",
            customer.get(
                "phone",
                "N/A"
            )
        ]
    ], colWidths=[120, 350])

    customer_table.setStyle(
        TableStyle([
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),
            (
                "BACKGROUND",
                (0, 0),
                (0, -1),
                colors.lightgrey
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "TOP"
            )
        ])
    )

    content.append(
        customer_table
    )

    # =====================================================
    # LOAD
    # =====================================================

    content.append(
        Paragraph(
            "LOAD ANALYSIS",
            heading_style
        )
    )

    load_table = Table([
        [
            "Connected Load",
            f"{load.get('total_watts', 0):,.0f} W"
        ],
        [
            "Daily Energy",
            f"{load.get('total_energy_kwh', 0):,.2f} kWh"
        ]
    ], colWidths=[180, 290])

    load_table.setStyle(
        TableStyle([
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            )
        ])
    )

    content.append(
        load_table
    )

    # =====================================================
    # APPLIANCES
    # =====================================================

    content.append(
        Paragraph(
            "APPLIANCE LOAD",
            heading_style
        )
    )

    appliance_rows = [
        [
            "Appliance",
            "Qty",
            "Watts",
            "Hours",
            "Energy"
        ]
    ]

    for item in load.get(
        "details",
        []
    ):

        appliance_rows.append([
            item["display_name"],
            str(int(item["qty"])),
            f"{item['watts_each']:.0f} W",
            f"{item['hours']:.1f}",
            f"{item['energy_kwh']:.2f} kWh"
        ])

    appliance_table = Table(
        appliance_rows,
        colWidths=[
            130,
            45,
            65,
            60,
            80
        ]
    )

    appliance_table.setStyle(
        TableStyle([
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.lightgrey
            )
        ])
    )

    content.append(
        appliance_table
    )

    # =====================================================
    # INVERTER
    # =====================================================

    content.append(
        Paragraph(
            "RECOMMENDED INVERTER",
            heading_style
        )
    )

    content.append(
        Paragraph(
            f"{inverter.get('name', 'N/A')} — "
            f"{inverter.get('capacity_kw', 0)} kW / "
            f"{inverter.get('voltage', 0)} V",
            styles["BodyText"]
        )
    )

    # =====================================================
    # BATTERY
    # =====================================================

    content.append(
        Paragraph(
            "RECOMMENDED BATTERY",
            heading_style
        )
    )

    content.append(
        Paragraph(
            f"{battery.get('total_units', 0)} × "
            f"{battery.get('name', 'N/A')}",
            styles["BodyText"]
        )
    )

    content.append(
        Paragraph(
            f"Configuration: "
            f"{battery.get('series_count', 0)}S × "
            f"{battery.get('parallel_count', 0)}P",
            styles["BodyText"]
        )
    )

    content.append(
        Paragraph(
            f"Nominal Capacity: "
            f"{battery.get('nominal_bank_kwh', 0):.2f} kWh",
            styles["BodyText"]
        )
    )

    content.append(
        Paragraph(
            f"Estimated Backup: "
            f"{battery.get('backup_hours', 0):.2f} hours",
            styles["BodyText"]
        )
    )

    # =====================================================
    # SOLAR
    # =====================================================

    content.append(
        Paragraph(
            "RECOMMENDED SOLAR ARRAY",
            heading_style
        )
    )

    content.append(
        Paragraph(
            f"{solar.get('number_of_panels', 0)} × "
            f"{solar.get('name', 'N/A')} "
            f"({solar.get('wattage', 0):.0f} W)",
            styles["BodyText"]
        )
    )

    content.append(
        Paragraph(
            f"Total PV Capacity: "
            f"{solar.get('actual_pv_kw', 0):.2f} kWp",
            styles["BodyText"]
        )
    )

    # =====================================================
    # PRICING
    # =====================================================

    content.append(
        Paragraph(
            "PRICING",
            heading_style
        )
    )

    pricing_rows = [
        [
            "Description",
            "Amount"
        ],
        [
            "Solar Panels",
            money(
                pricing.get(
                    "panel_cost",
                    0
                )
            )
        ],
        [
            "Battery",
            money(
                pricing.get(
                    "battery_cost",
                    0
                )
            )
        ],
        [
            "Inverter",
            money(
                pricing.get(
                    "inverter_cost",
                    0
                )
            )
        ],
        [
            "Accessories",
            money(
                pricing.get(
                    "accessories_cost",
                    0
                )
            )
        ],
        [
            "TOTAL",
            money(
                pricing.get(
                    "grand_total",
                    0
                )
            )
        ]
    ]

    pricing_table = Table(
        pricing_rows,
        colWidths=[300, 170]
    )

    pricing_table.setStyle(
        TableStyle([
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.lightgrey
            ),
            (
                "BACKGROUND",
                (0, -1),
                (-1, -1),
                colors.lightgrey
            )
        ])
    )

    content.append(
        pricing_table
    )

    content.append(
        Spacer(1, 20)
    )

    content.append(
        Paragraph(
            "This quotation is based on the load "
            "information supplied by the customer "
            "and the equipment database available "
            "in the system.",
            styles["BodyText"]
        )
    )

    doc.build(content)

    return filename