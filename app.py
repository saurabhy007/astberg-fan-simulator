import io
import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from catalog_data import CATALOG, CMH_TO_CFM, PA_TO_MMWC, db_to_nc
from calculator import get_models_for_cfm
from visuals import get_fan_photo_cutout_svg, get_ga_drawing_cutout_svg, render_svg

st.set_page_config(page_title="Ventilation Fans - Astberg & Kruger", page_icon="🌀", layout="wide")

st.markdown("""
<style>
    @keyframes fadeSlideUp {
        from { opacity: 0; transform: translateY(16px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes shimmerBorder {
        0% { border-color: #0d6efd; }
        50% { border-color: #38bdf8; }
        100% { border-color: #0d6efd; }
    }
    .hero-banner {
        background: linear-gradient(120deg, #0f172a 0%, #1e293b 60%, #0c4a6e 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 18px 24px;
        margin-bottom: 18px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
        animation: fadeSlideUp 0.5s ease-out both;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
    }
    .hero-title {
        font-size: 26px;
        font-weight: 800;
        color: #ffffff;
        margin: 0;
        letter-spacing: 0.3px;
    }
    .hero-sub {
        font-size: 13.5px;
        color: #94a3b8;
        margin: 4px 0 0 0;
    }
    .patent-badge {
        background: rgba(56, 189, 248, 0.14);
        border: 1.5px solid #38bdf8;
        color: #e0f2fe;
        padding: 8px 16px;
        border-radius: 8px;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 0.4px;
        animation: shimmerBorder 3s infinite ease-in-out;
        transition: transform 0.25s ease, background 0.25s ease;
    }
    .patent-badge:hover {
        transform: scale(1.04);
        background: rgba(56, 189, 248, 0.25);
    }
    .result-box, .upgrade-box {
        padding: 18px;
        border-radius: 10px;
        margin-bottom: 12px;
        color: #0f172a;
        animation: fadeSlideUp 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
        transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.28s ease;
    }
    .result-box {
        background: linear-gradient(135deg, #f8fafc 0%, #e0f2fe 100%);
        border-left: 5px solid #0284c7;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.15);
    }
    .upgrade-box {
        background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
        border-left: 5px solid #16a34a;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.15);
    }
    .result-box:hover, .upgrade-box:hover {
        transform: translateY(-4px);
        box-shadow: 0 14px 28px rgba(0, 0, 0, 0.28);
    }
    .result-box h4, .upgrade-box h4 { margin: 0 0 8px 0; font-weight: 800; color: #0f172a; }
    .big-val { font-size: 16.5px; font-weight: 700; color: #0369a1; margin: 4px 0; }
    .green-val { font-size: 16.5px; font-weight: 700; color: #15803d; margin: 4px 0; }
    .cutout-card {
        background: #ffffff;
        border: 1.5px solid #cbd5e1;
        border-radius: 10px;
        padding: 8px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.12);
        transition: transform 0.3s ease, border-color 0.25s ease;
    }
    .cutout-card:hover {
        transform: translateY(-3px);
        border-color: #38bdf8;
    }
    .ga-chip {
        display: inline-block;
        background: #ffffff;
        border: 1px solid #94a3b8;
        color: #0f172a;
        padding: 3px 9px;
        border-radius: 5px;
        font-family: monospace;
        font-size: 12px;
        font-weight: 700;
        margin-right: 6px;
        margin-top: 6px;
        transition: all 0.2s ease;
    }
    .ga-chip:hover { background: #0284c7; color: #ffffff; border-color: #0284c7; }
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%) !important;
        border: 1px solid #334155 !important;
        padding: 12px 14px !important;
        border-radius: 10px !important;
        transition: transform 0.25s ease, border-color 0.25s ease !important;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        border-color: #38bdf8 !important;
    }
    div[data-testid="stMetricLabel"] p { color: #94a3b8 !important; font-weight: 600 !important; }
    div[data-testid="stMetricValue"] div { color: #f8fafc !important; font-weight: 800 !important; }
    button[data-baseweb="tab"] { transition: all 0.25s ease !important; font-weight: 600 !important; }
    .footer-sign {
        margin-top: 32px;
        padding: 14px;
        text-align: center;
        border-top: 1px solid #334155;
        color: #94a3b8;
        font-size: 13px;
    }
</style>

<div class="hero-banner">
    <div>
        <h1 class="hero-title">🌀 Ventilation Fans — Astberg & Kruger</h1>
        <p class="hero-sub">Static Pressure, Acoustic NC Rating, GA Drawing Cutout & Airflow Selection Simulator</p>
    </div>
    <div class="patent-badge">🛡️ Patent & Engineered by Saurabh Yadav</div>
</div>
""", unsafe_allow_html=True)

c1, c2 = st.columns(2)
with c1:
    target_cfm = st.number_input("Enter Required Airflow (CFM)", min_value=15.0, max_value=10500.0, value=1000.0, step=25.0)
with c2:
    series_list = ["All Series"] + list(CATALOG.keys())
    selected_series = st.selectbox("Filter by Brand / Fan Series", series_list)

eligible_models, all_table_rows = get_models_for_cfm(target_cfm, selected_series)
static_col = f"Static @ {int(target_cfm)} CFM (mm WC)"
noise_col = f"Noise @ {int(target_cfm)} CFM dB(A)"

tab1, tab2, tab3, tab4 = st.tabs([
    "1️⃣ Minimum Model & Higher Model Switch",
    "2️⃣ Excel Master Sheet (All Models)",
    "3️⃣ Specific Model (Min CFM & Max Static)",
    "4️⃣ Fan Gallery, GA Drawings & NC Quick Check"
])
with tab1:
    if not eligible_models:
        st.error(f"No fan model in **{selected_series}** reaches **{int(target_cfm)} CFM** within its working range. Try selecting **All Series**.")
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
                    <p><b>Power / RPM:</b> {min_fan['Power']} | {min_fan['RPM']} RPM | Duct: {min_fan['Duct Size']}</p>
                    <div>
                        <span class="ga-chip">W: {min_info['dim_w']} mm</span>
                        <span class="ga-chip">D: {min_info['dim_d']} mm</span>
                        <span class="ga-chip">H: {min_info['dim_h']} mm</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with c_pic1:
                st.markdown('<div class="cutout-card"><small style="color:#334155;font-weight:700;">Photo Cutout</small></div>', unsafe_allow_html=True)
                render_svg(get_fan_photo_cutout_svg(min_info["photo_type"], min_fan["Series"]), height_px=185)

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
                    <p><b>Power / RPM:</b> {alt_fan['Power']} | {alt_fan['RPM']} RPM | Duct: {alt_fan['Duct Size']}</p>
                    <div>
                        <span class="ga-chip">W: {alt_info['dim_w']} mm</span>
                        <span class="ga-chip">D: {alt_info['dim_d']} mm</span>
                        <span class="ga-chip">H: {alt_info['dim_h']} mm</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with c_pic2:
                st.markdown('<div class="cutout-card"><small style="color:#334155;font-weight:700;">Photo Cutout</small></div>', unsafe_allow_html=True)
                render_svg(get_fan_photo_cutout_svg(alt_info["photo_type"], alt_fan["Series"]), height_px=185)

        st.divider()
        st.subheader(f"📋 Quick Comparison: All Models Delivering {int(target_cfm)} CFM")
        df_eligible = pd.DataFrame(eligible_models)[["Model", "Series", "Working CFM Range", static_col, noise_col, "NC Rating", "W x D x H (mm)", "RPM", "Power", "Duct Size"]]
        st.dataframe(df_eligible, use_container_width=True, hide_index=True)

with tab2:
    st.subheader(f"📊 Excel Reference Sheet — Performance @ {int(target_cfm)} CFM")
    df_excel = pd.DataFrame(all_table_rows)[["Series", "Model", "Working CFM Range", "Max Static Range (mm WC)", static_col, noise_col, "NC Rating", "W x D x H (mm)", "Cutout / Collar", "RPM", "Power", "Duct Size", "Status"]]
    st.dataframe(df_excel, use_container_width=True, hide_index=True, height=520)

    b1, b2 = st.columns(2)
    with b1:
        st.download_button("📥 Download CSV Sheet", data=df_excel.to_csv(index=False).encode("utf-8"), file_name=f"Astberg_Kruger_Fans_{int(target_cfm)}CFM.csv", mime="text/csv", use_container_width=True)
    with b2:
        excel_buf = io.BytesIO()
        with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
            df_excel.to_excel(writer, index=False, sheet_name="Fan Selection")
        st.download_button("📊 Download Excel (.xlsx)", data=excel_buf.getvalue(), file_name=f"Astberg_Kruger_Fans_{int(target_cfm)}CFM.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)

with tab3:
    st.subheader("🔎 Specific Fan Model: Min CFM & Max Static Pressure Lookup")
    all_models_flat = []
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
                <p><b>Duct:</b> {m_info['duct']}</p>
            </div>
            """, unsafe_allow_html=True)
        with ci_pic:
            st.markdown('<div class="cutout-card"><small style="color:#334155;font-weight:700;">Photo Cutout</small></div>', unsafe_allow_html=True)
            render_svg(get_fan_photo_cutout_svg(m_info["photo_type"], s_name), height_px=185)

        cfm_steps = np.linspace(m_info["min_cfm"], m_info["max_cfm"], 6)
        step_rows = [{"Airflow (CFM)": int(round(q)), "Available Static (mm WC)": round(shutoff_mmwc * (1 - (q / free_air_cfm) ** 2), 2)} for q in cfm_steps]
        st.dataframe(pd.DataFrame(step_rows), use_container_width=True, hide_index=True)

    with c_chart:
        q_curve = np.linspace(0, free_air_cfm, 60)
        p_curve = shutoff_mmwc * (1 - (q_curve / free_air_cfm) ** 2)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=q_curve, y=p_curve, mode="lines", name=f"{m_name} Curve", line=dict(color="#38bdf8", width=3)))
        fig.add_trace(go.Scatter(
            x=[m_info["min_cfm"], m_info["max_cfm"]], y=[static_at_min_cfm, static_at_max_cfm],
            mode="markers+text", name="Working Range",
            text=[f"Min: {m_info['min_cfm']} CFM ({static_at_min_cfm} mm)", f"Max: {m_info['max_cfm']} CFM ({static_at_max_cfm} mm)"],
            textposition=["top right", "top right"], marker=dict(color="#ef4444", size=11)
        ))
        fig.update_layout(title=f"{m_name} — Airflow (CFM) vs. Static Pressure (mm WC)", xaxis_title="Airflow (CFM)", yaxis_title="Static Pressure (mm of WC)", height=430)
        st.plotly_chart(fig, use_container_width=True)
with tab4:
    st.subheader("📐 Complete Fan Technical Sheet: Photo Cutout, GA Drawing Cutout, Graph & NC Quick Check")

    gallery_models = []
    for s_name, m_dict in CATALOG.items():
        if selected_series != "All Series" and s_name != selected_series:
            continue
        for m_name, m_info in m_dict.items():
            gallery_models.append((s_name, m_name, m_info))

    sel_g_idx = st.selectbox(
        "Select Fan Model for Full GA Drawing Cutout, Performance Curve & NC Inspection:",
        range(len(gallery_models)),
        format_func=lambda i: f"{gallery_models[i][1]}  ({gallery_models[i][0]}) — W:{gallery_models[i][2]['dim_w']} x D:{gallery_models[i][2]['dim_d']} x H:{gallery_models[i][2]['dim_h']} mm | {gallery_models[i][2]['nc']}",
        key="tab4_model_select"
    )
    g_series, g_model, g_info = gallery_models[sel_g_idx]

    q1, q2, q3, q4, q5, q6 = st.columns(6)
    q1.metric("Width (W)", f"{g_info['dim_w']} mm")
    q2.metric("Depth / Length (D)", f"{g_info['dim_d']} mm")
    q3.metric("Height (H)", f"{g_info['dim_h']} mm")
    q4.metric("Noise / NC Rating", f"{g_info['nc']} ({g_info['db']} dBA)")
    q5.metric("Fan Size / Duct", g_info["duct"])
    q6.metric("Unit Weight", f"{g_info['weight_kg']} kg")

    st.markdown("---")

    col_photo, col_ga = st.columns([0.85, 1.55])
    with col_photo:
        st.markdown("#### 🖼️ Product Photo Cutout")
        st.markdown(f'<div class="cutout-card"><h4 style="margin:4px 0;color:#0f172a;">{g_model}</h4><small style="color:#475569;">{g_series}</small></div>', unsafe_allow_html=True)
        render_svg(get_fan_photo_cutout_svg(g_info["photo_type"], g_series), height_px=220)

        st.markdown("#### 📏 GA Quick-Check Summary")
        st.markdown(f"""
        <div class="result-box">
            <p><b>Overall Width (W):</b> {g_info['dim_w']} mm</p>
            <p><b>Overall Depth (D):</b> {g_info['dim_d']} mm</p>
            <p><b>Overall Height (H):</b> {g_info['dim_h']} mm</p>
            <p><b>Cutout / Collar Size:</b> {g_info['cutout']}</p>
            <p><b>Acoustic Rating:</b> {g_info['db']} dB(A) @ 3m → <b>{g_info['nc']}</b></p>
            <p><b>Electrical / Speed:</b> {g_info['power']} | {g_info['rpm']} RPM</p>
        </div>
        """, unsafe_allow_html=True)

    with col_ga:
        st.markdown("#### 📐 GA Engineering Drawing Cutout")
        ga_svg = get_ga_drawing_cutout_svg(g_model, g_info)
        render_svg(ga_svg, height_px=275)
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

        q_vals = np.linspace(0, g_free_cfm, 60)
        p_vals = g_shutoff_mmwc * (1 - (q_vals / g_free_cfm) ** 2)

        fig_g = go.Figure()
        fig_g.add_trace(go.Scatter(x=q_vals, y=p_vals, mode="lines", name="Performance Curve", line=dict(color="#38bdf8", width=3)))
        fig_g.add_trace(go.Scatter(
            x=[g_info["min_cfm"], g_info["max_cfm"]],
            y=[g_sp_min, g_sp_max],
            mode="markers+text",
            name="Working Envelope",
            text=[f"Min: {g_info['min_cfm']} CFM", f"Max: {g_info['max_cfm']} CFM"],
            textposition=["top right", "top right"],
            marker=dict(color="#ef4444", size=10)
        ))
        fig_g.update_layout(
            xaxis_title="Airflow (CFM)",
            yaxis_title="Static Pressure (mm WC)",
            height=300,
            margin=dict(l=20, r=20, t=20, b=20)
        )
        st.plotly_chart(fig_g, use_container_width=True)

    st.divider()
    st.subheader("🗂️ Master GA Dimensions & NC Quick-Check Directory (All Models)")
    quick_rows = []
    for s_name, m_name, m_info in gallery_models:
        quick_rows.append({
            "Series": s_name,
            "Model": m_name,
            "Width W (mm)": m_info["dim_w"],
            "Depth D (mm)": m_info["dim_d"],
            "Height H (mm)": m_info["dim_h"],
            "Cutout / Collar": m_info["cutout"],
            "Fan / Duct Size": m_info["duct"],
            "Weight (kg)": m_info["weight_kg"],
            "Noise dB(A)": m_info["db"],
            "NC Rating": m_info["nc"],
            "Working CFM": f"{m_info['min_cfm']} - {m_info['max_cfm']}",
            "Max Static (Pa)": m_info["max_pa"],
        })
    st.dataframe(pd.DataFrame(quick_rows), use_container_width=True, hide_index=True, height=450)

st.markdown("""
<div class="footer-sign">
    <b>Ventilation Fans — Astberg & Kruger</b> | © Patent & Engineered by <b>Saurabh Yadav</b>. All Rights Reserved.
</div>
""", unsafe_allow_html=True)
