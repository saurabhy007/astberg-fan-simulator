import io
import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from catalog_data import CATALOG, CMH_TO_CFM, PA_TO_MMWC, db_to_nc
from calculator import get_models_for_cfm
from visuals import get_fan_photo_cutout_svg, get_ga_drawing_cutout_svg, svg_to_img_tag

st.set_page_config(page_title="HVAC Fan Selection Manual", page_icon="🌀", layout="wide")

st.markdown("""
<style>
    @keyframes fadeSlideUp {
        from { opacity: 0; transform: translateY(14px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .stApp { transition: background-color 0.3s ease; }
    .result-box, .upgrade-box {
        padding: 18px;
        border-radius: 10px;
        margin-bottom: 14px;
        color: #111;
        animation: fadeSlideUp 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
        transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.25s ease;
    }
    .result-box {
        background: linear-gradient(135deg, #f8f9fa 0%, #eef4ff 100%);
        border-left: 5px solid #0d6efd;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
    }
    .upgrade-box {
        background: linear-gradient(135deg, #f1f8f5 0%, #e6f5ee 100%);
        border-left: 5px solid #198754;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
    }
    .result-box:hover, .upgrade-box:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 24px rgba(15, 23, 42, 0.12);
    }
    .result-box h4, .upgrade-box h4 { margin: 0 0 8px 0; font-weight: 700; }
    .big-val { font-size: 17px; font-weight: 700; color: #0d6efd; margin: 4px 0; }
    .green-val { font-size: 17px; font-weight: 700; color: #198754; margin: 4px 0; }
    .card-flex { display: flex; align-items: center; justify-content: space-between; gap: 16px; }
    .cutout-frame {
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 10px;
        padding: 10px;
        text-align: center;
        min-width: 150px;
        transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1), border-color 0.25s ease;
    }
    .cutout-frame:hover { transform: scale(1.06); border-color: #0d6efd; }
    .ga-frame {
        background: #ffffff;
        border: 1.5px solid #cbd5e1;
        border-radius: 10px;
        padding: 12px;
        animation: fadeSlideUp 0.5s ease both;
        transition: box-shadow 0.25s ease, transform 0.25s ease;
    }
    .ga-frame:hover { transform: translateY(-2px); box-shadow: 0 10px 22px rgba(15, 23, 42, 0.1); }
    .ga-chip {
        display: inline-block;
        background: #ffffff;
        border: 1px solid #cbd5e1;
        color: #1e293b;
        padding: 3px 9px;
        border-radius: 5px;
        font-family: monospace;
        font-size: 12px;
        font-weight: 700;
        margin-right: 6px;
        margin-top: 6px;
        transition: background-color 0.2s ease, color 0.2s ease;
    }
    .ga-chip:hover { background: #0d6efd; color: #ffffff; border-color: #0d6efd; }
    div[data-testid="stMetric"] {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        padding: 12px 14px;
        border-radius: 8px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    div[data-testid="stMetric"]:hover { transform: translateY(-3px); box-shadow: 0 6px 16px rgba(0, 0, 0, 0.07); }
    button[data-baseweb="tab"] { transition: all 0.25s ease !important; font-weight: 600 !important; }
</style>
""", unsafe_allow_html=True)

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
        min_photo_html = svg_to_img_tag(get_fan_photo_cutout_svg(min_info["photo_type"], min_fan["Series"]), width_px=135)

        col_min, col_alt = st.columns(2)

        with col_min:
            st.subheader("📌 Minimum Required Fan Model")
            st.markdown(f"""
            <div class="result-box">
                <div class="card-flex">
                    <div>
                        <h4>Minimum Model: {min_fan['Model']}</h4>
                        <p><b>Series:</b> {min_fan['Series']}</p>
                        <p><b>Working CFM Range:</b> {min_fan['Working CFM Range']} CFM</p>
                        <p class="big-val">Static Produced @ {int(target_cfm)} CFM: {min_fan[static_col]} mm WC</p>
                        <p class="big-val">Noise Produced @ {int(target_cfm)} CFM: {min_fan[noise_col]} dB(A) ({db_to_nc(min_fan[noise_col])})</p>
                        <p><b>Power / RPM:</b> {min_fan['Power']} | {min_fan['RPM']} RPM | Duct: {min_fan['Duct Size']}</p>
                        <div>
                            <span class="ga-chip">W: {min_info['dim_w']} mm</span>
                            <span class="ga-chip">D: {min_info['dim_d']} mm</span>
                            <span class="ga-chip">H: {min_info['dim_h']} mm</span>
                        </div>
                    </div>
                    <div class="cutout-frame">
                        {min_photo_html}
                        <small style="color:#475569; font-weight:600;">Photo Cutout</small>
                    </div>
                </div>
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
            alt_info = CATALOG[alt_fan["Series"]][alt_fan["Model"]]
            alt_photo_html = svg_to_img_tag(get_fan_photo_cutout_svg(alt_info["photo_type"], alt_fan["Series"]), width_px=135)

            sp_diff = round(alt_fan[static_col] - min_fan[static_col], 2)
            db_diff = round(alt_fan[noise_col] - min_fan[noise_col], 1)
            sp_sign = "+" if sp_diff >= 0 else ""
            db_sign = "+" if db_diff >= 0 else ""

            st.markdown(f"""
            <div class="upgrade-box">
                <div class="card-flex">
                    <div>
                        <h4>Selected Model: {alt_fan['Model']}</h4>
                        <p><b>Series:</b> {alt_fan['Series']}</p>
                        <p><b>Working CFM Range:</b> {alt_fan['Working CFM Range']} CFM</p>
                        <p class="green-val">Static Produced @ {int(target_cfm)} CFM: {alt_fan[static_col]} mm WC ({sp_sign}{sp_diff} mm WC vs Min)</p>
                        <p class="green-val">Noise Produced @ {int(target_cfm)} CFM: {alt_fan[noise_col]} dB(A) ({db_sign}{db_diff} dB | {db_to_nc(alt_fan[noise_col])})</p>
                        <p><b>Power / RPM:</b> {alt_fan['Power']} | {alt_fan['RPM']} RPM | Duct: {alt_fan['Duct Size']}</p>
                        <div>
                            <span class="ga-chip">W: {alt_info['dim_w']} mm</span>
                            <span class="ga-chip">D: {alt_info['dim_d']} mm</span>
                            <span class="ga-chip">H: {alt_info['dim_h']} mm</span>
                        </div>
                    </div>
                    <div class="cutout-frame">
                        {alt_photo_html}
                        <small style="color:#475569; font-weight:600;">Photo Cutout</small>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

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
        st.download_button("📥 Download CSV Sheet", data=df_excel.to_csv(index=False).encode("utf-8"), file_name=f"HVAC_Fan_Sheet_{int(target_cfm)}CFM.csv", mime="text/csv", use_container_width=True)
    with b2:
        excel_buf = io.BytesIO()
        with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
            df_excel.to_excel(writer, index=False, sheet_name="Fan Selection")
        st.download_button("📊 Download Excel (.xlsx)", data=excel_buf.getvalue(), file_name=f"HVAC_Fan_Sheet_{int(target_cfm)}CFM.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)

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
        spec_photo_html = svg_to_img_tag(get_fan_photo_cutout_svg(m_info["photo_type"], s_name), width_px=130)
        st.markdown(f"""
        <div class="result-box">
            <div class="card-flex">
                <div>
                    <h4>{m_name}</h4>
                    <p><b>Series:</b> {s_name}</p>
                    <p><b>Catalog SP Range:</b> {m_info['sp_range_mmwc']} mm WC</p>
                    <p><b>Shutoff Max Static (0 CFM):</b> {round(shutoff_mmwc, 2)} mm WC ({m_info['max_pa']} Pa)</p>
                    <p><b>Free Air Max Flow (0 Static):</b> {round(free_air_cfm, 0):.0f} CFM ({m_info['free_air_cmh']} m³/h)</p>
                    <p><b>Noise / NC Rating:</b> {m_info['db']} dB(A) | <b>{m_info['nc']}</b></p>
                    <p><b>Speed / Power:</b> {m_info['rpm']} RPM | {m_info['power']}</p>
                    <p><b>Duct Connection:</b> {m_info['duct']}</p>
                    <div>
                        <span class="ga-chip">W: {m_info['dim_w']} mm</span>
                        <span class="ga-chip">D: {m_info['dim_d']} mm</span>
                        <span class="ga-chip">H: {m_info['dim_h']} mm</span>
                    </div>
                </div>
                <div class="cutout-frame">
                    {spec_photo_html}
                    <small style="color:#475569; font-weight:600;">Photo Cutout</small>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        cfm_steps = np.linspace(m_info["min_cfm"], m_info["max_cfm"], 6)
        step_rows = []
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
        photo_svg = get_fan_photo_cutout_svg(g_info["photo_type"], g_series)
        st.markdown(f"""
        <div class="cutout-frame" style="padding:18px;">
            {svg_to_img_tag(photo_svg, width_px=210)}
            <h4 style="margin:10px 0 4px 0; color:#111;">{g_model}</h4>
            <p style="margin:0; font-size:13px; color:#475569;">{g_series}</p>
        </div>
        """, unsafe_allow_html=True)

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
        st.markdown(f'<div class="ga-frame">{svg_to_img_tag(ga_svg, width_px=640)}</div>', unsafe_allow_html=True)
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
        fig_g.add_trace(go.Scatter(x=q_vals, y=p_vals, mode="lines", name="Performance Curve", line=dict(color="#0d6efd", width=3)))
        fig_g.add_trace(go.Scatter(
            x=[g_info["min_cfm"], g_info["max_cfm"]],
            y=[g_sp_min, g_sp_max],
            mode="markers+text",
            name="Working Envelope",
            text=[f"Min: {g_info['min_cfm']} CFM", f"Max: {g_info['max_cfm']} CFM"],
            textposition=["top right", "top right"],
            marker=dict(color="#dc3545", size=10)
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
