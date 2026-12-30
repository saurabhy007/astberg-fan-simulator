CMH_TO_CFM = 1 / 1.69901
PA_TO_MMWC = 1 / 9.80665

def db_to_nc(db_val: float) -> str:
    """Estimate ASHRAE Noise Criteria (NC) band from A-weighted sound pressure dB(A) @ 3m."""
    nc_num = max(15, int(round((db_val - 7) / 5.0) * 5))
    return f"NC-{nc_num}"

CATALOG = {
    "ASTBERG - Ceiling Mounted Cassette (APT Series)": {
        "APT10-21S": {
            "min_cfm": 30, "max_cfm": 60, "free_air_cmh": 150, "max_pa": 100,
            "sp_range_mmwc": "8 - 6", "rpm": 1350, "db": 33, "nc": "NC-25",
            "power": "25 W", "duct": "4 inch (100 mm)",
            "dim_w": 275, "dim_d": 275, "dim_h": 215, "cutout": "205 x 241 mm",
            "weight_kg": 1.7, "photo_type": "cassette_grille", "ga_type": "cassette"
        },
        "APT10-24SL": {
            "min_cfm": 45, "max_cfm": 90, "free_air_cmh": 200, "max_pa": 110,
            "sp_range_mmwc": "9 - 6", "rpm": 1400, "db": 35, "nc": "NC-30",
            "power": "30 W", "duct": "4 inch (100 mm)",
            "dim_w": 298, "dim_d": 298, "dim_h": 215, "cutout": "234 x 270 mm",
            "weight_kg": 1.9, "photo_type": "cassette_grille", "ga_type": "cassette"
        },
        "APT15-27SL": {
            "min_cfm": 55, "max_cfm": 120, "free_air_cmh": 300, "max_pa": 120,
            "sp_range_mmwc": "10 - 5", "rpm": 1400, "db": 33, "nc": "NC-25",
            "power": "45 W", "duct": "6 inch (150 mm)",
            "dim_w": 330, "dim_d": 330, "dim_h": 245, "cutout": "264 x 300 mm",
            "weight_kg": 2.5, "photo_type": "cassette_grille", "ga_type": "cassette"
        },
        "ASL-1005 (With LED)": {
            "min_cfm": 50, "max_cfm": 118, "free_air_cmh": 200, "max_pa": 140,
            "sp_range_mmwc": "14 - 4", "rpm": 1400, "db": 33, "nc": "NC-25",
            "power": "30 W + 15 W LED", "duct": "4 inch (100 mm)",
            "dim_w": 362, "dim_d": 362, "dim_h": 187, "cutout": "316 x 316 mm",
            "weight_kg": 2.4, "photo_type": "cassette_led", "ga_type": "cassette"
        },
    },
    "ASTBERG - Mixed Flow Inline Duct Fan (AF Series)": {
        "AF-100 / AF-100P": {
            "min_cfm": 30, "max_cfm": 80, "free_air_cmh": 198, "max_pa": 156,
            "sp_range_mmwc": "11 - 8", "rpm": 2200, "db": 31, "nc": "NC-25",
            "power": "26 W", "duct": "4 inch (100 mm)",
            "dim_w": 204, "dim_d": 302, "dim_h": 195, "cutout": "Ø 97 mm Spigot",
            "weight_kg": 1.5, "photo_type": "inline_mixed", "ga_type": "inline_mixed"
        },
        "AF-125 / AF-125P": {
            "min_cfm": 40, "max_cfm": 120, "free_air_cmh": 284, "max_pa": 159,
            "sp_range_mmwc": "12 - 7", "rpm": 2250, "db": 31, "nc": "NC-25",
            "power": "33 W", "duct": "5 inch (125 mm)",
            "dim_w": 204, "dim_d": 257, "dim_h": 195, "cutout": "Ø 123 mm Spigot",
            "weight_kg": 1.5, "photo_type": "inline_mixed", "ga_type": "inline_mixed"
        },
        "AF-150 / AF-150P": {
            "min_cfm": 80, "max_cfm": 240, "free_air_cmh": 530, "max_pa": 300,
            "sp_range_mmwc": "17 - 8", "rpm": 2550, "db": 33, "nc": "NC-25",
            "power": "54 W", "duct": "6 inch (150 mm)",
            "dim_w": 229, "dim_d": 315, "dim_h": 217, "cutout": "Ø 147 mm Spigot",
            "weight_kg": 2.6, "photo_type": "inline_mixed", "ga_type": "inline_mixed"
        },
        "AF-200 / AF-200P": {
            "min_cfm": 100, "max_cfm": 400, "free_air_cmh": 840, "max_pa": 352,
            "sp_range_mmwc": "25 - 10", "rpm": 2450, "db": 63, "nc": "NC-55",
            "power": "128 W", "duct": "8 inch (200 mm)",
            "dim_w": 249, "dim_d": 302, "dim_h": 237, "cutout": "Ø 197 mm Spigot",
            "weight_kg": 4.9, "photo_type": "inline_mixed", "ga_type": "inline_mixed"
        },
        "AF-250 / AF-250P": {
            "min_cfm": 170, "max_cfm": 680, "free_air_cmh": 1405, "max_pa": 488,
            "sp_range_mmwc": "40 - 20", "rpm": 2450, "db": 66, "nc": "NC-60",
            "power": "225 W", "duct": "10 inch (250 mm)",
            "dim_w": 310, "dim_d": 383, "dim_h": 286, "cutout": "Ø 246 mm Spigot",
            "weight_kg": 7.5, "photo_type": "inline_mixed", "ga_type": "inline_mixed"
        },
        "AF-315 / AF-315P": {
            "min_cfm": 260, "max_cfm": 910, "free_air_cmh": 2206, "max_pa": 693,
            "sp_range_mmwc": "25 - 18", "rpm": 2350, "db": 69, "nc": "NC-60",
            "power": "390 W", "duct": "12 inch (315 mm)",
            "dim_w": 386, "dim_d": 446, "dim_h": 357, "cutout": "Ø 312 mm Spigot",
            "weight_kg": 11.0, "photo_type": "inline_mixed", "ga_type": "inline_mixed"
        },
    },
    "ASTBERG - Mixed Flow EC Motor (AEC Series)": {
        "AEC-150": {
            "min_cfm": 115, "max_cfm": 250, "free_air_cmh": 530, "max_pa": 350,
            "sp_range_mmwc": "30 - 10", "rpm": 2550, "db": 45, "nc": "NC-40",
            "power": "50 W", "duct": "6 inch (150 mm)",
            "dim_w": 227, "dim_d": 313, "dim_h": 208, "cutout": "Ø 147 mm Spigot",
            "weight_kg": 1.8, "photo_type": "inline_ec", "ga_type": "inline_mixed"
        },
        "AEC-160": {
            "min_cfm": 175, "max_cfm": 410, "free_air_cmh": 798, "max_pa": 542,
            "sp_range_mmwc": "50 - 20", "rpm": 4330, "db": 52, "nc": "NC-45",
            "power": "77 W", "duct": "6.3 inch (160 mm)",
            "dim_w": 202, "dim_d": 293, "dim_h": 187, "cutout": "Ø 159 mm Spigot",
            "weight_kg": 2.0, "photo_type": "inline_ec", "ga_type": "inline_mixed"
        },
        "AEC-200": {
            "min_cfm": 300, "max_cfm": 650, "free_air_cmh": 1292, "max_pa": 485,
            "sp_range_mmwc": "45 - 15", "rpm": 3550, "db": 56, "nc": "NC-50",
            "power": "110 W", "duct": "8 inch (200 mm)",
            "dim_w": 244, "dim_d": 323, "dim_h": 232, "cutout": "Ø 198 mm Spigot",
            "weight_kg": 2.7, "photo_type": "inline_ec", "ga_type": "inline_mixed"
        },
    },
    "ASTBERG - Silent Mix Flow Fan (ADD Series)": {
        "ADD-100P": {"min_cfm": 80, "max_cfm": 165, "free_air_cmh": 284, "max_pa": 159, "sp_range_mmwc": "16 - 6", "rpm": 2200, "db": 25, "nc": "NC-20", "power": "33 W", "duct": "100 mm", "dim_w": 205, "dim_d": 330, "dim_h": 225, "cutout": "Ø 98 mm Spigot", "weight_kg": 2.8, "photo_type": "inline_mixed", "ga_type": "inline_mixed"},
        "ADD-125P": {"min_cfm": 80, "max_cfm": 165, "free_air_cmh": 284, "max_pa": 159, "sp_range_mmwc": "16 - 6", "rpm": 2200, "db": 25, "nc": "NC-20", "power": "33 W", "duct": "125 mm", "dim_w": 205, "dim_d": 330, "dim_h": 225, "cutout": "Ø 123 mm Spigot", "weight_kg": 2.8, "photo_type": "inline_mixed", "ga_type": "inline_mixed"},
        "ADD-150P": {"min_cfm": 150, "max_cfm": 310, "free_air_cmh": 530, "max_pa": 300, "sp_range_mmwc": "30 - 10", "rpm": 2400, "db": 31, "nc": "NC-25", "power": "50 W", "duct": "150 mm", "dim_w": 221, "dim_d": 352, "dim_h": 244, "cutout": "Ø 148 mm Spigot", "weight_kg": 4.0, "photo_type": "inline_mixed", "ga_type": "inline_mixed"},
        "ADD-200P": {"min_cfm": 250, "max_cfm": 495, "free_air_cmh": 840, "max_pa": 352, "sp_range_mmwc": "35 - 12", "rpm": 2450, "db": 35, "nc": "NC-30", "power": "128 W", "duct": "200 mm", "dim_w": 262, "dim_d": 436, "dim_h": 301, "cutout": "Ø 198 mm Spigot", "weight_kg": 5.9, "photo_type": "inline_mixed", "ga_type": "inline_mixed"},
    },
    "ASTBERG - Circular Inline Duct Fan (AEE Series)": {
        "AEE-100G": {"min_cfm": 60, "max_cfm": 125, "free_air_cmh": 290, "max_pa": 290, "sp_range_mmwc": "25 - 10", "rpm": 2500, "db": 48, "nc": "NC-40", "power": "85 W", "duct": "4 inch (100 mm)", "dim_w": 242, "dim_d": 202, "dim_h": 242, "cutout": "Ø 97.5 mm Duct", "weight_kg": 3.8, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "AEE-125G": {"min_cfm": 90, "max_cfm": 165, "free_air_cmh": 370, "max_pa": 350, "sp_range_mmwc": "30 - 8", "rpm": 2500, "db": 49, "nc": "NC-40", "power": "75 W", "duct": "5 inch (125 mm)", "dim_w": 242, "dim_d": 224, "dim_h": 242, "cutout": "Ø 123 mm Duct", "weight_kg": 3.9, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "AEE-150G": {"min_cfm": 135, "max_cfm": 350, "free_air_cmh": 740, "max_pa": 325, "sp_range_mmwc": "30 - 8", "rpm": 2500, "db": 49, "nc": "NC-40", "power": "89 W", "duct": "6 inch (150 mm)", "dim_w": 333, "dim_d": 224, "dim_h": 333, "cutout": "Ø 147 mm Duct", "weight_kg": 5.4, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "AEE-200G": {"min_cfm": 175, "max_cfm": 470, "free_air_cmh": 1020, "max_pa": 520, "sp_range_mmwc": "42 - 10", "rpm": 2500, "db": 52, "nc": "NC-45", "power": "127 W", "duct": "8 inch (200 mm)", "dim_w": 333, "dim_d": 224, "dim_h": 333, "cutout": "Ø 198 mm Duct", "weight_kg": 6.2, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "AEE-250G": {"min_cfm": 115, "max_cfm": 530, "free_air_cmh": 1050, "max_pa": 550, "sp_range_mmwc": "50 - 15", "rpm": 2500, "db": 52, "nc": "NC-45", "power": "168 W", "duct": "10 inch (250 mm)", "dim_w": 333, "dim_d": 206, "dim_h": 333, "cutout": "Ø 248 mm Duct", "weight_kg": 6.2, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "AEE-315G": {"min_cfm": 235, "max_cfm": 825, "free_air_cmh": 1600, "max_pa": 650, "sp_range_mmwc": "55 - 20", "rpm": 2500, "db": 54, "nc": "NC-45", "power": "223 W", "duct": "12 inch (315 mm)", "dim_w": 401, "dim_d": 233, "dim_h": 401, "cutout": "Ø 315 mm Duct", "weight_kg": 8.5, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "AEE-400G": {"min_cfm": 440, "max_cfm": 1300, "free_air_cmh": 2500, "max_pa": 325, "sp_range_mmwc": "30 - 15", "rpm": 1580, "db": 55, "nc": "NC-50", "power": "168 W", "duct": "16 inch (400 mm)", "dim_w": 505, "dim_d": 410, "dim_h": 505, "cutout": "Ø 350 mm Duct", "weight_kg": 17.8, "photo_type": "circular_duct", "ga_type": "circular_duct"},
    },
    "ASTBERG - Kitchen Exhaust Fan (AHT Series)": {
        "AHT15-34": {"min_cfm": 150, "max_cfm": 265, "free_air_cmh": 450, "max_pa": 176, "sp_range_mmwc": "18 - 8", "rpm": 1400, "db": 28, "nc": "NC-20", "power": "55 W", "duct": "150 mm", "dim_w": 298, "dim_d": 215, "dim_h": 278, "cutout": "Ø 150 mm Collar", "weight_kg": 4.5, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "AHT20-55": {"min_cfm": 300, "max_cfm": 530, "free_air_cmh": 900, "max_pa": 225, "sp_range_mmwc": "23 - 10", "rpm": 1400, "db": 38, "nc": "NC-30", "power": "126 W", "duct": "200 mm", "dim_w": 350, "dim_d": 280, "dim_h": 360, "cutout": "Ø 200 mm Collar", "weight_kg": 8.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "AHT20-65": {"min_cfm": 500, "max_cfm": 885, "free_air_cmh": 1500, "max_pa": 313, "sp_range_mmwc": "32 - 12", "rpm": 1400, "db": 41, "nc": "NC-35", "power": "235 W", "duct": "200 mm", "dim_w": 350, "dim_d": 280, "dim_h": 360, "cutout": "Ø 200 mm Collar", "weight_kg": 8.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
    },
    "ASTBERG - Belt Driven Cabinet Fan (AFU Series)": {
        "AFU-200": {"min_cfm": 825, "max_cfm": 1180, "free_air_cmh": 2000, "max_pa": 350, "sp_range_mmwc": "35 - 15", "rpm": 1450, "db": 55, "nc": "NC-50", "power": "100L Motor", "duct": "256 x 256 mm", "dim_w": 500, "dim_d": 950, "dim_h": 600, "cutout": "In: 400x300 | Out: 256x256 mm", "weight_kg": 42.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "AFU-250": {"min_cfm": 1295, "max_cfm": 1885, "free_air_cmh": 3200, "max_pa": 420, "sp_range_mmwc": "42 - 18", "rpm": 1450, "db": 58, "nc": "NC-50", "power": "112M Motor", "duct": "362 x 362 mm", "dim_w": 700, "dim_d": 1050, "dim_h": 700, "cutout": "In: 500x500 | Out: 362x362 mm", "weight_kg": 58.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "AFU-315": {"min_cfm": 2060, "max_cfm": 2945, "free_air_cmh": 5000, "max_pa": 500, "sp_range_mmwc": "50 - 20", "rpm": 1450, "db": 61, "nc": "NC-55", "power": "132M Motor", "duct": "404 x 404 mm", "dim_w": 950, "dim_d": 1200, "dim_h": 900, "cutout": "In: 750x520 | Out: 404x404 mm", "weight_kg": 85.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "AFU-400": {"min_cfm": 3530, "max_cfm": 4825, "free_air_cmh": 8200, "max_pa": 600, "sp_range_mmwc": "60 - 25", "rpm": 1450, "db": 64, "nc": "NC-55", "power": "160M Motor", "duct": "506 x 506 mm", "dim_w": 1200, "dim_d": 1500, "dim_h": 1050, "cutout": "In: 950x700 | Out: 506x506 mm", "weight_kg": 135.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "AFU-500": {"min_cfm": 5885, "max_cfm": 9415, "free_air_cmh": 16000, "max_pa": 700, "sp_range_mmwc": "70 - 30", "rpm": 1450, "db": 68, "nc": "NC-60", "power": "160L Motor", "duct": "638 x 638 mm", "dim_w": 1600, "dim_d": 1600, "dim_h": 1250, "cutout": "In: 1200x750 | Out: 638x638 mm", "weight_kg": 195.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "AFU-630": {"min_cfm": 12360, "max_cfm": 16480, "free_air_cmh": 28000, "max_pa": 800, "sp_range_mmwc": "80 - 35", "rpm": 1450, "db": 72, "nc": "NC-65", "power": "180M Motor", "duct": "800 x 800 mm", "dim_w": 2000, "dim_d": 2000, "dim_h": 1500, "cutout": "In: 1500x1100 | Out: 800x800 mm", "weight_kg": 290.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
    },
    "ASTBERG - Tube Axial Fan (AXA Series)": {
        "AXA-450": {"min_cfm": 2470, "max_cfm": 2945, "free_air_cmh": 5000, "max_pa": 120, "sp_range_mmwc": "10 - 5", "rpm": 1450, "db": 64, "nc": "NC-55", "power": "0.5 HP (370 W)", "duct": "450 mm", "dim_w": 520, "dim_d": 350, "dim_h": 520, "cutout": "Ø 450 mm Flange", "weight_kg": 22.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "AXA-600": {"min_cfm": 4415, "max_cfm": 6475, "free_air_cmh": 11000, "max_pa": 220, "sp_range_mmwc": "20 - 10", "rpm": 1450, "db": 68, "nc": "NC-60", "power": "1 HP (750 W)", "duct": "600 mm", "dim_w": 680, "dim_d": 400, "dim_h": 680, "cutout": "Ø 600 mm Flange", "weight_kg": 34.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "AXA-710": {"min_cfm": 8240, "max_cfm": 10595, "free_air_cmh": 18000, "max_pa": 240, "sp_range_mmwc": "20 - 10", "rpm": 1450, "db": 71, "nc": "NC-65", "power": "2 HP (1500 W)", "duct": "710 mm", "dim_w": 790, "dim_d": 450, "dim_h": 790, "cutout": "Ø 710 mm Flange", "weight_kg": 48.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "AXA-800": {"min_cfm": 10005, "max_cfm": 12950, "free_air_cmh": 22000, "max_pa": 250, "sp_range_mmwc": "20 - 10", "rpm": 1450, "db": 74, "nc": "NC-65", "power": "3 HP (2200 W)", "duct": "800 mm", "dim_w": 890, "dim_d": 500, "dim_h": 890, "cutout": "Ø 800 mm Flange", "weight_kg": 62.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "AXA-900": {"min_cfm": 15300, "max_cfm": 17655, "free_air_cmh": 30000, "max_pa": 260, "sp_range_mmwc": "20 - 10", "rpm": 1450, "db": 76, "nc": "NC-70", "power": "5 HP (3700 W)", "duct": "900 mm", "dim_w": 990, "dim_d": 550, "dim_h": 990, "cutout": "Ø 900 mm Flange", "weight_kg": 80.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "AXA-1000": {"min_cfm": 22365, "max_cfm": 24720, "free_air_cmh": 42000, "max_pa": 300, "sp_range_mmwc": "25 - 15", "rpm": 1450, "db": 78, "nc": "NC-70", "power": "7.5 HP (5500 W)", "duct": "1000 mm", "dim_w": 1100, "dim_d": 600, "dim_h": 1100, "cutout": "Ø 1000 mm Flange", "weight_kg": 105.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
    },
    "ASTBERG - Heat / Energy Recovery Ventilator (AHE & Darwin ERV)": {
        "AHE-25THP": {"min_cfm": 95, "max_cfm": 147, "free_air_cmh": 250, "max_pa": 98, "sp_range_mmwc": "10 - 5", "rpm": 1350, "db": 35, "nc": "NC-30", "power": "126.8 W", "duct": "150 mm", "dim_w": 600, "dim_d": 1135, "dim_h": 275, "cutout": "4 x Ø 150 mm Ports", "weight_kg": 30.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "AHE-35THP": {"min_cfm": 118, "max_cfm": 206, "free_air_cmh": 350, "max_pa": 110, "sp_range_mmwc": "11 - 6", "rpm": 1350, "db": 36, "nc": "NC-30", "power": "164.4 W", "duct": "150 mm", "dim_w": 740, "dim_d": 1135, "dim_h": 275, "cutout": "4 x Ø 150 mm Ports", "weight_kg": 37.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "AHE-50THP": {"min_cfm": 175, "max_cfm": 295, "free_air_cmh": 500, "max_pa": 175, "sp_range_mmwc": "18 - 8", "rpm": 1400, "db": 38, "nc": "NC-30", "power": "247.6 W", "duct": "200 mm", "dim_w": 900, "dim_d": 1220, "dim_h": 320, "cutout": "4 x Ø 200 mm Ports", "weight_kg": 43.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "AHE-80THP": {"min_cfm": 368, "max_cfm": 470, "free_air_cmh": 800, "max_pa": 150, "sp_range_mmwc": "15 - 8", "rpm": 1400, "db": 41, "nc": "NC-35", "power": "320 W", "duct": "250 mm", "dim_w": 1009, "dim_d": 1492, "dim_h": 335, "cutout": "4 x Ø 250 mm Ports", "weight_kg": 74.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "AHE-100THP": {"min_cfm": 382, "max_cfm": 588, "free_air_cmh": 1000, "max_pa": 115, "sp_range_mmwc": "12 - 6", "rpm": 1400, "db": 41, "nc": "NC-35", "power": "450 W", "duct": "250 mm", "dim_w": 1256, "dim_d": 1492, "dim_h": 335, "cutout": "4 x Ø 250 mm Ports", "weight_kg": 89.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "Darwin-AVD-35": {"min_cfm": 120, "max_cfm": 206, "free_air_cmh": 350, "max_pa": 310, "sp_range_mmwc": "31 - 12", "rpm": 1500, "db": 38, "nc": "NC-30", "power": "120 W", "duct": "150 mm", "dim_w": 615, "dim_d": 952, "dim_h": 198, "cutout": "4 x Ø 150 mm Ports", "weight_kg": 34.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "Darwin-AVD-50": {"min_cfm": 180, "max_cfm": 295, "free_air_cmh": 500, "max_pa": 260, "sp_range_mmwc": "26 - 10", "rpm": 1500, "db": 40, "nc": "NC-35", "power": "140 W", "duct": "200 mm", "dim_w": 870, "dim_d": 1358, "dim_h": 253, "cutout": "4 x Ø 200 mm Ports", "weight_kg": 46.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
    },
    "KRUGER - Inline Direct Driven Cabinet Fan (CCD / CCE Series)": {
        "CCD / CCE 140": {"min_cfm": 145, "max_cfm": 235, "free_air_cmh": 641, "max_pa": 157, "sp_range_mmwc": "10 - 6", "rpm": 1450, "db": 61, "nc": "NC-55", "power": "112 W", "duct": "198 x 111 mm", "dim_w": 403, "dim_d": 316, "dim_h": 268, "cutout": "In: 210x160 | Out: 198x111 mm", "weight_kg": 8.5, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCD / CCE 160": {"min_cfm": 115, "max_cfm": 365, "free_air_cmh": 914, "max_pa": 258, "sp_range_mmwc": "15 - 8", "rpm": 1400, "db": 52, "nc": "NC-45", "power": "148 W", "duct": "204 x 204 mm", "dim_w": 453, "dim_d": 356, "dim_h": 308, "cutout": "In: 230x270 | Out: 204x204 mm", "weight_kg": 12.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCD / CCE 7-7": {"min_cfm": 300, "max_cfm": 825, "free_air_cmh": 1577, "max_pa": 318, "sp_range_mmwc": "20 - 8", "rpm": 1300, "db": 52, "nc": "NC-45", "power": "255 W", "duct": "263 x 232 mm", "dim_w": 442, "dim_d": 401, "dim_h": 392, "cutout": "In: 240x344 | Out: 263x232 mm", "weight_kg": 15.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCD / CCE 8-8": {"min_cfm": 380, "max_cfm": 880, "free_air_cmh": 1613, "max_pa": 437, "sp_range_mmwc": "25 - 15", "rpm": 1300, "db": 50, "nc": "NC-45", "power": "328 W", "duct": "291 x 260 mm", "dim_w": 502, "dim_d": 451, "dim_h": 442, "cutout": "In: 291x384 | Out: 291x260 mm", "weight_kg": 18.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCD / CCE 9-7T": {"min_cfm": 440, "max_cfm": 1030, "free_air_cmh": 1879, "max_pa": 513, "sp_range_mmwc": "35 - 15", "rpm": 1200, "db": 51, "nc": "NC-45", "power": "560 W", "duct": "236 x 266 mm", "dim_w": 572, "dim_d": 401, "dim_h": 393, "cutout": "In: 348x322 | Out: 236x266 mm", "weight_kg": 20.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCD / CCE 9-7": {"min_cfm": 500, "max_cfm": 1090, "free_air_cmh": 2084, "max_pa": 568, "sp_range_mmwc": "35 - 20", "rpm": 1200, "db": 47, "nc": "NC-40", "power": "590 W", "duct": "236 x 266 mm", "dim_w": 573, "dim_d": 451, "dim_h": 442, "cutout": "In: 348x382 | Out: 236x266 mm", "weight_kg": 22.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCD / CCE 9-9T": {"min_cfm": 300, "max_cfm": 1325, "free_air_cmh": 2426, "max_pa": 556, "sp_range_mmwc": "40 - 15", "rpm": 1300, "db": 56, "nc": "NC-50", "power": "780 W", "duct": "302 x 266 mm", "dim_w": 572, "dim_d": 401, "dim_h": 393, "cutout": "In: 348x322 | Out: 302x266 mm", "weight_kg": 22.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCD / CCE 9-9": {"min_cfm": 300, "max_cfm": 1420, "free_air_cmh": 2574, "max_pa": 522, "sp_range_mmwc": "40 - 12", "rpm": 1300, "db": 51, "nc": "NC-45", "power": "800 W", "duct": "302 x 266 mm", "dim_w": 573, "dim_d": 451, "dim_h": 442, "cutout": "In: 348x382 | Out: 302x266 mm", "weight_kg": 24.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCD / CCE 10-8": {"min_cfm": 300, "max_cfm": 1900, "free_air_cmh": 3639, "max_pa": 740, "sp_range_mmwc": "55 - 30", "rpm": 1300, "db": 59, "nc": "NC-50", "power": "1370 W", "duct": "269 x 293 mm", "dim_w": 652, "dim_d": 561, "dim_h": 502, "cutout": "In: 410x462 | Out: 269x293 mm", "weight_kg": 30.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCD / CCE 10-10": {"min_cfm": 300, "max_cfm": 2060, "free_air_cmh": 3857, "max_pa": 752, "sp_range_mmwc": "60 - 25", "rpm": 1300, "db": 59, "nc": "NC-50", "power": "1420 W", "duct": "335 x 293 mm", "dim_w": 652, "dim_d": 561, "dim_h": 502, "cutout": "In: 410x462 | Out: 335x293 mm", "weight_kg": 32.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCD / CCE 12-9": {"min_cfm": 300, "max_cfm": 2650, "free_air_cmh": 4547, "max_pa": 427, "sp_range_mmwc": "50 - 15", "rpm": 940, "db": 59, "nc": "NC-50", "power": "1150 W", "duct": "313 x 345 mm", "dim_w": 743, "dim_d": 631, "dim_h": 573, "cutout": "In: 510x547 | Out: 313x345 mm", "weight_kg": 38.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCD / CCE 12-12": {"min_cfm": 300, "max_cfm": 2825, "free_air_cmh": 5200, "max_pa": 455, "sp_range_mmwc": "35 - 10", "rpm": 940, "db": 62, "nc": "NC-55", "power": "1220 W", "duct": "399 x 345 mm", "dim_w": 743, "dim_d": 631, "dim_h": 573, "cutout": "In: 510x547 | Out: 399x345 mm", "weight_kg": 40.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCE 15-11 (3Ph)": {"min_cfm": 2000, "max_cfm": 5750, "free_air_cmh": 9770, "max_pa": 570, "sp_range_mmwc": "55 - 15", "rpm": 950, "db": 65, "nc": "NC-60", "power": "3563 W", "duct": "377 x 408 mm", "dim_w": 843, "dim_d": 711, "dim_h": 743, "cutout": "In: 620x626 | Out: 377x408 mm", "weight_kg": 74.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCE 15-15 (3Ph)": {"min_cfm": 2500, "max_cfm": 6760, "free_air_cmh": 11490, "max_pa": 577, "sp_range_mmwc": "55 - 15", "rpm": 950, "db": 68, "nc": "NC-60", "power": "3987 W", "duct": "475 x 408 mm", "dim_w": 843, "dim_d": 711, "dim_h": 743, "cutout": "In: 620x626 | Out: 475x408 mm", "weight_kg": 84.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCE 18-13 (3Ph)": {"min_cfm": 4000, "max_cfm": 9690, "free_air_cmh": 16463, "max_pa": 710, "sp_range_mmwc": "70 - 20", "rpm": 960, "db": 71, "nc": "NC-65", "power": "7953 W", "duct": "434 x 482 mm", "dim_w": 1063, "dim_d": 801, "dim_h": 843, "cutout": "In: 717x760 | Out: 434x482 mm", "weight_kg": 121.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CCE 18-18 (3Ph)": {"min_cfm": 4500, "max_cfm": 10970, "free_air_cmh": 18645, "max_pa": 745, "sp_range_mmwc": "72 - 20", "rpm": 960, "db": 71, "nc": "NC-65", "power": "8511 W", "duct": "561 x 482 mm", "dim_w": 1063, "dim_d": 801, "dim_h": 843, "cutout": "In: 717x760 | Out: 561x482 mm", "weight_kg": 127.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
    },
    "KRUGER - Belt Driven Centrifugal Cabinet Fan (CFK Series)": {
        "CFK 315": {"min_cfm": 1200, "max_cfm": 3500, "free_air_cmh": 7000, "max_pa": 1400, "sp_range_mmwc": "120 - 30", "rpm": 2600, "db": 65, "nc": "NC-60", "power": "1.5 kW", "duct": "404 x 404 mm", "dim_w": 825, "dim_d": 1145, "dim_h": 735, "cutout": "In: 545x635 | Out: 404x404 mm", "weight_kg": 78.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CFK 355": {"min_cfm": 1800, "max_cfm": 5000, "free_air_cmh": 9500, "max_pa": 1500, "sp_range_mmwc": "130 - 35", "rpm": 2400, "db": 67, "nc": "NC-60", "power": "2.2 kW", "duct": "452 x 452 mm", "dim_w": 926, "dim_d": 1276, "dim_h": 826, "cutout": "In: 635x735 | Out: 452x452 mm", "weight_kg": 93.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CFK 400": {"min_cfm": 2500, "max_cfm": 7500, "free_air_cmh": 14000, "max_pa": 1500, "sp_range_mmwc": "130 - 35", "rpm": 2200, "db": 69, "nc": "NC-60", "power": "3.0 kW", "duct": "507 x 507 mm", "dim_w": 926, "dim_d": 1426, "dim_h": 925, "cutout": "In: 735x736 | Out: 507x507 mm", "weight_kg": 105.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CFK 450": {"min_cfm": 3500, "max_cfm": 10500, "free_air_cmh": 20000, "max_pa": 1500, "sp_range_mmwc": "130 - 40", "rpm": 1800, "db": 70, "nc": "NC-65", "power": "4.0 kW", "duct": "568 x 568 mm", "dim_w": 1026, "dim_d": 1426, "dim_h": 1025, "cutout": "In: 836x836 | Out: 568x568 mm", "weight_kg": 159.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "CFK 500": {"min_cfm": 4500, "max_cfm": 10500, "free_air_cmh": 28000, "max_pa": 1500, "sp_range_mmwc": "130 - 40", "rpm": 1700, "db": 72, "nc": "NC-65", "power": "5.5 kW", "duct": "638 x 638 mm", "dim_w": 1176, "dim_d": 1662, "dim_h": 1176, "cutout": "In: 954x954 | Out: 638x638 mm", "weight_kg": 169.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
    },
    "KRUGER - Inline Centrifugal Duct Fan (TSK II Series)": {
        "TSK II 100L": {"min_cfm": 70, "max_cfm": 115, "free_air_cmh": 265, "max_pa": 330, "sp_range_mmwc": "20 - 10", "rpm": 2500, "db": 52, "nc": "NC-45", "power": "73 W", "duct": "4 inch (100 mm)", "dim_w": 243, "dim_d": 194, "dim_h": 243, "cutout": "Ø 98 mm Spigot", "weight_kg": 3.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "TSK II 125L": {"min_cfm": 70, "max_cfm": 165, "free_air_cmh": 395, "max_pa": 330, "sp_range_mmwc": "25 - 10", "rpm": 2450, "db": 51, "nc": "NC-45", "power": "75 W", "duct": "5 inch (125 mm)", "dim_w": 243, "dim_d": 195, "dim_h": 243, "cutout": "Ø 123 mm Spigot", "weight_kg": 3.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "TSK II 160L": {"min_cfm": 95, "max_cfm": 330, "free_air_cmh": 726, "max_pa": 410, "sp_range_mmwc": "35 - 10", "rpm": 2650, "db": 59, "nc": "NC-50", "power": "121 W", "duct": "6.3 inch (160 mm)", "dim_w": 333, "dim_d": 222, "dim_h": 333, "cutout": "Ø 157 mm Spigot", "weight_kg": 5.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "TSK II 200L": {"min_cfm": 70, "max_cfm": 425, "free_air_cmh": 950, "max_pa": 495, "sp_range_mmwc": "45 - 15", "rpm": 2500, "db": 57, "nc": "NC-50", "power": "141 W", "duct": "8 inch (200 mm)", "dim_w": 333, "dim_d": 223, "dim_h": 333, "cutout": "Ø 198 mm Spigot", "weight_kg": 5.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "TSK II 250L": {"min_cfm": 115, "max_cfm": 470, "free_air_cmh": 1020, "max_pa": 500, "sp_range_mmwc": "45 - 18", "rpm": 2600, "db": 59, "nc": "NC-50", "power": "140 W", "duct": "10 inch (250 mm)", "dim_w": 333, "dim_d": 206, "dim_h": 333, "cutout": "Ø 248 mm Spigot", "weight_kg": 6.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "TSK II 315L": {"min_cfm": 115, "max_cfm": 800, "free_air_cmh": 1609, "max_pa": 745, "sp_range_mmwc": "65 - 15", "rpm": 2600, "db": 60, "nc": "NC-55", "power": "300 W", "duct": "12.5 inch (315 mm)", "dim_w": 401, "dim_d": 230, "dim_h": 401, "cutout": "Ø 312 mm Spigot", "weight_kg": 8.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
    },
    "KRUGER - Ceiling Mounted Cassette (KCE Series)": {
        "KCE 100X": {"min_cfm": 15, "max_cfm": 30, "free_air_cmh": 73, "max_pa": 36, "sp_range_mmwc": "3 - 2", "rpm": 1275, "db": 39, "nc": "NC-30", "power": "21 W", "duct": "80 mm", "dim_w": 200, "dim_d": 200, "dim_h": 114, "cutout": "180 x 180 mm", "weight_kg": 1.1, "photo_type": "cassette_grille", "ga_type": "cassette"},
        "KCE 120X": {"min_cfm": 25, "max_cfm": 55, "free_air_cmh": 128, "max_pa": 48, "sp_range_mmwc": "4 - 2", "rpm": 1175, "db": 42, "nc": "NC-35", "power": "25 W", "duct": "100 mm", "dim_w": 280, "dim_d": 280, "dim_h": 178, "cutout": "225 x 225 mm", "weight_kg": 1.5, "photo_type": "cassette_grille", "ga_type": "cassette"},
        "KCE 160X": {"min_cfm": 35, "max_cfm": 80, "free_air_cmh": 174, "max_pa": 105, "sp_range_mmwc": "9 - 4", "rpm": 1045, "db": 47, "nc": "NC-40", "power": "28 W", "duct": "100 mm", "dim_w": 310, "dim_d": 310, "dim_h": 193, "cutout": "266 x 266 mm", "weight_kg": 1.5, "photo_type": "cassette_grille", "ga_type": "cassette"},
        "KCE 250X": {"min_cfm": 50, "max_cfm": 115, "free_air_cmh": 257, "max_pa": 116, "sp_range_mmwc": "8 - 4", "rpm": 890, "db": 42, "nc": "NC-35", "power": "35 W", "duct": "148 mm", "dim_w": 366, "dim_d": 366, "dim_h": 204, "cutout": "308 x 308 mm", "weight_kg": 2.6, "photo_type": "cassette_grille", "ga_type": "cassette"},
        "KCE 300M": {"min_cfm": 60, "max_cfm": 140, "free_air_cmh": 327, "max_pa": 103, "sp_range_mmwc": "9 - 5", "rpm": 900, "db": 45, "nc": "NC-40", "power": "35 W", "duct": "145 mm", "dim_w": 307, "dim_d": 307, "dim_h": 245, "cutout": "260 x 260 mm", "weight_kg": 5.0, "photo_type": "cassette_grille", "ga_type": "cassette"},
        "KCE 400M": {"min_cfm": 60, "max_cfm": 175, "free_air_cmh": 445, "max_pa": 163, "sp_range_mmwc": "15 - 8", "rpm": 935, "db": 47, "nc": "NC-40", "power": "48 W", "duct": "145 mm", "dim_w": 360, "dim_d": 360, "dim_h": 245, "cutout": "310 x 310 mm", "weight_kg": 6.5, "photo_type": "cassette_grille", "ga_type": "cassette"},
        "KCE 600M": {"min_cfm": 150, "max_cfm": 235, "free_air_cmh": 585, "max_pa": 211, "sp_range_mmwc": "18 - 8", "rpm": 890, "db": 48, "nc": "NC-40", "power": "95 W", "duct": "145 mm", "dim_w": 424, "dim_d": 424, "dim_h": 245, "cutout": "375 x 375 mm", "weight_kg": 9.0, "photo_type": "cassette_grille", "ga_type": "cassette"},
    },
    "KRUGER - Wall Mounted Toilet Exhaust (DWA Series)": {
        "DWA 100": {"min_cfm": 25, "max_cfm": 40, "free_air_cmh": 95, "max_pa": 45, "sp_range_mmwc": "2", "rpm": 2500, "db": 40, "nc": "NC-35", "power": "13 W", "duct": "100 mm", "dim_w": 158, "dim_d": 85, "dim_h": 158, "cutout": "Ø 100 mm Hole", "weight_kg": 0.44, "photo_type": "wall_axial", "ga_type": "wall_axial"},
        "DWA 200": {"min_cfm": 60, "max_cfm": 90, "free_air_cmh": 185, "max_pa": 48, "sp_range_mmwc": "3 - 2", "rpm": 2500, "db": 45, "nc": "NC-40", "power": "20 W", "duct": "125 mm", "dim_w": 180, "dim_d": 108, "dim_h": 180, "cutout": "Ø 125 mm Hole", "weight_kg": 0.80, "photo_type": "wall_axial", "ga_type": "wall_axial"},
        "DWA 300": {"min_cfm": 55, "max_cfm": 115, "free_air_cmh": 280, "max_pa": 72, "sp_range_mmwc": "5 - 3", "rpm": 2200, "db": 47, "nc": "NC-40", "power": "35 W", "duct": "160 mm", "dim_w": 200, "dim_d": 129, "dim_h": 200, "cutout": "Ø 160 mm Hole", "weight_kg": 1.44, "photo_type": "wall_axial", "ga_type": "wall_axial"},
    },
    "KRUGER - Induced Jet Fan (IJB & IJC Series)": {
        "IJB 315": {"min_cfm": 1380, "max_cfm": 2720, "free_air_cmh": 4619, "max_pa": 180, "sp_range_mmwc": "25 N Thrust", "rpm": 2850, "db": 69, "nc": "NC-60", "power": "550 W", "duct": "315 mm", "dim_w": 415, "dim_d": 1635, "dim_h": 415, "cutout": "Ø 315 mm Silenced", "weight_kg": 38.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "IJB 355": {"min_cfm": 2150, "max_cfm": 4225, "free_air_cmh": 7181, "max_pa": 320, "sp_range_mmwc": "48 N Thrust", "rpm": 2850, "db": 68, "nc": "NC-60", "power": "1500 W", "duct": "355 mm", "dim_w": 455, "dim_d": 1840, "dim_h": 455, "cutout": "Ø 355 mm Silenced", "weight_kg": 46.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "IJB 400": {"min_cfm": 2825, "max_cfm": 5560, "free_air_cmh": 9443, "max_pa": 250, "sp_range_mmwc": "66 N Thrust", "rpm": 2850, "db": 70, "nc": "NC-65", "power": "2200 W", "duct": "400 mm", "dim_w": 500, "dim_d": 2060, "dim_h": 500, "cutout": "Ø 400 mm Silenced", "weight_kg": 56.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "IJB 450": {"min_cfm": 4025, "max_cfm": 7910, "free_air_cmh": 13438, "max_pa": 320, "sp_range_mmwc": "105 N Thrust", "rpm": 2850, "db": 71, "nc": "NC-65", "power": "3000 W", "duct": "450 mm", "dim_w": 550, "dim_d": 2310, "dim_h": 550, "cutout": "Ø 450 mm Silenced", "weight_kg": 68.0, "photo_type": "circular_duct", "ga_type": "circular_duct"},
        "IJC 225 70W": {"min_cfm": 220, "max_cfm": 370, "free_air_cmh": 630, "max_pa": 140, "sp_range_mmwc": "13.56 m/s Jet", "rpm": 1300, "db": 52, "nc": "NC-45", "power": "70 W", "duct": "3 x Ø 74 mm", "dim_w": 620, "dim_d": 740, "dim_h": 185, "cutout": "3 Nozzles Ø 74 mm", "weight_kg": 18.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "IJC 225 350W": {"min_cfm": 650, "max_cfm": 1090, "free_air_cmh": 1850, "max_pa": 240, "sp_range_mmwc": "13.52 m/s Jet", "rpm": 1250, "db": 58, "nc": "NC-50", "power": "350 W", "duct": "3 x Ø 127 mm", "dim_w": 1028, "dim_d": 976, "dim_h": 400, "cutout": "3 Nozzles Ø 127 mm", "weight_kg": 34.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
        "IJC 250 550W": {"min_cfm": 1000, "max_cfm": 1705, "free_air_cmh": 2900, "max_pa": 320, "sp_range_mmwc": "21.20 m/s Jet", "rpm": 1280, "db": 62, "nc": "NC-55", "power": "550 W", "duct": "3 x Ø 127 mm", "dim_w": 1028, "dim_d": 1276, "dim_h": 500, "cutout": "3 Nozzles Ø 127 mm", "weight_kg": 44.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"},
    },
}
