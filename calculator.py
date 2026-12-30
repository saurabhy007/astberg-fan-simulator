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


def get_models_for_cfm(
    target_cfm: float,
    selected_series: str = "All Series",
    brand_filter: str = "All Brands",
):
    target_cfm = float(target_cfm) if target_cfm is not None else 100.0
    selected_series = selected_series if selected_series else "All Series"
    brand_filter = brand_filter if brand_filter else "All Brands"

    eligible_models = []
    all_table_rows = []

    for series_name, models in CATALOG.items():
        if brand_filter != "All Brands" and not series_name.upper().startswith(
            brand_filter.upper()
        ):
            continue
        if selected_series != "All Series" and series_name != selected_series:
            continue

        for model_name, info in models.items():
            static_mmwc, eff_db = calc_point_metrics(info, target_cfm)
            max_free_cfm = round(info["free_air_cmh"] * CMH_TO_CFM, 0)
            max_static_mmwc = round(info["max_pa"] * PA_TO_MMWC, 2)

            in_working_range = info["min_cfm"] <= target_cfm <= info["max_cfm"]
            can_deliver = target_cfm <= max_free_cfm

            if in_working_range:
                status = "✅ Optimal Range"
            elif can_deliver:
                status = "⚠️ Usable (Off-Peak)"
            else:
                status = "❌ Undersized"

            eff_nc = db_to_nc(eff_db) if eff_db is not None else info["nc"]
            dim_summary = f"{info['dim_w']} x {info['dim_d']} x {info['dim_h']}"
            intake_m = info.get("intake_mouth", info["duct"])
            outlet_m = info.get("outlet_mouth", info["duct"])

            row = {
                "Series": series_name,
                "Model": model_name,
                "Working CFM Range": f"{info['min_cfm']} - {info['max_cfm']}",
                "Min CFM": info["min_cfm"],
                "Max Working CFM": info["max_cfm"],
                "Max Static Range (mm WC)": info["sp_range_mmwc"],
                "Peak Static @ Shutoff (mm WC)": max_static_mmwc,
                f"Static @ {int(target_cfm)} CFM (mm WC)": (
                    static_mmwc if static_mmwc is not None else 0.0
                ),
                f"Noise @ {int(target_cfm)} CFM dB(A)": (
                    eff_db if eff_db is not None else 0.0
                ),
                "Catalog Noise dB(A)": info["db"],
                "NC Rating": eff_nc,
                "W x D x H (mm)": dim_summary,
                "Intake Mouth": intake_m,
                "Outlet Mouth": outlet_m,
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
