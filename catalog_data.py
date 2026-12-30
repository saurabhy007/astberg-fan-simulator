from catalog_data import CATALOG, CMH_TO_CFM, PA_TO_MMWC, db_to_nc


def calc_point_metrics(info: dict, target_cfm: float):
    max_free_cfm = info["free_air_cmh"] * CMH_TO_CFM
    max_mmwc = info["max_pa"] * PA_TO_MMWC

    if target_cfm > max_free_cfm:
        return None, None

    load_ratio = target_cfm / max_free_cfm
    static_mmwc = max_mmwc * (1 - load_ratio ** 2)
    effective_db = info["db"] - (1 - load_ratio) * 3.5

    return round(static_mmwc, 2), round(effective_db, 1)


def get_models_for_cfm(target_cfm: float, selected_series: str = "All Series"):
    eligible_models = []
    all_table_rows = []

    for series_name, models in CATALOG.items():
        if selected_series != "All Series" and series_name != selected_series:
            continue

        for model_name, info in models.items():
            static_mmwc, eff_db = calc_point_metrics(info, target_cfm)
            max_free_cfm = round(info["free_air_cmh"] * CMH_TO_CFM, 0)
            max_static_mmwc = round(info["max_pa"] * PA_TO_MMWC, 2)

            in_working_range = (info["min_cfm"] <= target_cfm <= info["max_cfm"])
            can_deliver = (target_cfm <= max_free_cfm)

            if in_working_range:
                status = "✅ Optimal Range"
            elif can_deliver:
                status = "⚠️ Usable (Off-Peak)"
            else:
                status = "❌ Undersized"

            eff_nc = db_to_nc(eff_db) if eff_db is not None else info["nc"]
            dim_summary = f"{info['dim_w']} x {info['dim_d']} x {info['dim_h']}"

            row = {
                "Series": series_name,
                "Model": model_name,
                "Working CFM Range": f"{info['min_cfm']} - {info['max_cfm']}",
                "Min CFM": info["min_cfm"],
                "Max Working CFM": info["max_cfm"],
                "Max Static Range (mm WC)": info["sp_range_mmwc"],
                "Peak Static @ Shutoff (mm WC)": max_static_mmwc,
                f"Static @ {int(target_cfm)} CFM (mm WC)": static_mmwc if static_mmwc is not None else 0.0,
                f"Noise @ {int(target_cfm)} CFM dB(A)": eff_db if eff_db is not None else 0.0,
                "Catalog Noise dB(A)": info["db"],
                "NC Rating": eff_nc,
                "W x D x H (mm)": dim_summary,
                "Cutout / Collar": info["cutout"],
                "RPM": info["rpm"],
                "Power": info["power"],
                "Duct Size": info["duct"],
                "Status": status,
                "max_cfm_sort": info["max_cfm"],
                "free_air_cfm": max_free_cfm,
            }
            all_table_rows.append(row)

            if target_cfm <= info["max_cfm"]:
                eligible_models.append(row)

    eligible_models.sort(key=lambda x: (x["max_cfm_sort"], x["free_air_cfm"]))

    return eligible_models, all_table_rows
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
    "ASTBERG - Circular Inline Duct Fan (AEE Series)": {
        "AEE-100G": {
            "min_cfm": 60, "max_cfm": 125, "free_air_cmh": 290, "max_pa": 290,
            "sp_range_mmwc": "25 - 10", "rpm": 2500, "db": 48, "nc": "NC-40",
            "power": "85 W", "duct": "4 inch (100 mm)",
            "dim_w": 242, "dim_d": 202, "dim_h": 242, "cutout": "Ø 97.5 mm Duct",
            "weight_kg": 3.8, "photo_type": "circular_duct", "ga_type": "circular_duct"
        },
        "AEE-125G": {
            "min_cfm": 90, "max_cfm": 165, "free_air_cmh": 370, "max_pa": 350,
            "sp_range_mmwc": "30 - 8", "rpm": 2500, "db": 49, "nc": "NC-40",
            "power": "75 W", "duct": "5 inch (125 mm)",
            "dim_w": 242, "dim_d": 224, "dim_h": 242, "cutout": "Ø 123 mm Duct",
            "weight_kg": 3.9, "photo_type": "circular_duct", "ga_type": "circular_duct"
        },
        "AEE-150G": {
            "min_cfm": 135, "max_cfm": 350, "free_air_cmh": 740, "max_pa": 325,
            "sp_range_mmwc": "30 - 8", "rpm": 2500, "db": 49, "nc": "NC-40",
            "power": "89 W", "duct": "6 inch (150 mm)",
            "dim_w": 333, "dim_d": 224, "dim_h": 333, "cutout": "Ø 147 mm Duct",
            "weight_kg": 5.4, "photo_type": "circular_duct", "ga_type": "circular_duct"
        },
        "AEE-200G": {
            "min_cfm": 175, "max_cfm": 470, "free_air_cmh": 1020, "max_pa": 520,
            "sp_range_mmwc": "42 - 10", "rpm": 2500, "db": 52, "nc": "NC-45",
            "power": "127 W", "duct": "8 inch (200 mm)",
            "dim_w": 333, "dim_d": 224, "dim_h": 333, "cutout": "Ø 198 mm Duct",
            "weight_kg": 6.2, "photo_type": "circular_duct", "ga_type": "circular_duct"
        },
        "AEE-250G": {
            "min_cfm": 115, "max_cfm": 530, "free_air_cmh": 1050, "max_pa": 550,
            "sp_range_mmwc": "50 - 15", "rpm": 2500, "db": 52, "nc": "NC-45",
            "power": "168 W", "duct": "10 inch (250 mm)",
            "dim_w": 333, "dim_d": 206, "dim_h": 333, "cutout": "Ø 248 mm Duct",
            "weight_kg": 6.2, "photo_type": "circular_duct", "ga_type": "circular_duct"
        },
        "AEE-315G": {
            "min_cfm": 235, "max_cfm": 825, "free_air_cmh": 1600, "max_pa": 650,
            "sp_range_mmwc": "55 - 20", "rpm": 2500, "db": 54, "nc": "NC-45",
            "power": "223 W", "duct": "12 inch (315 mm)",
            "dim_w": 401, "dim_d": 233, "dim_h": 401, "cutout": "Ø 315 mm Duct",
            "weight_kg": 8.5, "photo_type": "circular_duct", "ga_type": "circular_duct"
        },
        "AEE-400G": {
            "min_cfm": 440, "max_cfm": 1300, "free_air_cmh": 2500, "max_pa": 325,
            "sp_range_mmwc": "30 - 15", "rpm": 1580, "db": 55, "nc": "NC-50",
            "power": "168 W", "duct": "16 inch (400 mm)",
            "dim_w": 505, "dim_d": 410, "dim_h": 505, "cutout": "Ø 350 mm Duct",
            "weight_kg": 17.8, "photo_type": "circular_duct", "ga_type": "circular_duct"
        },
    },
    "KRUGER - Inline Direct Driven Cabinet Fan (CCD / CCE Series)": {
        "CCD / CCE 140": {
            "min_cfm": 145, "max_cfm": 235, "free_air_cmh": 641, "max_pa": 157,
            "sp_range_mmwc": "10 - 6", "rpm": 1450, "db": 61, "nc": "NC-55",
            "power": "112 W", "duct": "198 x 111 mm",
            "dim_w": 403, "dim_d": 316, "dim_h": 268, "cutout": "In: 210x160 | Out: 198x111 mm",
            "weight_kg": 8.5, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCD / CCE 160": {
            "min_cfm": 115, "max_cfm": 365, "free_air_cmh": 914, "max_pa": 258,
            "sp_range_mmwc": "15 - 8", "rpm": 1400, "db": 52, "nc": "NC-45",
            "power": "148 W", "duct": "204 x 204 mm",
            "dim_w": 453, "dim_d": 356, "dim_h": 308, "cutout": "In: 230x270 | Out: 204x204 mm",
            "weight_kg": 12.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCD / CCE 7-7": {
            "min_cfm": 300, "max_cfm": 825, "free_air_cmh": 1577, "max_pa": 318,
            "sp_range_mmwc": "20 - 8", "rpm": 1300, "db": 52, "nc": "NC-45",
            "power": "255 W", "duct": "263 x 232 mm",
            "dim_w": 442, "dim_d": 401, "dim_h": 392, "cutout": "In: 240x344 | Out: 263x232 mm",
            "weight_kg": 15.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCD / CCE 8-8": {
            "min_cfm": 380, "max_cfm": 880, "free_air_cmh": 1613, "max_pa": 437,
            "sp_range_mmwc": "25 - 15", "rpm": 1300, "db": 50, "nc": "NC-45",
            "power": "328 W", "duct": "291 x 260 mm",
            "dim_w": 502, "dim_d": 451, "dim_h": 442, "cutout": "In: 291x384 | Out: 291x260 mm",
            "weight_kg": 18.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCD / CCE 9-7T": {
            "min_cfm": 440, "max_cfm": 1030, "free_air_cmh": 1879, "max_pa": 513,
            "sp_range_mmwc": "35 - 15", "rpm": 1200, "db": 51, "nc": "NC-45",
            "power": "560 W", "duct": "236 x 266 mm",
            "dim_w": 572, "dim_d": 401, "dim_h": 393, "cutout": "In: 348x322 | Out: 236x266 mm",
            "weight_kg": 20.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCD / CCE 9-7": {
            "min_cfm": 500, "max_cfm": 1090, "free_air_cmh": 2084, "max_pa": 568,
            "sp_range_mmwc": "35 - 20", "rpm": 1200, "db": 47, "nc": "NC-40",
            "power": "590 W", "duct": "236 x 266 mm",
            "dim_w": 573, "dim_d": 451, "dim_h": 442, "cutout": "In: 348x382 | Out: 236x266 mm",
            "weight_kg": 22.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCD / CCE 9-9T": {
            "min_cfm": 300, "max_cfm": 1325, "free_air_cmh": 2426, "max_pa": 556,
            "sp_range_mmwc": "40 - 15", "rpm": 1300, "db": 56, "nc": "NC-50",
            "power": "780 W", "duct": "302 x 266 mm",
            "dim_w": 572, "dim_d": 401, "dim_h": 393, "cutout": "In: 348x322 | Out: 302x266 mm",
            "weight_kg": 22.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCD / CCE 9-9": {
            "min_cfm": 300, "max_cfm": 1420, "free_air_cmh": 2574, "max_pa": 522,
            "sp_range_mmwc": "40 - 12", "rpm": 1300, "db": 51, "nc": "NC-45",
            "power": "800 W", "duct": "302 x 266 mm",
            "dim_w": 573, "dim_d": 451, "dim_h": 442, "cutout": "In: 348x382 | Out: 302x266 mm",
            "weight_kg": 24.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCD / CCE 10-8": {
            "min_cfm": 300, "max_cfm": 1900, "free_air_cmh": 3639, "max_pa": 740,
            "sp_range_mmwc": "55 - 30", "rpm": 1300, "db": 59, "nc": "NC-50",
            "power": "1370 W", "duct": "269 x 293 mm",
            "dim_w": 652, "dim_d": 561, "dim_h": 502, "cutout": "In: 410x462 | Out: 269x293 mm",
            "weight_kg": 30.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCD / CCE 10-10": {
            "min_cfm": 300, "max_cfm": 2060, "free_air_cmh": 3857, "max_pa": 752,
            "sp_range_mmwc": "60 - 25", "rpm": 1300, "db": 59, "nc": "NC-50",
            "power": "1420 W", "duct": "335 x 293 mm",
            "dim_w": 652, "dim_d": 561, "dim_h": 502, "cutout": "In: 410x462 | Out: 335x293 mm",
            "weight_kg": 32.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCD / CCE 12-9": {
            "min_cfm": 300, "max_cfm": 2650, "free_air_cmh": 4547, "max_pa": 427,
            "sp_range_mmwc": "50 - 15", "rpm": 940, "db": 59, "nc": "NC-50",
            "power": "1150 W", "duct": "313 x 345 mm",
            "dim_w": 743, "dim_d": 631, "dim_h": 573, "cutout": "In: 510x547 | Out: 313x345 mm",
            "weight_kg": 38.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCD / CCE 12-12": {
            "min_cfm": 300, "max_cfm": 2825, "free_air_cmh": 5200, "max_pa": 455,
            "sp_range_mmwc": "35 - 10", "rpm": 940, "db": 62, "nc": "NC-55",
            "power": "1220 W", "duct": "399 x 345 mm",
            "dim_w": 743, "dim_d": 631, "dim_h": 573, "cutout": "In: 510x547 | Out: 399x345 mm",
            "weight_kg": 40.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCE 15-11 (3Ph)": {
            "min_cfm": 2000, "max_cfm": 5750, "free_air_cmh": 9770, "max_pa": 570,
            "sp_range_mmwc": "55 - 15", "rpm": 950, "db": 65, "nc": "NC-60",
            "power": "3563 W", "duct": "377 x 408 mm",
            "dim_w": 843, "dim_d": 711, "dim_h": 743, "cutout": "In: 620x626 | Out: 377x408 mm",
            "weight_kg": 74.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCE 15-15 (3Ph)": {
            "min_cfm": 2500, "max_cfm": 6760, "free_air_cmh": 11490, "max_pa": 577,
            "sp_range_mmwc": "55 - 15", "rpm": 950, "db": 68, "nc": "NC-60",
            "power": "3987 W", "duct": "475 x 408 mm",
            "dim_w": 843, "dim_d": 711, "dim_h": 743, "cutout": "In: 620x626 | Out: 475x408 mm",
            "weight_kg": 84.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCE 18-13 (3Ph)": {
            "min_cfm": 4000, "max_cfm": 9690, "free_air_cmh": 16463, "max_pa": 710,
            "sp_range_mmwc": "70 - 20", "rpm": 960, "db": 71, "nc": "NC-65",
            "power": "7953 W", "duct": "434 x 482 mm",
            "dim_w": 1063, "dim_d": 801, "dim_h": 843, "cutout": "In: 717x760 | Out: 434x482 mm",
            "weight_kg": 121.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
        "CCE 18-18 (3Ph)": {
            "min_cfm": 4500, "max_cfm": 10970, "free_air_cmh": 18645, "max_pa": 745,
            "sp_range_mmwc": "72 - 20", "rpm": 960, "db": 71, "nc": "NC-65",
            "power": "8511 W", "duct": "561 x 482 mm",
            "dim_w": 1063, "dim_d": 801, "dim_h": 843, "cutout": "In: 717x760 | Out: 561x482 mm",
            "weight_kg": 127.0, "photo_type": "cabinet_fan", "ga_type": "cabinet_fan"
        },
    },
    "KRUGER - Inline Centrifugal Duct Fan (TSK II Series)": {
        "TSK II 100L": {
            "min_cfm": 70, "max_cfm": 115, "free_air_cmh": 265, "max_pa": 330,
            "sp_range_mmwc": "20 - 10", "rpm": 2500, "db": 52, "nc": "NC-45",
            "power": "73 W", "duct": "4 inch (100 mm)",
            "dim_w": 243, "dim_d": 194, "dim_h": 243, "cutout": "Ø 98 mm Spigot",
            "weight_kg": 3.0, "photo_type": "circular_duct", "ga_type": "circular_duct"
        },
        "TSK II 125L": {
            "min_cfm": 70, "max_cfm": 165, "free_air_cmh": 395, "max_pa": 330,
            "sp_range_mmwc": "25 - 10", "rpm": 2450, "db": 51, "nc": "NC-45",
            "power": "75 W", "duct": "5 inch (125 mm)",
            "dim_w": 243, "dim_d": 195, "dim_h": 243, "cutout": "Ø 123 mm Spigot",
            "weight_kg": 3.0, "photo_type": "circular_duct", "ga_type": "circular_duct"
        },
        "TSK II 160L": {
            "min_cfm": 95, "max_cfm": 330, "free_air_cmh": 726, "max_pa": 410,
            "sp_range_mmwc": "35 - 10", "rpm": 2650, "db": 59, "nc": "NC-50",
            "power": "121 W", "duct": "6.3 inch (160 mm)",
            "dim_w": 333, "dim_d": 222, "dim_h": 333, "cutout": "Ø 157 mm Spigot",
            "weight_kg": 5.0, "photo_type": "circular_duct", "ga_type": "circular_duct"
        },
        "TSK II 200L": {
            "min_cfm": 70, "max_cfm": 425, "free_air_cmh": 950, "max_pa": 495,
            "sp_range_mmwc": "45 - 15", "rpm": 2500, "db": 57, "nc": "NC-50",
            "power": "141 W", "duct": "8 inch (200 mm)",
            "dim_w": 333, "dim_d": 223, "dim_h": 333, "cutout": "Ø 198 mm Spigot",
            "weight_kg": 5.0, "photo_type": "circular_duct", "ga_type": "circular_duct"
        },
        "TSK II 250L": {
            "min_cfm": 115, "max_cfm": 470, "free_air_cmh": 1020, "max_pa": 500,
            "sp_range_mmwc": "45 - 18", "rpm": 2600, "db": 59, "nc": "NC-50",
            "power": "140 W", "duct": "10 inch (250 mm)",
            "dim_w": 333, "dim_d": 206, "dim_h": 333, "cutout": "Ø 248 mm Spigot",
            "weight_kg": 6.0, "photo_type": "circular_duct", "ga_type": "circular_duct"
        },
        "TSK II 315L": {
            "min_cfm": 115, "max_cfm": 800, "free_air_cmh": 1609, "max_pa": 745,
            "sp_range_mmwc": "65 - 15", "rpm": 2600, "db": 60, "nc": "NC-55",
            "power": "300 W", "duct": "12.5 inch (315 mm)",
            "dim_w": 401, "dim_d": 230, "dim_h": 401, "cutout": "Ø 312 mm Spigot",
            "weight_kg": 8.0, "photo_type": "circular_duct", "ga_type": "circular_duct"
        },
    },
    "KRUGER - Ceiling Mounted Cassette (KCE Series)": {
        "KCE 100X": {
            "min_cfm": 15, "max_cfm": 30, "free_air_cmh": 73, "max_pa": 36,
            "sp_range_mmwc": "3 - 2", "rpm": 1275, "db": 39, "nc": "NC-30",
            "power": "21 W", "duct": "80 mm",
            "dim_w": 200, "dim_d": 200, "dim_h": 114, "cutout": "180 x 180 mm",
            "weight_kg": 1.1, "photo_type": "cassette_grille", "ga_type": "cassette"
        },
        "KCE 120X": {
            "min_cfm": 25, "max_cfm": 55, "free_air_cmh": 128, "max_pa": 48,
            "sp_range_mmwc": "4 - 2", "rpm": 1175, "db": 42, "nc": "NC-35",
            "power": "25 W", "duct": "100 mm",
            "dim_w": 280, "dim_d": 280, "dim_h": 178, "cutout": "225 x 225 mm",
            "weight_kg": 1.5, "photo_type": "cassette_grille", "ga_type": "cassette"
        },
        "KCE 160X": {
            "min_cfm": 35, "max_cfm": 80, "free_air_cmh": 174, "max_pa": 105,
            "sp_range_mmwc": "9 - 4", "rpm": 1045, "db": 47, "nc": "NC-40",
            "power": "28 W", "duct": "100 mm",
            "dim_w": 310, "dim_d": 310, "dim_h": 193, "cutout": "266 x 266 mm",
            "weight_kg": 1.5, "photo_type": "cassette_grille", "ga_type": "cassette"
        },
        "KCE 250X": {
            "min_cfm": 50, "max_cfm": 115, "free_air_cmh": 257, "max_pa": 116,
            "sp_range_mmwc": "8 - 4", "rpm": 890, "db": 42, "nc": "NC-35",
            "power": "35 W", "duct": "148 mm",
            "dim_w": 366, "dim_d": 366, "dim_h": 204, "cutout": "308 x 308 mm",
            "weight_kg": 2.6, "photo_type": "cassette_grille", "ga_type": "cassette"
        },
        "KCE 300M": {
            "min_cfm": 60, "max_cfm": 140, "free_air_cmh": 327, "max_pa": 103,
            "sp_range_mmwc": "9 - 5", "rpm": 900, "db": 45, "nc": "NC-40",
            "power": "35 W", "duct": "145 mm",
            "dim_w": 307, "dim_d": 307, "dim_h": 245, "cutout": "260 x 260 mm",
            "weight_kg": 5.0, "photo_type": "cassette_grille", "ga_type": "cassette"
        },
        "KCE 400M": {
            "min_cfm": 60, "max_cfm": 175, "free_air_cmh": 445, "max_pa": 163,
            "sp_range_mmwc": "15 - 8", "rpm": 935, "db": 47, "nc": "NC-40",
            "power": "48 W", "duct": "145 mm",
            "dim_w": 360, "dim_d": 360, "dim_h": 245, "cutout": "310 x 310 mm",
            "weight_kg": 6.5, "photo_type": "cassette_grille", "ga_type": "cassette"
        },
        "KCE 600M": {
            "min_cfm": 150, "max_cfm": 235, "free_air_cmh": 585, "max_pa": 211,
            "sp_range_mmwc": "18 - 8", "rpm": 890, "db": 48, "nc": "NC-40",
            "power": "95 W", "duct": "145 mm",
            "dim_w": 424, "dim_d": 424, "dim_h": 245, "cutout": "375 x 375 mm",
            "weight_kg": 9.0, "photo_type": "cassette_grille", "ga_type": "cassette"
        },
    },
    "KRUGER - Wall Mounted Toilet Exhaust (DWA Series)": {
        "DWA 100": {
            "min_cfm": 25, "max_cfm": 40, "free_air_cmh": 95, "max_pa": 45,
            "sp_range_mmwc": "2", "rpm": 2500, "db": 40, "nc": "NC-35",
            "power": "13 W", "duct": "100 mm",
            "dim_w": 158, "dim_d": 85, "dim_h": 158, "cutout": "Ø 100 mm Hole",
            "weight_kg": 0.44, "photo_type": "wall_axial", "ga_type": "wall_axial"
        },
        "DWA 200": {
            "min_cfm": 60, "max_cfm": 90, "free_air_cmh": 185, "max_pa": 48,
            "sp_range_mmwc": "3 - 2", "rpm": 2500, "db": 45, "nc": "NC-40",
            "power": "20 W", "duct": "125 mm",
            "dim_w": 180, "dim_d": 108, "dim_h": 180, "cutout": "Ø 125 mm Hole",
            "weight_kg": 0.80, "photo_type": "wall_axial", "ga_type": "wall_axial"
        },
        "DWA 300": {
            "min_cfm": 55, "max_cfm": 115, "free_air_cmh": 280, "max_pa": 72,
            "sp_range_mmwc": "5 - 3", "rpm": 2200, "db": 47, "nc": "NC-40",
            "power": "35 W", "duct": "160 mm",
            "dim_w": 200, "dim_d": 129, "dim_h": 200, "cutout": "Ø 160 mm Hole",
            "weight_kg": 1.44, "photo_type": "wall_axial", "ga_type": "wall_axial"
        },
    },
}
