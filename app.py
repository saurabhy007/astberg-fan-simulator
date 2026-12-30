import io
import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from catalog_data import CATALOG, CMH_TO_CFM, PA_TO_MMWC, db_to_nc
from calculator import get_models_for_cfm
from visuals import render_fan_photo, get_ga_drawing_cutout_svg, render_svg

st.set_page_config(
    page_title="AeroSelect Pro — Saurabh Yadav",
    page_icon="🌀",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

    /* Global Smooth Typography & Scroll */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        scroll-behavior: smooth;
    }

    @keyframes fadeSlideUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes slideInLeft {
        from { opacity: 0; transform: translateX(-22px); }
        to { opacity: 1; transform: translateX(0); }
    }
    @keyframes slideInRight {
        from { opacity: 0; transform: translateX(22px); }
        to { opacity: 1; transform: translateX(0); }
    }
    @keyframes shimmerSweep {
        0% { background-position: -200% 0; }
        100% { background-position: 200% 0; }
    }
    @keyframes ambientGlow {
        0%, 100% { box-shadow: 0 0 15px rgba(56, 189, 248, 0.25), inset 0 0 8px rgba(56, 189, 248, 0.1); }
        50% { box-shadow: 0 0 28px rgba(56, 189, 248, 0.5), inset 0 0 14px rgba(56, 189, 248, 0.2); }
    }
    @keyframes tabEntrance {
        from { opacity: 0; transform: translateY(12px) scale(0.995); }
        to { opacity: 1; transform: translateY(0) scale(1); }
    }
    @keyframes spinSlow {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }

    /* Smooth Tab Content Transitions */
    div[data-testid="stTabs"] div[role="tabpanel"] {
        animation: tabEntrance 0.48s cubic-bezier(0.16, 1, 0.3, 1) both;
    }

    /* Glassmorphism Hero Banner */
    .hero-banner {
        position: relative;
        overflow: hidden;
        background: radial-gradient(circle at 12% 20%, rgba(14, 165, 233, 0.22) 0%, transparent 45%),
                    linear-gradient(130deg, #070b14 0%, #0f172a 52%, #0c4a6e 100%);
        border: 1px solid rgba(56, 189, 248, 0.32);
        border-radius: 18px;
        padding: 22px 28px;
        margin-bottom: 22px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 16px;
        animation: fadeSlideUp 0.65s cubic-bezier(0.16, 1, 0.3, 1) both;
        box-shadow: 0 16px 38px rgba(0, 0, 0, 0.42);
    }
    .hero-banner::after {
        content: "";
        position: absolute;
        inset: 0;
        background: linear-gradient(
            115deg,
            transparent 20%,
            rgba(56, 189, 248, 0.09) 50%,
            transparent 80%
        );
        background-size: 200% 100%;
        animation: shimmerSweep 6.5s infinite linear;
        pointer-events: none;
    }
    .hero-left {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .hero-icon {
        font-size: 34px;
        display: inline-block;
        animation: spinSlow 16s linear infinite;
        filter: drop-shadow(0 0 10px rgba(56, 189, 248, 0.6));
    }
    .hero-title {
        font-size: 30px;
        font-weight: 800;
        color: #ffffff;
        margin: 0;
        letter-spacing: -0.3px;
        line-height: 1.15;
    }
    .hero-title span {
        background: linear-gradient(90deg, #38bdf8, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero-sub {
        font-size: 13.5px;
        color: #cbd5e1;
        margin: 5px 0 0 0;
        font-weight: 500;
    }
    .owner-pill {
        background: rgba(15, 23, 42, 0.78);
        backdrop-filter: blur(10px);
        border: 1.5px solid #38bdf8;
        color: #f0f9ff;
        padding: 10px 18px;
        border-radius: 12px;
        font-size: 13.5px;
        font-weight: 700;
        animation: ambientGlow 3.8s infinite ease-in-out;
        transition: transform 0.28s cubic-bezier(0.34, 1.56, 0.64, 1), background 0.28s ease;
    }
    .owner-pill:hover {
        transform: translateY(-2px) scale(1.04);
        background: rgba(56, 189, 248, 0.24);
    }

    /* Quick Engineering KPI Strip */
    .kpi-strip {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
        gap: 12px;
        margin-bottom: 18px;
        animation: fadeSlideUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) both;
    }
    .kpi-pill {
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.75), rgba(15, 23, 42, 0.9));
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 12px;
        padding: 10px 14px;
        transition: transform 0.25s ease, border-color 0.25s ease;
    }
    .kpi-pill:hover {
        transform: translateY(-3px);
        border-color: #38bdf8;
    }
    .kpi-pill .k-lbl {
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        color: #94a3b8;
        font-weight: 700;
    }
    .kpi-pill .k-val {
        font-size: 15px;
        font-weight: 800;
        color: #f8fafc;
        margin-top: 2px;
    }

    /* Elevated Result & Upgrade Cards */
    .result-box, .upgrade-box {
        padding: 18px 20px;
        border-radius: 14px;
        margin-bottom: 12px;
        color: #0f172a;
        transition: transform 0.35s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.35s ease;
    }
    .result-box {
        background: linear-gradient(135deg, #ffffff 0%, #e0f2fe 100%);
        border-left: 5px solid #0284c7;
        animation: slideInLeft 0.55s cubic-bezier(0.16, 1, 0.3, 1) both;
        box-shadow: 0 8px 22px rgba(0, 0, 0, 0.18);
    }
    .upgrade-box {
        background: linear-gradient(135deg, #ffffff 0%, #dcfce7 100%);
        border-left: 5px solid #16a34a;
        animation: slideInRight 0.55s cubic-bezier(0.16, 1, 0.3, 1) both;
        box-shadow: 0 8px 22px rgba(0, 0, 0, 0.18);
    }
    .result-box:hover, .upgrade-box:hover {
        transform: translateY(-5px) scale(1.01);
        box-shadow: 0 18px 34px rgba(2, 132, 199, 0.25);
    }
    .result-box h4, .upgrade-box h4 {
        margin: 0 0 8px 0;
        font-weight: 800;
        color: #0f172a;
    }
    .big-val { font-size: 15.5px; font-weight: 700; color: #0369a1; margin: 4px 0; }
    .green-val { font-size: 15.5px; font-weight: 700; color: #15803d; margin: 4px 0; }

    .cutout-label {
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 8px;
        padding: 5px 8px;
        text-align: center;
        color: #0f172a;
        font-weight: 700;
        font-size: 12px;
        margin-bottom: 4px;
    }
    .ga-chip {
        display: inline-block;
        background: #ffffff;
        border: 1px solid #94a3b8;
        color: #0f172a;
        padding: 3px 9px;
        border-radius: 6px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 11.5px;
        font-weight: 700;
        margin-right: 5px;
        margin-top: 6px;
        transition: all 0.24s cubic-bezier(0.34, 1.56, 0.64, 1);
    }
    .ga-chip:hover {
        background: #0284c7;
        color: #ffffff;
        border-color: #0284c7;
        transform: translateY(-2px) scale(1.05);
    }

    /* Metric Cards: Responsive, Non-Truncating & Smooth */
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #1e293b 0%, #0f172a 100%) !important;
        border: 1px solid #334155 !important;
        padding: 14px 16px !important;
        border-radius: 12px !important;
        height: 100% !important;
        animation: fadeSlideUp 0.5s ease both;
        transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.3s ease, box-shadow 0.3s ease !important;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-4px);
        border-color: #38bdf8 !important;
        box-shadow: 0 10px 24px rgba(56, 189, 248, 0.22) !important;
    }
    div[data-testid="stMetricLabel"] p {
        color: #94a3b8 !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        white-space: normal !important;
    }
    div[data-testid="stMetricValue"] {
        overflow: visible !important;
    }
    div[data-testid="stMetricValue"] div {
        color: #f8fafc !important;
        font-weight: 800 !important;
        font-size: clamp(1.05rem, 1.45vw, 1.45rem) !important;
        white-space: normal !important;
        word-break: break-word !important;
        line-height: 1.25 !important;
        overflow: visible !important;
        text-overflow: unset !important;
    }

    /* Smooth Tabs, Inputs & Download Buttons */
    button[data-baseweb="tab"] {
        transition: color 0.25s ease, transform 0.22s ease !important;
        font-weight: 700 !important;
    }
    button[data-baseweb="tab"]:hover {
        color: #38bdf8 !important;
        transform: translateY(-1px);
    }
    div[data-testid="stDownloadButton"] button {
        border-radius: 10px !important;
        font-weight: 700 !important;
        transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.25s ease !important;
    }
    div[data-testid="stDownloadButton"] button:hover {
        transform: translateY(-2px) scale(1.01);
        box-shadow: 0 8px 20px rgba(56, 189, 248, 0.28) !important;
    }

    /* Elegant Owner Signature Footer */
    .owner-footer {
        margin-top: 42px;
        padding: 22px 24px;
        text-align: center;
        background: radial-gradient(circle at 50% 0%, rgba(56, 189, 248, 0.14) 0%, transparent 70%),
                    linear-gradient(90deg, rgba(15, 23, 42, 0.75) 0%, rgba(30, 41, 59, 0.95) 50%, rgba(15, 23, 42, 0.75) 100%);
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 16px;
        color: #cbd5e1;
        font-size: 13.5px;
        animation: fadeSlideUp 0.75s ease both;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.28);
    }
    .owner-footer .brand-mark {
        font-weight: 800;
        color: #ffffff;
        font-size: 16px;
        letter-spacing: 0.2px;
    }
    .owner-footer .owner-credit {
        margin-top: 6px;
        font-size: 14px;
    }
    .owner-footer .owner-name {
        background: linear-gradient(90deg, #38bdf8, #a5b4fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 15px;
    }
    .owner-footer .sub-note {
        margin-top: 6px;
        font-size: 12px;
        color: #94a3b8;
    }
</style>

<div class="hero-banner">
    <div class="hero-left">
        <span class="hero-icon">🌀</span>
        <div>
            <h1 class="hero-title">AeroSelect <span>Pro</span></h1>
            <p class="hero-sub">Astberg & Kruger Ventilation Selection • Static Pressure, Acoustic NC, GA Cutout & Duty Point Simulator</p>
        </div>
    </div>
    <div class="owner-pill">⚡ Owned & Engineered by Saurabh Yadav</div>
</div>
""", unsafe_allow_html=True)

c1, c2, c3 = st.columns([0.9, 0.9, 1.4])
with c1:
    target_cfm = st.number_input("1️⃣ Required Airflow (CFM)", min_value=15.0, max_value=25000.0, value=1000.0, step=25.0)
with c2:
    brand_filter = st.selectbox("2️⃣ Select Brand", ["All Brands", "ASTBERG", "KRUGER"]) or "All Brands"
with c3:
    if brand_filter == "All Brands":
        series_list = ["All Series"] + list(CATALOG.keys())
    else:
        series_list = ["All Series"] + [s for s in CATALOG.keys() if s.upper().startswith(brand_filter)]
    selected_series = st.selectbox("3️⃣ Filter by Fan Series", series_list) or "All Series"

eligible_models, all_table_rows = get_models_for_cfm(
    target_cfm=target_cfm,
    selected_series=selected_series,
    brand_filter=brand_filter,
)
static_col = f"Static @ {int(target_cfm)} CFM (mm WC)"
noise_col = f"Noise @ {int(target_cfm)} CFM dB(A)"

# Elegant Live Summary Strip
target_cmh = int(round(target_cfm * 1.69901))
target_lps = int(round(target_cfm * 0.471947))
st.markdown(f"""
<div class="kpi-strip">
    <div class="kpi-pill">
        <div class="k-lbl">Design Airflow</div>
        <div class="k-val">{int(target_cfm):,} CFM • {target_cmh:,} m³/h • {target_lps:,} L/s</div>
    </div>
    <div class="kpi-pill">
        <div class="k-lbl">Matching Models</div>
        <div class="k-val">{len(eligible_models)} Eligible / {len(all_table_rows)} Scanned</div>
    </div>
    <div class="kpi-pill">
        <div class="k-lbl">Active Filter</div>
        <div class="k-val">{brand_filter} • {selected_series if len(selected_series) < 28 else selected_series[:25] + "..."}</div>
    </div>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs([
    "1️⃣ Minimum Model & Higher Model Switch",
    "2️⃣ Excel Master Sheet (All Models)",
    "3️⃣ Duty Point & System Curve Simulator",
    "4️⃣ Fan Directory, GA Cutouts & Curves"
])

with tab1:
    if not eligible_models:
        st.error(f"No fan model in **{brand_filter} / {selected_series}** reaches **{int(target_cfm)} CFM** within its working range.")
    else:
        min_fan = eligible_models[0]
        min_info = CATALOG[min_fan["Series"]][min_fan["Model"]]

        col_min, col_alt = st.columns(2)

        with col_min:
            st.subheader("📌 Minimum Required Fan Model")
            c_txt1, c_pic1 = st.columns([1.45, 0.85])
            with c_txt1:
                st.markdown(f"""
                <div class="result-box">
                    <h4>Minimum Model: {min_fan['Model']}</h4>
                    <p><b>Series:</b> {min_fan['Series']}</p>
                    <p><b>Working CFM Range:</b> {min_fan['Working CFM Range']} CFM</p>
                    <p class="big-val">Static @ {int(target_cfm)} CFM: {min_fan[static_col]} mm WC</p>
                    <p class="big-val">Noise @ {int(target_cfm)} CFM: {min_fan[noise_col]} dB(A) ({db_to_nc(min_fan[noise_col])})</p>
                    <p><b>Power / RPM:</b> {min_fan['Power']} | {min_fan['RPM']} RPM</p>
                    <div>
                        <span class="ga-chip">W: {min_info['dim_w']} mm</span>
                        <span class="ga-chip">D: {min_info['dim_d']} mm</span>
                        <span class="ga-chip">H: {min_info['dim_h']} mm</span>
                        <span class="ga-chip">In: {min_fan['Intake Mouth']}</span>
                        <span class="ga-chip">Out: {min_fan['Outlet Mouth']}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with c_pic1:
                st.markdown('<div class="cutout-label">Product Photo Cutout</div>', unsafe_allow_html=True)
                render_fan_photo(min_fan["Model"], min_info["photo_type"], min_fan["Series"], height_px=195)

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
            alt_info = CATALOG[alt_fan["Series"]][alt_fan["Model"]]

            sp_diff = round(alt_fan[static_col] - min_fan[static_col], 2)
            db_diff = round(alt_fan[noise_col] - min_fan[noise_col], 1)
            sp_sign = "+" if sp_diff >= 0 else ""
            db_sign = "+" if db_diff >= 0 else ""

            c_txt2, c_pic2 = st.columns([1.45, 0.85])
            with c_txt2:
                st.markdown(f"""
                <div class="upgrade-box">
                    <h4>Selected Model: {alt_fan['Model']}</h4>
                    <p><b>Series:</b> {alt_fan['Series']}</p>
                    <p><b>Working CFM Range:</b> {alt_fan['Working CFM Range']} CFM</p>
                    <p class="green-val">Static @ {int(target_cfm)} CFM: {alt_fan[static_col]} mm WC ({sp_sign}{sp_diff} mm WC)</p>
                    <p class="green-val">Noise @ {int(target_cfm)} CFM: {alt_fan[noise_col]} dB(A) ({db_sign}{db_diff} dB | {db_to_nc(alt_fan[noise_col])})</p>
                    <p><b>Power / RPM:</b> {alt_fan['Power']} | {alt_fan['RPM']} RPM</p>
                    <div>
                        <span class="ga-chip">W: {alt_info['dim_w']} mm</span>
                        <span class="ga-chip">D: {alt_info['dim_d']} mm</span>
                        <span class="ga-chip">H: {alt_info['dim_h']} mm</span>
                        <span class="ga-chip">In: {alt_fan['Intake Mouth']}</span>
                        <span class="ga-chip">Out: {alt_fan['Outlet Mouth']}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with c_pic2:
                st.markdown('<div class="cutout-label">Product Photo Cutout</div>', unsafe_allow_html=True)
                render_fan_photo(alt_fan["Model"], alt_info["photo_type"], alt_fan["Series"], height_px=195)

        st.divider()
        st.subheader(f"📋 Quick Comparison: All Models Delivering {int(target_cfm)} CFM")
        df_eligible = pd.DataFrame(eligible_models)[["Model", "Series", "Working CFM Range", static_col, noise_col, "NC Rating", "W x D x H (mm)", "Intake Mouth", "Outlet Mouth", "RPM", "Power"]]
        st.dataframe(df_eligible, use_container_width=True, hide_index=True)

with tab2:
    st.subheader(f"📊 Excel Reference Sheet — Performance @ {int(target_cfm)} CFM")
    df_excel = pd.DataFrame(all_table_rows)[["Series", "Model", "Working CFM Range", "Max Static Range (mm WC)", static_col, noise_col, "NC Rating", "W x D x H (mm)", "Intake Mouth", "Outlet Mouth", "Cutout / Collar", "RPM", "Power", "Status"]]
    st.dataframe(df_excel, use_container_width=True, hide_index=True, height=520)

    b1, b2 = st.columns(2)
    with b1:
        st.download_button("📥 Download CSV Sheet", data=df_excel.to_csv(index=False).encode("utf-8"), file_name=f"AeroSelect_Pro_{int(target_cfm)}CFM.csv", mime="text/csv", use_container_width=True)
    with b2:
        excel_buf = io.BytesIO()
        with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
            df_excel.to_excel(writer, index=False, sheet_name="Fan Selection")
        st.download_button("📊 Download Excel (.xlsx)", data=excel_buf.getvalue(), file_name=f"AeroSelect_Pro_{int(target_cfm)}CFM.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)

with tab3:
    st.subheader("🔎 Duty Point & System Resistance Curve Simulator")
    all_models_flat = []
    for s_name, m_dict in CATALOG.items():
        if brand_filter != "All Brands" and not s_name.upper().startswith(brand_filter.upper()):
            continue
        if selected_series != "All Series" and s_name != selected_series:
            continue
        for m_name, m_info in m_dict.items():
            all_models_flat.append((s_name, m_name, m_info))

    sel_col1, sel_col2 = st.columns([1.4, 1.0])
    with sel_col1:
        chosen_model_idx = st.selectbox("Choose a Specific Fan Model:", range(len(all_models_flat)), format_func=lambda i: f"{all_models_flat[i][1]}  —  [{all_models_flat[i][0]}]")
    with sel_col2:
        design_sp_req = st.number_input("Duct Static Loss @ Required CFM (mm WC)", min_value=0.0, max_value=200.0, value=12.0, step=1.0)

    s_name, m_name, m_info = all_models_flat[chosen_model_idx]
    free_air_cfm = m_info["free_air_cmh"] * CMH_TO_CFM
    shutoff_mmwc = m_info["max_pa"] * PA_TO_MMWC

    static_at_min_cfm = round(shutoff_mmwc * (1 - (m_info["min_cfm"] / free_air_cfm) ** 2), 2)
    static_at_max_cfm = round(shutoff_mmwc * (1 - (m_info["max_cfm"] / free_air_cfm) ** 2), 2)

    # Calculate System Resistance Intersection (P_sys = k * Q^2)
    k_sys = design_sp_req / (target_cfm ** 2) if target_cfm > 0 else 0.0
    duty_cfm = float(np.sqrt(shutoff_mmwc / (k_sys + (shutoff_mmwc / (free_air_cfm ** 2)))))
    duty_sp = round(shutoff_mmwc * (1 - (duty_cfm / free_air_cfm) ** 2), 2)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Minimum Working CFM", f"{m_info['min_cfm']} CFM")
    m2.metric("Max Static @ Min CFM", f"{static_at_min_cfm} mm WC")
    m3.metric("Maximum Working CFM", f"{m_info['max_cfm']} CFM")
    m4.metric("System Duty Point", f"{int(round(duty_cfm))} CFM @ {duty_sp} mm")

    c_info, c_chart = st.columns([1.15, 1.35])
    with c_info:
        ci_txt, ci_pic = st.columns([1.45, 0.85])
        with ci_txt:
            st.markdown(f"""
            <div class="result-box">
                <h4>{m_name}</h4>
                <p><b>Series:</b> {s_name}</p>
                <p><b>Catalog SP Range:</b> {m_info['sp_range_mmwc']} mm WC</p>
                <p><b>Shutoff Max Static:</b> {round(shutoff_mmwc, 2)} mm WC ({m_info['max_pa']} Pa)</p>
                <p><b>Free Air Max Flow:</b> {round(free_air_cfm, 0):.0f} CFM ({m_info['free_air_cmh']} m³/h)</p>
                <p><b>Noise / NC:</b> {m_info['db']} dB(A) | <b>{m_info['nc']}</b></p>
                <p><b>Speed / Power:</b> {m_info['rpm']} RPM | {m_info['power']}</p>
                <div>
                    <span class="ga-chip">Intake: {m_info.get('intake_mouth', m_info['duct'])}</span>
                    <span class="ga-chip">Outlet: {m_info.get('outlet_mouth', m_info['duct'])}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        with ci_pic:
            st.markdown('<div class="cutout-label">Product Photo Cutout</div>', unsafe_allow_html=True)
            render_fan_photo(m_name, m_info["photo_type"], s_name, height_px=195)

        cfm_steps = np.linspace(m_info["min_cfm"], m_info["max_cfm"], 6)
        step_rows = [{"Airflow (CFM)": int(round(q)), "Available Static (mm WC)": round(shutoff_mmwc * (1 - (q / free_air_cfm) ** 2), 2)} for q in cfm_steps]
        st.dataframe(pd.DataFrame(step_rows), use_container_width=True, hide_index=True)

    with c_chart:
        q_curve = np.linspace(0, free_air_cfm, 70)
        p_curve = shutoff_mmwc * (1 - (q_curve / free_air_cfm) ** 2)
        p_sys_curve = np.minimum(k_sys * (q_curve ** 2), shutoff_mmwc * 1.15)

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=q_curve, y=p_curve, mode="lines", name=f"{m_name} Fan Curve", line=dict(color="#38bdf8", width=3.5), fill="tozeroy", fillcolor="rgba(56,189,248,0.10)"))
        if design_sp_req > 0:
            fig.add_trace(go.Scatter(x=q_curve, y=p_sys_curve, mode="lines", name="Duct System Curve", line=dict(color="#f59e0b", width=2.5, dash="dash")))
            fig.add_trace(go.Scatter(
                x=[duty_cfm], y=[duty_sp], mode="markers+text", name="Operating Duty Point",
                text=[f"Duty: {int(round(duty_cfm))} CFM @ {duty_sp} mm"],
                textposition="bottom left",
                marker=dict(color="#22c55e", size=13, symbol="diamond", line=dict(color="#ffffff", width=1.5))
            ))
        fig.add_trace(go.Scatter(
            x=[m_info["min_cfm"], m_info["max_cfm"]], y=[static_at_min_cfm, static_at_max_cfm],
            mode="markers+text", name="Working Envelope",
            text=[f"Min: {m_info['min_cfm']} CFM ({static_at_min_cfm} mm)", f"Max: {m_info['max_cfm']} CFM ({static_at_max_cfm} mm)"],
            textposition=["top right", "top right"], marker=dict(color="#ef4444", size=10)
        ))
        fig.update_layout(title=f"{m_name} — Fan Curve vs. Duct System Resistance", xaxis_title="Airflow (CFM)", yaxis_title="Static Pressure (mm of WC)", height=430, hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.subheader("📐 Astberg & Kruger Fan Directory — Quick Rolldown, GA Cutout, Intake/Outlet Mouth & NC Check")

    r1, r2, r3 = st.columns([0.9, 1.3, 1.3])
    with r1:
        brand_choice = st.selectbox("1️⃣ Select Brand", ["ASTBERG", "KRUGER"], key="tab4_brand") or "ASTBERG"
    with r2:
        brand_series_list = [s for s in CATALOG.keys() if s.upper().startswith(brand_choice)]
        g_series = st.selectbox("2️⃣ Select Fan Series", brand_series_list, key="tab4_series")
    with r3:
        series_models = list(CATALOG[g_series].keys())
        g_model = st.selectbox(
            "3️⃣ Select Exact Fan Model",
            series_models,
            format_func=lambda m: f"{m}  (W:{CATALOG[g_series][m]['dim_w']}×D:{CATALOG[g_series][m]['dim_d']}×H:{CATALOG[g_series][m]['dim_h']} mm | {CATALOG[g_series][m]['nc']})",
            key="tab4_model"
        )

    g_info = CATALOG[g_series][g_model]
    g_intake = g_info.get("intake_mouth", g_info["duct"])
    g_outlet = g_info.get("outlet_mouth", g_info["duct"])

    q1, q2, q3 = st.columns(3)
    q1.metric("Width (W)", f"{g_info['dim_w']} mm")
    q2.metric("Depth / Length (D)", f"{g_info['dim_d']} mm")
    q3.metric("Height (H)", f"{g_info['dim_h']} mm")

    q4, q5, q6 = st.columns(3)
    q4.metric("Noise / NC Rating", f"{g_info['nc']} ({g_info['db']} dBA)")
    q5.metric("Intake Mouth", g_intake)
    q6.metric("Outlet Mouth", g_outlet)

    st.markdown("---")

    col_photo, col_ga = st.columns([0.85, 1.55])
    with col_photo:
        st.markdown("#### 🖼️ Product Photo Cutout")
        st.markdown(f'<div class="cutout-label">{g_model} — {brand_choice}</div>', unsafe_allow_html=True)
        render_fan_photo(g_model, g_info["photo_type"], g_series, height_px=215)

        st.markdown("#### 📏 GA Quick-Check Summary")
        st.markdown(f"""
        <div class="result-box">
            <p><b>Overall Width (W):</b> {g_info['dim_w']} mm</p>
            <p><b>Overall Depth (D):</b> {g_info['dim_d']} mm</p>
            <p><b>Overall Height (H):</b> {g_info['dim_h']} mm</p>
            <p><b>Intake Mouth Size:</b> {g_intake}</p>
            <p><b>Outlet Mouth Size:</b> {g_outlet}</p>
            <p><b>Cutout / Collar:</b> {g_info['cutout']}</p>
            <p><b>Acoustic Rating:</b> {g_info['db']} dB(A) @ 3m → <b>{g_info['nc']}</b></p>
            <p><b>Weight / Electrical:</b> {g_info['weight_kg']} kg | {g_info['power']} | {g_info['rpm']} RPM</p>
        </div>
        """, unsafe_allow_html=True)

    with col_ga:
        st.markdown("#### 📐 GA Engineering Drawing Cutout")
        ga_svg = get_ga_drawing_cutout_svg(g_model, g_info)
        render_svg(ga_svg, height_px=285)
        st.download_button(
            label=f"⬇️ Download GA Drawing Cutout ({g_model}.svg)",
            data=ga_svg.encode("utf-8"),
            file_name=f"GA_Cutout_{g_model.replace(' ', '_').replace('/', '-')}.svg",
            mime="image/svg+xml",
            use_container_width=True
        )

        st.markdown("#### 📈 Performance Curve (Airflow vs. Static Pressure)")
        g_free_cfm = g_info["free_air_cmh"] * CMH_TO_CFM
        g_shutoff_mmwc = g_info["max_pa"] * PA_TO_MMWC
        g_sp_min = round(g_shutoff_mmwc * (1 - (g_info["min_cfm"] / g_free_cfm) ** 2), 2)
        g_sp_max = round(g_shutoff_mmwc * (1 - (g_info["max_cfm"] / g_free_cfm) ** 2), 2)

        q_vals = np.linspace(0, g_free_cfm, 80)
        p_vals = g_shutoff_mmwc * (1 - (q_vals / g_free_cfm) ** 2)

        fig_g = go.Figure()
        fig_g.add_trace(go.Scatter(
            x=q_vals, y=p_vals, mode="lines", name="Fan Curve",
            line=dict(color="#38bdf8", width=3.5), fill="tozeroy", fillcolor="rgba(56,189,248,0.12)"
        ))
        fig_g.add_trace(go.Scatter(
            x=[g_info["min_cfm"], g_info["max_cfm"]],
            y=[g_sp_min, g_sp_max],
            mode="markers+text",
            name="Working Envelope",
            text=[f"Min: {g_info['min_cfm']} CFM ({g_sp_min} mm)", f"Max: {g_info['max_cfm']} CFM ({g_sp_max} mm)"],
            textposition=["top right", "top right"],
            marker=dict(color="#ef4444", size=11, line=dict(color="#ffffff", width=1.5))
        ))
        fig_g.update_layout(
            xaxis_title="Airflow (CFM)",
            yaxis_title="Static Pressure (mm WC)",
            height=310,
            margin=dict(l=20, r=20, t=25, b=20),
            hovermode="x unified"
        )
        st.plotly_chart(fig_g, use_container_width=True)

    st.divider()
    st.subheader(f"🗂️ {brand_choice} Master GA Dimensions, Intake/Outlet Mouth & NC Table")
    quick_rows = []
    for s_name in brand_series_list:
        for m_name, m_info in CATALOG[s_name].items():
            quick_rows.append({
                "Series": s_name,
                "Model": m_name,
                "Width W (mm)": m_info["dim_w"],
                "Depth D (mm)": m_info["dim_d"],
                "Height H (mm)": m_info["dim_h"],
                "Intake Mouth": m_info.get("intake_mouth", m_info["duct"]),
                "Outlet Mouth": m_info.get("outlet_mouth", m_info["duct"]),
                "Cutout / Collar": m_info["cutout"],
                "Weight (kg)": m_info["weight_kg"],
                "Noise dB(A)": m_info["db"],
                "NC Rating": m_info["nc"],
                "Working CFM": f"{m_info['min_cfm']} - {m_info['max_cfm']}",
                "Max Static (Pa)": m_info["max_pa"],
            })
    st.dataframe(pd.DataFrame(quick_rows), use_container_width=True, hide_index=True, height=420)

st.markdown("""
<div class="owner-footer">
    <div class="brand-mark">🌀 AeroSelect Pro — HVAC Ventilation Fan Selection & Acoustic Simulator</div>
    <div class="owner-credit">Designed, Engineered & Owned by <span class="owner-name">Saurabh Yadav</span></div>
    <div class="sub-note">All Rights Reserved © 2026 • Astberg & Kruger Fan Engineering Suite</div>
</div>
""", unsafe_allow_html=True)
