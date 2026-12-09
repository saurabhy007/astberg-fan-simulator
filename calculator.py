# calculator.py
from catalog_data import CATALOG, CMH_TO_CFM, PA_TO_MMWC


def evaluate_fans(selected_series: str, target_flow: float, target_sp: float, is_imperial: bool):
    """
    Calculates exact maximum static pressure (mm WC & Pa) at the user's inserted flow rate
    across all models (or a specific series) WITHOUT any dB(A) filtering.
    """
    if selected_series == "All Product Series":
        series_items = CATALOG.items()
    else:
        series_items = [(selected_series, CATALOG[selected_series])]

    valid_matches = []
    all_capable_models = []

    for series_name, models_dict in series_items:
        for model, info in models_dict.items():
            for speed_name, (max_cmh, max_pa, rpm, _db_a) in info["speeds"].items():
                max_q = max_cmh * CMH_TO_CFM if is_imperial else float(max_cmh)
                max_p = max_pa * PA_TO_MMWC if is_imperial else float(max_pa)

                # Only evaluate fans capable of delivering the requested airflow
                if target_flow <= max_q:
                    # Parabolic fan curve approximation: P = P_max * (1 - (Q / Q_max)^2)
                    ratio_sq = (target_flow / max_q) ** 2
                    avail_p = max_p * (1 - ratio_sq)
                    avail_pa_raw = max_pa * (1 - ratio_sq)
                    avail_mmwc_raw = avail_pa_raw * PA_TO_MMWC

                    meets_req = avail_p >= target_sp

                    row = {
                        "Series": series_name,
                        "Model Number": model,
                        "Speed": speed_name,
                        "RPM": rpm,
                        "Max Static @ Inserted Flow (mm WC)": round(avail_mmwc_raw, 2),
                        "Max Static @ Inserted Flow (Pa)": round(avail_pa_raw, 1),
                        "Free Air Max (CFM)": round(max_cmh * CMH_TO_CFM, 0),
                        "Free Air Max (m³/h)": max_cmh,
                        "Power": info["power"],
                        "Phase": info["phase"],
                        "Duct / Outlet": info["duct"],
                        "Meets Static Req?": "✅ Yes" if meets_req else "❌ Low Static",
                        "avail_p": avail_p,
                        "max_q": max_q,
                        "max_p": max_p,
                    }
                    all_capable_models.append(row)

                    if meets_req:
                        # Best Efficiency Point (BEP) ~ 58% of free-air flow
                        optimal_q = max_q * 0.58
                        bep_distance = abs(target_flow - optimal_q)
                        row_match = row.copy()
                        row_match["score"] = bep_distance
                        valid_matches.append(row_match)

    # Sort valid matches by Best Efficiency Point proximity
    valid_matches.sort(key=lambda x: x["score"])

    # Sort all capable models by highest available static pressure at the inserted flow
    all_capable_models.sort(key=lambda x: x["Max Static @ Inserted Flow (mm WC)"], reverse=True)

    return valid_matches, all_capable_models
