import io
import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="HVAC Fan Selection Manual", page_icon="🌀", layout="wide")

st.markdown("""
<style>
    .result-box { background-color: #f8f9fa; border-left: 5px solid #0d6efd; padding: 16px; border-radius: 6px; margin-bottom: 12px; color: #111; }
    .upgrade-box { background-color: #f1f8f5; border-left: 5px solid #198754; padding: 16px; border-radius: 6px; margin-bottom: 12px; color: #111; }
    .result-box h4, .upgrade-box h4 { margin: 0 0 8px 0; }
    .big-val { font-size: 18px; font-weight: 700; color: #0d6efd; }
    .green-val { font-size: 18px; font-weight: 700; color: #198754; }
</style>
""", unsafe_allow_html=True)

CMH_TO_CFM = 1 / 1.69901
PA_TO_MMWC = 1 / 9.80665

CATALOG = {
    "ASTBERG - Ceiling Mounted Cassette (APT Series)": {
        "APT10-21S": {"min_cfm": 30, "max_cfm": 60, "free_air_cmh": 150, "max_pa": 100, "sp_range_mmwc": "8 - 6", "rpm": 1350, "db": 33, "power": "25 W", "duct": "4 inch (100 mm)"},
        "APT10-24SL": {"min_cfm": 45, "max_cfm": 90, "free_air_cmh": 200, "max_pa": 110, "sp_range_mmwc": "9 - 6", "rpm": 1400, "db": 35, "power": "30 W", "duct": "4 inch (100 mm)"},
        "APT15-27SL": {"min_cfm": 55, "max_cfm": 120, "free_air_cmh": 300, "max_pa": 120, "sp_range_mmwc": "10 - 5", "rpm": 1400, "db": 33, "power": "45 W", "duct": "6 inch (150 mm)"},
        "ASL-1005 (With LED)": {"min_cfm": 50, "max_cfm": 118, "free_air_cmh": 200, "max_pa": 140, "sp_range_mmwc": "14 - 4", "rpm": 1400, "db": 33, "power": "30 W + 15 W LED", "duct": "4 inch (100 mm)"},
    },
    "ASTBERG - Mixed Flow Inline Duct Fan (AF Series)": {
        "AF-100 / AF-100P": {"min_cfm": 30, "max_cfm": 80, "free_air_cmh": 198, "max_pa": 156, "sp_range_mmwc": "11 - 8", "rpm": 2200, "db": 31, "power": "26 W", "duct": "4 inch (100 mm)"},
        "AF-125 / AF-125P": {"min_cfm": 40, "max_cfm": 120, "free_air_cmh": 284, "max_pa": 159, "sp_range_mmwc": "12 - 7", "rpm": 2250, "db": 31, "power": "33 W", "duct": "5 inch (125 mm)"},
        "AF-150 / AF-150P": {"min_cfm": 80, "max_cfm": 240, "free_air_cmh": 530, "max_pa": 300, "sp_range_mmwc": "17 - 8", "rpm": 2550, "db": 33, "power": "54 W", "duct": "6 inch (150 mm)"},
        "AF-200 / AF-200P": {"min_cfm": 100, "max_cfm": 400, "free_air_cmh": 840, "max_pa": 352, "sp_range_mmwc": "25 - 10", "rpm": 2450, "db": 63, "power": "128 W", "duct": "8 inch (200 mm)"},
        "AF-250 / AF-250P": {"min_cfm": 170, "max_cfm": 680, "free_air_cmh": 1405, "max_pa": 488, "sp_range_mmwc": "40 - 20", "rpm": 2450, "db": 66, "power": "225 W", "duct": "10 inch (250 mm)"},
        "AF-315 / AF-315P": {"min_cfm": 260, "max_cfm": 910, "free_air_cmh": 2206, "max_pa": 693, "sp_range_mmwc": "25 - 18", "rpm": 2350, "db": 69, "power": "390 W", "duct": "12 inch (315 mm)"},
    },
    "ASTBERG - Mixed Flow EC Motor (AEC Series)": {
        "AEC-150": {"min_cfm": 115, "max_cfm": 250, "free_air_cmh": 530, "max_pa": 350, "sp_range_mmwc": "30 - 10", "rpm": 2550, "db": 45, "power": "50 W", "duct": "6 inch (150 mm)"},
        "AEC-160": {"min_cfm": 175, "max_cfm": 410, "free_air_cmh": 798, "max_pa": 542, "sp_range_mmwc": "50 - 20", "rpm": 4330, "db": 52, "power": "77 W", "duct": "6.3 inch (160 mm)"},
        "AEC-200": {"min_cfm": 300, "max_cfm": 650, "free_air_cmh": 1292, "max_pa": 485, "sp_range_mmwc": "45 - 15", "rpm": 3550, "db": 56, "power": "110 W", "duct": "8 inch (200 mm)"},
    },
    "ASTBERG - Circular Inline Duct Fan (AEE Series)": {
        "AEE-100G": {"min_cfm": 60, "max_cfm": 125, "free_air_cmh": 290, "max_pa": 290, "sp_range_mmwc": "25 - 10", "rpm": 2500, "db": 48, "power": "85 W", "duct": "4 inch (100 mm)"},
        "AEE-125G": {"min_cfm": 90, "max_cfm": 165, "free_air_cmh": 370, "max_pa": 350, "sp_range_mmwc": "30 - 8", "rpm": 2500, "db": 49, "power": "75 W", "duct": "5 inch (125 mm)"},
        "AEE-150G": {"min_cfm": 135, "max_cfm": 350, "free_air_cmh": 740, "max_pa": 325, "sp_range_mmwc": "30 - 8", "rpm": 2500, "db": 49, "power": "89 W", "duct": "6 inch (150 mm)"},
        "AEE-200G": {"min_cfm": 175, "max_cfm": 470, "free_air_cmh": 1020, "max_pa": 520, "sp_range_mmwc": "42 - 10", "rpm": 2500, "db": 52, "power": "127 W", "duct": "8 inch (200 mm)"},
        "AEE-250G": {"min_cfm": 115, "max_cfm": 530, "free_air_cmh": 1050, "max_pa": 550, "sp_range_mmwc": "50 - 15", "rpm": 2500, "db": 52, "power": "168 W", "duct": "10 inch (250 mm)"},
        "AEE-315G": {"min_cfm": 235, "max_cfm": 825, "free_air_cmh": 1600, "max_pa": 650, "sp_range_mmwc": "55 - 20", "rpm": 2500, "db": 54, "power": "223 W", "duct": "12 inch (315 mm)"},
        "AEE-400G": {"min_cfm": 440, "max_cfm": 1300, "free_air_cmh": 2500, "max_pa": 325, "sp_range_mmwc": "30 - 15", "rpm": 1580, "db": 55, "power": "168 W", "duct": "16 inch (400 mm)"},
    },
    "KRUGER - Inline Direct Driven Cabinet Fan (CCD / CCE Series)": {
        "CCD / CCE 140": {"min_cfm": 145, "max_cfm": 235, "free_air_cmh": 641, "max_pa": 157, "sp_range_mmwc": "10 - 6", "rpm": 1450, "db": 61, "power": "112 W", "duct": "198 x 111 mm"},
        "CCD / CCE 160": {"min_cfm": 115, "max_cfm": 365, "free_air_cmh": 914, "max_pa": 258, "sp_range_mmwc": "15 - 8", "rpm": 1400, "db": 52, "power": "148 W", "duct": "204 x 204 mm"},
        "CCD / CCE 7-7": {"min_cfm": 300, "max_cfm": 825, "free_air_cmh": 1577, "max_pa": 318, "sp_range_mmwc": "20 - 8", "rpm": 1300, "db": 52, "power": "255 W", "duct": "263 x 232 mm"},
        "CCD / CCE 8-8": {"min_cfm": 380, "max_cfm": 880, "free_air_cmh": 1613, "max_pa": 437, "sp_range_mmwc": "25 - 15", "rpm": 1300, "db": 50, "power": "328 W", "duct": "291 x 260 mm"},
        "CCD / CCE 9-7T": {"min_cfm": 440, "max_cfm": 1030, "free_air_cmh": 1879, "max_pa": 513, "sp_range_mmwc": "35 - 15", "rpm": 1200, "db": 51, "power": "560 W", "duct": "236 x 266 mm"},
        "CCD / CCE 9-7": {"min_cfm": 500, "max_cfm": 1090, "free_air_cmh": 2084, "max_pa": 568, "sp_range_mmwc": "35 - 20", "rpm": 1200, "db": 47, "power": "590 W", "duct": "236 x 266 mm"},
        "CCD / CCE 9-9T": {"min_cfm": 300, "max_cfm": 1325, "free_air_cmh": 2426, "max_pa": 556, "sp_range_mmwc": "40 - 15", "rpm": 1300, "db": 56, "power": "780 W", "duct": "302 x 266 mm"},
        "CCD / CCE 9-9": {"min_cfm": 300, "max_cfm": 1420, "free_air_cmh": 2574, "max_pa": 522, "sp_range_mmwc": "40 - 12", "rpm": 1300, "db": 51, "power": "800 W", "duct": "302 x 266 mm"},
        "CCD / CCE 10-8": {"min_cfm": 300, "max_cfm": 1900, "free_air_cmh": 3639, "max_pa": 740, "sp_range_mmwc": "55 - 30", "rpm": 1300, "db": 59, "power": "1370 W", "duct": "269 x 293 mm"},
        "CCD / CCE 10-10": {"min_cfm": 300, "max_cfm": 2060, "free_air_cmh": 3857, "max_pa": 752, "sp_range_mmwc": "60 - 25", "rpm": 1300, "db": 59, "power": "1420 W", "duct": "335 x 293 mm"},
        "CCD / CCE 12-9": {"min_cfm": 300, "max_cfm": 2650, "free_air_cmh": 4547, "max_pa": 427, "sp_range_mmwc": "50 - 15", "rpm": 940, "db": 59, "power": "1150 W", "duct": "313 x 345 mm"},
        "CCD / CCE 12-12": {"min_cfm": 300, "max_cfm": 2825, "free_air_cmh": 5200, "max_pa": 455, "sp_range_mmwc": "35 - 10", "rpm": 940, "db": 62, "power": "1220 W", "duct": "399 x 345 mm"},
        "CCE 15-11 (3Ph)": {"min_cfm": 2000, "max_cfm": 5750, "free_air_cmh": 9770, "max_pa": 570, "sp_range_mmwc": "55 - 15", "rpm": 950, "db": 65, "power": "3563 W", "duct": "377 x 408 mm"},
        "CCE 15-15 (3Ph)": {"min_cfm": 2500, "max_cfm": 6760, "free_air_cmh": 11490, "max_pa": 577, "sp_range_mmwc": "55 - 15", "rpm": 950, "db": 68, "power": "3987 W", "duct": "475 x 408 mm"},
        "CCE 18-13 (3Ph)": {"min_cfm": 4000, "max_cfm": 9690, "free_air_cmh": 16463, "max_pa": 710, "sp_range_mmwc": "70 - 20", "rpm": 960, "db": 71, "power": "7953 W", "duct": "434 x 482 mm"},
        "CCE 18-18 (3Ph)": {"min_cfm": 4500, "max_cfm": 10970, "free_air_cmh": 18645, "max_pa": 745, "sp_range_mmwc": "72 - 20", "rpm": 960, "db": 71, "power": "8511 W", "duct": "561 x 482 mm"},
    },
    "KRUGER - Inline Centrifugal Duct Fan (TSK II Series)": {
        "TSK II 100L": {"min_cfm": 70, "max_cfm": 115, "free_air_cmh": 265, "max_pa": 330, "sp_range_mmwc": "20 - 10", "rpm": 2500, "db": 52, "power": "73 W", "duct": "4 inch (100 mm)"},
        "TSK II 125L": {"min_cfm": 70, "max_cfm": 165, "free_air_cmh": 395, "max_pa": 330, "sp_range_mmwc": "25 - 10", "rpm": 2450, "db": 51, "power": "75 W", "duct": "5 inch (125 mm)"},
        "TSK II 160L": {"min_cfm": 95, "max_cfm": 330, "free_air_cmh": 726, "max_pa": 410, "sp_range_mmwc": "35 - 10", "rpm": 2650, "db": 59, "power": "121 W", "duct": "6.3 inch (160 mm)"},
        "TSK II 200L": {"min_cfm": 70, "max_cfm": 425, "free_air_cmh": 950, "max_pa": 495, "sp_range_mmwc": "45 - 15", "rpm": 2500, "db": 57, "power": "141 W", "duct": "8 inch (200 mm)"},
        "TSK II 250L": {"min_cfm": 115, "max_cfm": 470, "free_air_cmh": 1020, "max_pa": 500, "sp_range_mmwc": "45 - 18", "rpm": 2600, "db": 59, "power": "140 W", "duct": "10 inch (250 mm)"},
        "TSK II 315L": {"min_cfm": 115, "max_cfm": 800, "free_air_cmh": 1609, "max_pa": 745, "sp_range_mmwc": "65 - 15", "rpm": 2600, "db": 60, "power": "300 W", "duct": "12.5 inch (315 mm)"},
    },
    "KRUGER - Ceiling Mounted Cassette (KCE Series)": {
        "KCE 100X": {"min_cfm": 15, "max_cfm": 30, "free_air_cmh": 73, "max_pa": 36, "sp_range_mmwc": "3 - 2", "rpm": 1275, "db": 39, "power": "21 W", "duct": "80 mm"},
        "KCE 120X": {"min_cfm": 25, "max_cfm": 55, "free_air_cmh": 128, "max_pa": 48, "sp_range_mmwc": "4 - 2", "rpm": 1175, "db": 42, "power": "25 W", "duct": "100 mm"},
        "KCE 160X": {"min_cfm": 35, "max_cfm": 80, "free_air_cmh": 174, "max_pa": 105, "sp_range_mmwc": "9 - 4", "rpm": 1045, "db": 47, "power": "28 W", "duct": "100 mm"},
        "KCE 250X": {"min_cfm": 50, "max_cfm": 115, "free_air_cmh": 257, "max_pa": 116, "sp_range_mmwc": "8 - 4", "rpm": 890, "db": 42, "power": "35 W", "duct": "148 mm"},
        "KCE 300M": {"min_cfm": 60, "max_cfm": 140, "free_air_cmh": 327, "max_pa": 103, "sp_range_mmwc": "9 - 5", "rpm": 900, "db": 45, "power": "35 W", "duct": "145 mm"},
        "KCE 400M": {"min_cfm": 60, "max_cfm": 175, "free_air_cmh": 445, "max_pa": 163, "sp_range_mmwc": "15 - 8", "rpm": 935, "db": 47, "power": "48 W", "duct": "145 mm"},
        "KCE 600M": {"min_cfm": 150, "max_cfm": 235, "free_air_cmh": 585, "max_pa": 211, "sp_range_mmwc": "18 - 8", "rpm": 890, "db": 48, "power": "95 W", "duct": "145 mm"},
    },
    "KRUGER - Wall Mounted Toilet Exhaust (DWA Series)": {
        "DWA 100": {"min_cfm": 25, "max_cfm": 40, "free_air_cmh": 95, "max_pa": 45, "sp_range_mmwc": "2", "rpm": 2500, "db": 40, "power": "13 W", "duct": "100 mm"},
        "DWA 200": {"min_cfm": 60, "max_cfm": 90, "free_air_cmh": 185, "max_pa": 48, "sp_range_mmwc": "3 - 2", "rpm": 2500, "db": 45, "power": "20 W", "duct": "125 mm"},
        "DWA 300": {"min_cfm": 55, "max_cfm": 115, "free_air_cmh": 280, "max_pa": 72, "sp_range_mmwc": "5 - 3", "rpm": 2200, "db": 47, "power": "35 W", "duct": "160 mm"},
    },
}

def calc_point_metrics(info, target_cfm):
    max_free_cfm = info["free_air_cmh"] * CMH_TO_CFM
    max_mmwc = info["max_pa"] * PA_TO_MMWC
    if target_cfm > max_free_cfm:
        return None, None
    load_ratio = target_cfm / max_free_cfm
    static_mmwc = max_mmwc * (1 - load_ratio ** 2)
    effective_db = info["db"] - (1 - load_ratio) * 3.5
    return round(static_mmwc, 2), round(effective_db, 1)

def get_models_for_cfm(target_cfm, selected_series="All Series"):
    eligible_models = list()
    all_table_rows = list()
    for series_name, models in CATALOG.items():
        if selected_series != "All Series" and series_name != selected_series:
            continue
        for model_name, info in models.items():
            static_mmwc, eff_db = calc_point_metrics(info, target_cfm)
            max_free_cfm = round(info["free_air_cmh"] * CMH_TO_CFM, 0)
            max_static_mmwc = round(info["max_pa"] * PA_TO_MMWC, 2)
            in_working_range = (info["min_cfm"] <= target_cfm <= info["max_cfm"])
            can_deliver = (target_cfm <= max_free_cfm)
            status = "✅ Optimal Range" if in_working_range else ("⚠️ Usable (Off-Peak)" if can_deliver else "❌ Undersized")
            row = {
                "Series": series_name, "Model": model_name,
                "Working CFM Range": f"{info['min_cfm']} - {info['max_cfm']}",
                "Min CFM": info["min_cfm"], "Max Working CFM": info["max_cfm"],
                "Max Static Range (mm WC)": info["sp_range_mmwc"],
                "Peak Static @ Shutoff (mm WC)": max_static_mmwc,
                f"Static @ {int(target_cfm)} CFM (mm WC)": static_mmwc if static_mmwc is not None else 0.0,
                f"Noise @ {int(target_cfm)} CFM dB(A)": eff_db if eff_db is not None else 0.0,
                "Catalog Noise dB(A)": info["db"], "RPM": info["rpm"],
                "Power": info["power"], "Duct Size": info["duct"],
                "Status": status, "max_cfm_sort": info["max_cfm"], "free_air_cfm": max_free_cfm,
            }
            all_table_rows.append(row)
            if target_cfm <= info["max_cfm"]:
                eligible_models.append(row)
    eligible_models.sort(key=lambda x: (x["max_cfm_sort"], x["free_air_cfm"]))
    return eligible_models, all_table_rows
st.title("🌀 HVAC Fan Selection & Static/Noise Calculator")

c1, c2 = st.columns(2)
with c1:
    target_cfm = st.number_input("Enter Required Airflow (CFM)", min_value=15.0, max_value=10500.0, value=1000.0, step=25.0)
with c2:
    series_list = ["All Series"] + list(CATALOG.keys())
    selected_series = st.selectbox("Filter by Brand / Fan Series", series_list)

eligible_models, all_table_rows = get_models_for_cfm(target_cfm, selected_series)
static_col = f"Static @ {int(target_cfm)} CFM (mm WC)"
noise_col = f"Noise @ {int(target_cfm)} CFM dB(A)"

tab1, tab2, tab3 = st.tabs([
    "1️⃣ Minimum Model & Higher Model Switch",
    "2️⃣ Excel Master Sheet (All Models)",
    "3️⃣ Specific Model (Min CFM & Max Static)"
])

with tab1:
    if not eligible_models:
        st.error(f"No fan model in **{selected_series}** reaches **{int(target_cfm)} CFM** within its working range. Try selecting **All Series**.")
    else:
        min_fan = eligible_models[0]
        col_min, col_alt = st.columns(2)

        with col_min:
            st.subheader("📌 Minimum Required Fan Model")
            st.markdown(f"""
            <div class="result-box">
                <h4>Minimum Model: {min_fan['Model']}</h4>
                <p><b>Series:</b> {min_fan['Series']}</p>
                <p><b>Working CFM Range:</b> {min_fan['Working CFM Range']} CFM</p>
                <p class="big-val">Static Produced @ {int(target_cfm)} CFM: {min_fan[static_col]} mm WC</p>
                <p class="big-val">Noise Produced @ {int(target_cfm)} CFM: {min_fan[noise_col]} dB(A)</p>
                <p><b>Power / RPM:</b> {min_fan['Power']} | {min_fan['RPM']} RPM | Duct: {min_fan['Duct Size']}</p>
            </div>
            """, unsafe_allow_html=True)

        with col_alt:
            st.subheader("🔄 Switch to a Higher Fan Model (Same CFM)")
            model_options = [f"{m['Model']} ({m['Working CFM Range']} CFM)" for m in eligible_models]
            chosen_idx = st.selectbox(
                "Select Higher / Alternative Model to Compare Static & Noise:",
                range(len(model_options)),
                format_func=lambda i: model_options[i],
                index=min(1, len(model_options) - 1)
            )
            alt_fan = eligible_models[chosen_idx]
            sp_diff = round(alt_fan[static_col] - min_fan[static_col], 2)
            db_diff = round(alt_fan[noise_col] - min_fan[noise_col], 1)
            sp_sign = "+" if sp_diff >= 0 else ""
            db_sign = "+" if db_diff >= 0 else ""

            st.markdown(f"""
            <div class="upgrade-box">
                <h4>Selected Model: {alt_fan['Model']}</h4>
                <p><b>Series:</b> {alt_fan['Series']}</p>
                <p><b>Working CFM Range:</b> {alt_fan['Working CFM Range']} CFM</p>
                <p class="green-val">Static Produced @ {int(target_cfm)} CFM: {alt_fan[static_col]} mm WC ({sp_sign}{sp_diff} mm WC vs Min)</p>
                <p class="green-val">Noise Produced @ {int(target_cfm)} CFM: {alt_fan[noise_col]} dB(A) ({db_sign}{db_diff} dB vs Min)</p>
                <p><b>Power / RPM:</b> {alt_fan['Power']} | {alt_fan['RPM']} RPM | Duct: {alt_fan['Duct Size']}</p>
            </div>
            """, unsafe_allow_html=True)

        st.divider()
        st.subheader(f"📋 Quick Comparison: All Models Delivering {int(target_cfm)} CFM")
        df_eligible = pd.DataFrame(eligible_models)[["Model", "Series", "Working CFM Range", static_col, noise_col, "RPM", "Power", "Duct Size"]]
        st.dataframe(df_eligible, use_container_width=True, hide_index=True)

with tab2:
    st.subheader(f"📊 Excel Reference Sheet — Performance @ {int(target_cfm)} CFM")
    df_excel = pd.DataFrame(all_table_rows)[["Series", "Model", "Working CFM Range", "Max Static Range (mm WC)", static_col, noise_col, "RPM", "Power", "Duct Size", "Status"]]
    st.dataframe(df_excel, use_container_width=True, hide_index=True, height=520)

    b1, b2 = st.columns(2)
    with b1:
        st.download_button("📥 Download CSV Sheet", data=df_excel.to_csv(index=False).encode("utf-8"), file_name=f"HVAC_Fan_Sheet_{int(target_cfm)}CFM.csv", mime="text/csv", use_container_width=True)
    with b2:
        excel_buf = io.BytesIO()
        with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
            df_excel.to_excel(writer, index=False, sheet_name="Fan Selection")
        st.download_button("📊 Download Excel (.xlsx)", data=excel_buf.getvalue(), file_name=f"HVAC_Fan_Sheet_{int(target_cfm)}CFM.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)

with tab3:
    st.subheader("🔎 Specific Fan Model: Min CFM & Max Static Pressure Lookup")
    all_models_flat = list()
    for s_name, m_dict in CATALOG.items():
        if selected_series != "All Series" and s_name != selected_series:
            continue
        for m_name, m_info in m_dict.items():
            all_models_flat.append((s_name, m_name, m_info))

    chosen_model_idx = st.selectbox("Choose a Specific Fan Model:", range(len(all_models_flat)), format_func=lambda i: f"{all_models_flat[i][1]}  —  [{all_models_flat[i][0]}]")
    s_name, m_name, m_info = all_models_flat[chosen_model_idx]
    free_air_cfm = m_info["free_air_cmh"] * CMH_TO_CFM
    shutoff_mmwc = m_info["max_pa"] * PA_TO_MMWC

    static_at_min_cfm = round(shutoff_mmwc * (1 - (m_info["min_cfm"] / free_air_cfm) ** 2), 2)
    static_at_max_cfm = round(shutoff_mmwc * (1 - (m_info["max_cfm"] / free_air_cfm) ** 2), 2)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Minimum Working CFM", f"{m_info['min_cfm']} CFM")
    m2.metric("Max Static @ Min CFM", f"{static_at_min_cfm} mm WC")
    m3.metric("Maximum Working CFM", f"{m_info['max_cfm']} CFM")
    m4.metric("Static @ Max Working CFM", f"{static_at_max_cfm} mm WC")

    c_info, c_chart = st.columns([1.1, 1.4])
    with c_info:
        st.markdown(f"""
        <div class="result-box">
            <h4>{m_name}</h4>
            <p><b>Series:</b> {s_name}</p>
            <p><b>Catalog SP Range:</b> {m_info['sp_range_mmwc']} mm WC</p>
            <p><b>Shutoff Max Static (0 CFM):</b> {round(shutoff_mmwc, 2)} mm WC ({m_info['max_pa']} Pa)</p>
            <p><b>Free Air Max Flow (0 Static):</b> {round(free_air_cfm, 0):.0f} CFM ({m_info['free_air_cmh']} m³/h)</p>
            <p><b>Noise Level:</b> {m_info['db']} dB(A)</p>
            <p><b>Speed / Power:</b> {m_info['rpm']} RPM | {m_info['power']}</p>
            <p><b>Duct Connection:</b> {m_info['duct']}</p>
        </div>
        """, unsafe_allow_html=True)

        cfm_steps = np.linspace(m_info["min_cfm"], m_info["max_cfm"], 6)
        step_rows = list()
        for q in cfm_steps:
            sp_val = round(shutoff_mmwc * (1 - (q / free_air_cfm) ** 2), 2)
            step_rows.append({"Airflow (CFM)": int(round(q)), "Available Static (mm WC)": sp_val})
        st.dataframe(pd.DataFrame(step_rows), use_container_width=True, hide_index=True)

    with c_chart:
        q_curve = np.linspace(0, free_air_cfm, 60)
        p_curve = shutoff_mmwc * (1 - (q_curve / free_air_cfm) ** 2)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=q_curve, y=p_curve, mode="lines", name=f"{m_name} Curve", line=dict(color="#0d6efd", width=3)))
        fig.add_trace(go.Scatter(
            x=[m_info["min_cfm"], m_info["max_cfm"]], y=[static_at_min_cfm, static_at_max_cfm],
            mode="markers+text", name="Working Range",
            text=[f"Min: {m_info['min_cfm']} CFM ({static_at_min_cfm} mm)", f"Max: {m_info['max_cfm']} CFM ({static_at_max_cfm} mm)"],
            textposition=["top right", "top right"], marker=dict(color="red", size=11)
        ))
        fig.update_layout(title=f"{m_name} — Airflow (CFM) vs. Static Pressure (mm WC)", xaxis_title="Airflow (CFM)", yaxis_title="Static Pressure (mm of WC)", height=430)
        st.plotly_chart(fig, use_container_width=True)
