import io
import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from catalog_data import CATALOG, CMH_TO_CFM, PA_TO_MMWC
from calculator import get_models_for_cfm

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
