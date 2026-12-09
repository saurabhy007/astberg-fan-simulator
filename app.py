# app.py
import io
import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from catalog_data import CATALOG, CMH_TO_CFM, PA_TO_MMWC
from calculator import evaluate_fans

# 1. PAGE CONFIG & STYLING
st.set_page_config(page_title="HVAC Fan Model & Static Calculator", page_icon="🌀", layout="wide")

st.markdown("""
<style>
    .metric-card {
        background-color: #f8f9fa;
        border-left: 5px solid #0d6efd;
        padding: 16px;
        border-radius: 6px;
        margin-bottom: 14px;
        color: #111;
    }
    .metric-card h4 { margin: 0 0 8px 0; color: #0d6efd; }
    .metric-card p { margin: 4px 0; font-size: 14.5px; }
    .highlight-static {
        font-size: 17px;
        font-weight: 700;
        color: #198754;
    }
</style>
""", unsafe_allow_html=True)

# 2. HEADER & SIDEBAR CONTROLS
st.title("🌀 HVAC Fan Model & Max Static Pressure Selector")
st.caption("Selects fan models strictly by Airflow (CFM / m³/h) and Static Pressure (mm WC / Pa) — No dB filtering.")

with st.sidebar:
    st.header("⚙️ Input Duty Parameters")
    series_options = ["All Product Series"] + list(CATALOG.keys())
    selected_series = st.selectbox("Product Series", series_options)

    unit_system = st.radio("Measurement Units", ["Imperial (CFM & mm of WC)", "Metric (m³/h & Pa)"])
    is_imperial = "Imperial" in unit_system

    st.divider()
    if is_imperial:
        target_flow = st.number_input("Insert Airflow (CFM)", min_value=0.0, value=1000.0, step=25.0)
        target_sp = st.number_input("Required Static Pressure (mm of WC)", min_value=0.0, value=25.0, step=1.0)
        flow_unit, sp_unit = "CFM", "mm WC"
    else:
        target_flow = st.number_input("Insert Airflow (m³/h)", min_value=0.0, value=1700.0, step=50.0)
        target_sp = st.number_input("Required Static Pressure (Pa)", min_value=0.0, value=250.0, step=10.0)
        flow_unit, sp_unit = "m³/h", "Pa"

# 3. RUN CALCULATION
valid_matches, all_capable_models = evaluate_fans(selected_series, target_flow, target_sp, is_imperial)

# 4. MAIN DASHBOARD
col_left, col_right = st.columns([1.15, 1.85])

with col_left:
    st.subheader("🏆 Recommended Fan Model")
    if valid_matches:
        best = valid_matches[0]
        st.markdown(f"""
        <div class="metric-card">
            <h4>Model: {best['Model Number']}</h4>
            <p><b>Series:</b> {best['Series']}</p>
            <p><b>Operating Speed:</b> {best['Speed']} ({best['RPM']} RPM)</p>
            <p class="highlight-static">
                Max Static @ {target_flow:.0f} {flow_unit}: {best['Max Static @ Inserted Flow (mm WC)']} mm WC 
                ({best['Max Static @ Inserted Flow (Pa)']} Pa)
            </p>
            <p><b>Motor Power:</b> {best['Power']} ({best['Phase']})</p>
            <p><b>Duct / Outlet Size:</b> {best['Duct / Outlet']}</p>
        </div>
        """, unsafe_allow_html=True)

        if len(valid_matches) > 1:
            with st.expander(f"View {len(valid_matches) - 1} Other Matching Models"):
                for alt in valid_matches[1:]:
                    st.markdown(
                        f"**{alt['Model Number']}** ({alt['Speed']}) → Max Static: "
                        f"**{alt['Max Static @ Inserted Flow (mm WC)']} mm WC** "
                        f"({alt['Max Static @ Inserted Flow (Pa)']} Pa)"
                    )
    else:
        st.error(
            f"❌ No single fan in **{selected_series}** reaches **{target_flow:.0f} {flow_unit}** at "
            f"**{target_sp:.1f} {sp_unit}**. Check the table below to see the maximum static pressure "
            f"available at {target_flow:.0f} {flow_unit}."
        )

    # DIRECT MODEL INSPECTOR
    st.subheader("🔍 Check Any Specific Fan Model")
    if all_capable_models:
        model_choices = [f"{m['Model Number']} — {m['Speed']}" for m in all_capable_models]
        chosen_label = st.selectbox("Select Model to View Max Static at Inserted Flow", model_choices)
        chosen_idx = model_choices.index(chosen_label)
        chosen_fan = all_capable_models[chosen_idx]

        st.info(
            f"**{chosen_fan['Model Number']} ({chosen_fan['Speed']})** at **{target_flow:.0f} {flow_unit}** delivers up to:\n\n"
            f"- **{chosen_fan['Max Static @ Inserted Flow (mm WC)']} mm of WC**\n"
            f"- **{chosen_fan['Max Static @ Inserted Flow (Pa)']} Pa**\n"
            f"- Status vs Required ({target_sp:.1f} {sp_unit}): **{chosen_fan['Meets Static Req?']}**"
        )

    # SUMMARY TABLE & EXPORTS
    st.subheader(f"📊 All Models Capable of {target_flow:.0f} {flow_unit}")
    if all_capable_models:
        display_cols = [
            "Model Number", "Speed", "Max Static @ Inserted Flow (mm WC)",
            "Max Static @ Inserted Flow (Pa)", "RPM", "Free Air Max (CFM)",
            "Power", "Duct / Outlet", "Meets Static Req?"
        ]
        df_results = pd.DataFrame(all_capable_models)[display_cols]
        st.dataframe(df_results, use_container_width=True, hide_index=True)

        dl_col1, dl_col2 = st.columns(2)
        with dl_col1:
            csv_data = df_results.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"fan_models_{int(target_flow)}_{flow_unit.replace('/', '')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        with dl_col2:
            excel_buffer = io.BytesIO()
            with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                df_results.to_excel(writer, index=False, sheet_name="Fan Selection")
            st.download_button(
                label="📊 Download Excel (.xlsx)",
                data=excel_buffer.getvalue(),
                file_name=f"fan_models_{int(target_flow)}_{flow_unit.replace('/', '')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
    else:
        st.warning(f"Inserted airflow ({target_flow:.0f} {flow_unit}) exceeds the maximum free-air flow of all models in this selection.")

with col_right:
    st.subheader("📈 Fan Performance Curves (Airflow vs. Static Pressure)")
    fig = go.Figure()

    palette = [
        "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd",
        "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf",
        "#003f5c", "#bc5090", "#ffa600", "#2f4b7c", "#665191", "#a05195"
    ]
    dash_styles = {"High Speed": "solid", "Mid Speed": "dashdot", "Low Speed": "dash"}

    plot_series = CATALOG.items() if selected_series == "All Product Series" else [(selected_series, CATALOG[selected_series])]
    max_x_plot, max_y_plot = 100, 10
    color_idx = 0

    for _s_name, models_dict in plot_series:
        for model, info in models_dict.items():
            color = palette[color_idx % len(palette)]
            color_idx += 1
            for speed_name, (max_cmh, max_pa, rpm, _db_a) in info["speeds"].items():
                max_q = max_cmh * CMH_TO_CFM if is_imperial else float(max_cmh)
                max_p = max_pa * PA_TO_MMWC if is_imperial else float(max_pa)

                # Only plot curves that reach at least 50% of target flow to keep chart readable
                if selected_series == "All Product Series" and max_q < target_flow * 0.8:
                    continue

                max_x_plot = max(max_x_plot, max_q * 1.05)
                max_y_plot = max(max_y_plot, max_p * 1.1)

                q_vals = np.linspace(0, max_q, 60)
                p_vals = max_p * (1 - (q_vals / max_q) ** 2)

                fig.add_trace(go.Scatter(
                    x=q_vals,
                    y=p_vals,
                    mode="lines",
                    name=f"{model} ({speed_name[:2]})",
                    line=dict(
                        color=color,
                        width=2.2 if speed_name == "High Speed" else 1.4,
                        dash=dash_styles.get(speed_name, "solid")
                    ),
                    hovertemplate=(
                        f"<b>{model}</b><br>"
                        f"Speed: {speed_name} ({rpm} RPM)<br>"
                        f"Flow: %{{x:.1f}} {flow_unit}<br>"
                        f"Max Static: %{{y:.2f}} {sp_unit}<extra></extra>"
                    )
                ))

    # Vertical reference line at inserted CFM / Airflow
    fig.add_vline(
        x=target_flow,
        line_width=1.5,
        line_dash="dot",
        line_color="gray",
        annotation_text=f"Inserted Flow: {target_flow:.0f} {flow_unit}",
        annotation_position="top left"
    )

    # User's Duty Point Marker
    fig.add_trace(go.Scatter(
        x=[target_flow],
        y=[target_sp],
        mode="markers+text",
        name="Required Duty Point",
        text=[f"  Duty ({target_flow:.0f} {flow_unit}, {target_sp:.1f} {sp_unit})"],
        textposition="top right",
        marker=dict(color="black", size=13, symbol="x", line=dict(width=2, color="red"))
    ))

    fig.update_layout(
        xaxis=dict(title=f"Airflow ({flow_unit})", range=[0, max(max_x_plot, target_flow * 1.15)]),
        yaxis=dict(title=f"Static Pressure ({sp_unit})", range=[0, max(max_y_plot, target_sp * 1.2)]),
        height=660,
        hovermode="closest",
        legend=dict(orientation="v", yanchor="top", y=1, xanchor="left", x=1.02)
    )
    st.plotly_chart(fig, use_container_width=True)
