import io
import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

# 1. PAGE CONFIGURATION & MODERN STYLING
st.set_page_config(page_title="HVAC Fan Selection Simulator", page_icon="🌀", layout="wide")

st.markdown("""
<style>
    .metric-card {
        background-color: #f8f9fa;
        border-left: 5px solid #0d6efd;
        padding: 15px;
        border-radius: 6px;
        margin-bottom: 12px;
        color: #111;
    }
    .metric-card h4 { margin: 0 0 8px 0; color: #0d6efd; }
    .metric-card p { margin: 4px 0; font-size: 14px; }
</style>
""", unsafe_allow_html=True)

# 2. CONVERSION CONSTANTS
CMH_TO_CFM = 1 / 1.69901
PA_TO_MMWC = 1 / 9.80665

# 3. CATALOG DATABASE (Part A: KRUGER CCE Series)
CATALOG = {
    "KRUGER CCE Series (Cabinet Inline)": {
        "CCE 140 4P-1 1SY": {
            "speeds": {"High Speed": (641, 157, 1450, 61)},
            "power": "112 W", "phase": "1Ph / 220V / 50Hz", "duct": "198 x 111 mm (Outlet)"
        },
        "CCE 160 4P-1 1SY": {
            "speeds": {"High Speed": (914, 258, 1400, 52)},
            "power": "148 W", "phase": "1Ph / 220V / 50Hz", "duct": "204 x 204 mm (Outlet)"
        },
        "CCE 7-7 4P-1 1SY": {
            "speeds": {"High Speed": (1577, 318, 1300, 52)},
            "power": "255 W", "phase": "1Ph / 220V / 50Hz", "duct": "263 x 232 mm (Outlet)"
        },
        "CCE 8-8 4P-1 1SY": {
            "speeds": {"High Speed": (1613, 437, 1300, 50)},
            "power": "328 W", "phase": "1Ph / 220V / 50Hz", "duct": "291 x 260 mm (Outlet)"
        },
        "CCE 9-7T 4P-1 3SY": {
            "speeds": {
                "High Speed": (1879, 513, 1200, 51),
                "Mid Speed":  (1620, 470, 1150, 50),
                "Low Speed":  (1350, 440, 1100, 48)
            },
            "power": "560/500/430 W", "phase": "1Ph / 220V / 50Hz", "duct": "236 x 266 mm (Outlet)"
        },
        "CCE 9-7 4P-1 3SY": {
            "speeds": {
                "High Speed": (2084, 568, 1200, 47),
                "Mid Speed":  (1800, 515, 1150, 46),
                "Low Speed":  (1550, 460, 1100, 45)
            },
            "power": "590/500/430 W", "phase": "1Ph / 220V / 50Hz", "duct": "236 x 266 mm (Outlet)"
        },
        "CCE 9-9T 4P-1 3SY": {
            "speeds": {
                "High Speed": (2426, 556, 1300, 56),
                "Mid Speed":  (1850, 520, 1100, 52),
                "Low Speed":  (1400, 480, 800, 48)
            },
            "power": "780/520/360 W", "phase": "1Ph / 220V / 50Hz", "duct": "302 x 266 mm (Outlet)"
        },
        "CCE 9-9 4P-1 3SY": {
            "speeds": {
                "High Speed": (2574, 522, 1300, 51),
                "Mid Speed":  (1950, 495, 1100, 48),
                "Low Speed":  (1450, 460, 800, 45)
            },
            "power": "800/520/360 W", "phase": "1Ph / 220V / 50Hz", "duct": "302 x 266 mm (Outlet)"
        },
        "CCE 10-8 4P-1 3SY": {
            "speeds": {
                "High Speed": (3639, 740, 1300, 59),
                "Mid Speed":  (3200, 680, 1250, 57),
                "Low Speed":  (2850, 610, 1150, 55)
            },
            "power": "1370/1120/940 W", "phase": "1Ph / 220V / 50Hz", "duct": "269 x 293 mm (Outlet)"
        },
        "CCE 10-10 4P-1 3SY": {
            "speeds": {
                "High Speed": (3857, 752, 1300, 59),
                "Mid Speed":  (3450, 685, 1250, 57),
                "Low Speed":  (3000, 615, 1150, 55)
            },
            "power": "1420/1100/950 W", "phase": "1Ph / 220V / 50Hz", "duct": "335 x 293 mm (Outlet)"
        },
        "CCE 12-9 6P-1 3SY": {
            "speeds": {
                "High Speed": (4547, 427, 940, 59),
                "Mid Speed":  (3000, 395, 820, 55),
                "Low Speed":  (2200, 355, 620, 51)
            },
            "power": "1150/700/450 W", "phase": "1Ph / 220V / 50Hz", "duct": "313 x 345 mm (Outlet)"
        },
        "CCE 12-12 6P-1 3SY": {
            "speeds": {
                "High Speed": (5200, 455, 940, 62),
                "Mid Speed":  (3400, 420, 820, 58),
                "Low Speed":  (2400, 375, 620, 54)
            },
            "power": "1220/700/450 W", "phase": "1Ph / 220V / 50Hz", "duct": "399 x 345 mm (Outlet)"
        },
        "CCE 15-11 6P-3 1S (50Hz)": {
            "speeds": {"High Speed": (9770, 570, 950, 65)},
            "power": "3563 W", "phase": "3Ph / 380V / 50Hz", "duct": "377 x 408 mm (Outlet)"
        },
        "CCE 15-15 6P-3 1S (50Hz)": {
            "speeds": {"High Speed": (11490, 577, 950, 68)},
            "power": "3987 W", "phase": "3Ph / 380V / 50Hz", "duct": "475 x 408 mm (Outlet)"
        },
        "CCE 18-13 6P-3 1S (50Hz)": {
            "speeds": {"High Speed": (16463, 710, 960, 71)},
            "power": "7953 W", "phase": "3Ph / 380V / 50Hz", "duct": "434 x 482 mm (Outlet)"
        },
        "CCE 18-18 6P-3 1S (50Hz)": {
            "speeds": {"High Speed": (18645, 745, 960, 71)},
            "power": "8511 W", "phase": "3Ph / 380V / 50Hz", "duct": "561 x 482 mm (Outlet)"
        },
    },
    "ASTBERG Ceiling Cassette / Mounted Fans": {
        "ASP-1001 (Ceiling Heavy Duty)": {
            "speeds": {"High Speed": (170, 120, 1400, 32)},
            "power": "25 W", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        },
        "ASP-1002 (Ceiling Heavy Duty)": {
            "speeds": {"High Speed": (200, 150, 1450, 32)},
            "power": "28 W", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        },
        "ASP-1010 (Ceiling Heavy Duty)": {
            "speeds": {"High Speed": (200, 170, 1500, 31)},
            "power": "30 W", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        },
        "ASE-1003 (Ceiling Heavy Duty)": {
            "speeds": {"High Speed": (200, 150, 1450, 29)},
            "power": "26 W", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        },
        "ASE-1501 / 1502 (Ceiling Heavy Duty)": {
            "speeds": {"High Speed": (270, 170, 1450, 34)},
            "power": "45 W", "phase": "1Ph / 220V / 50Hz", "duct": "6 inch (150 mm)"
        },
        "ASE-1503 (Ceiling Heavy Duty)": {
            "speeds": {"High Speed": (300, 180, 1500, 34)},
            "power": "48 W", "phase": "1Ph / 220V / 50Hz", "duct": "6 inch (150 mm)"
        },
        "ASP-5050 (Multi-Point Ceiling Cassette)": {
            "speeds": {"High Speed": (200, 170, 1500, 31)},
            "power": "30 W", "phase": "1Ph / 220V / 50Hz", "duct": "100 mm Main + 75 mm Aux"
        },
        "APT10-21S (Ceiling Cassette)": {
            "speeds": {"High Speed": (150, 100, 1350, 33)},
            "power": "25 W", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        },
        "APT10-24SL (Ceiling Cassette)": {
            "speeds": {"High Speed": (200, 110, 1400, 35)},
            "power": "30 W", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        },
        "APT15-27SL (Ceiling Cassette)": {
            "speeds": {"High Speed": (300, 120, 1400, 33)},
            "power": "45 W", "phase": "1Ph / 220V / 50Hz", "duct": "6 inch (150 mm)"
        },
        "ASL-1005 (Ceiling Cassette + LED)": {
            "speeds": {"High Speed": (200, 140, 1400, 33)},
            "power": "30 W Fan + 15 W LED", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        }
    },
    "ASTBERG AF Series (Mixed Flow Inline)": {
        "AF-100": {
            "speeds": {"High Speed": (198, 156, 2200, 31), "Low Speed": (165, 130, 1850, 26)},
            "power": "26/23 W", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        },
        "AF-125": {
            "speeds": {"High Speed": (284, 159, 2250, 31), "Low Speed": (248, 132, 1850, 26)},
            "power": "33/28 W", "phase": "1Ph / 220V / 50Hz", "duct": "5 inch (125 mm)"
        },
        "AF-150": {
            "speeds": {"High Speed": (530, 300, 2550, 33), "Low Speed": (410, 240, 1850, 29)},
            "power": "54/44 W", "phase": "1Ph / 220V / 50Hz", "duct": "6 inch (150 mm)"
        },
        "AF-200": {
            "speeds": {"High Speed": (840, 352, 2450, 63), "Low Speed": (690, 274, 1950, 55)},
            "power": "128/123 W", "phase": "1Ph / 220V / 50Hz", "duct": "8 inch (200 mm)"
        },
        "AF-250": {
            "speeds": {"High Speed": (1405, 488, 2450, 66), "Low Speed": (1064, 381, 1850, 58)},
            "power": "225/165 W", "phase": "1Ph / 220V / 50Hz", "duct": "10 inch (250 mm)"
        },
        "AF-315": {
            "speeds": {"High Speed": (2206, 693, 2350, 69), "Low Speed": (1750, 547, 1650, 61)},
            "power": "390/275 W", "phase": "1Ph / 220V / 50Hz", "duct": "12 inch (315 mm)"
        }
    }
}

# 4. HEADER & SIDEBAR CONTROLS
st.title("🌀 HVAC Fan Selection & Static Pressure Simulator")
st.caption("Integrated Catalog Performance Matrix: KRUGER CCE Cabinet Fans, ASTBERG Ceiling Cassette Fans & AF Inline Fans")

with st.sidebar:
    st.header("⚙️ Simulation Settings")
    selected_series = st.selectbox("Select Product Series", list(CATALOG.keys()))
    unit_system = st.radio("Measurement Units", ["Imperial (CFM & mm of WC)", "Metric (m³/h & Pa)"])
    is_imperial = "Imperial" in unit_system

    st.divider()
    st.subheader("🎯 Target Duty Point")
    if is_imperial:
        target_flow = st.number_input("Target Airflow (CFM)", min_value=0.0, value=1000.0, step=25.0)
        target_sp = st.number_input("Required Static Pressure (mm of WC)", min_value=0.0, value=25.0, step=2.0)
        flow_unit, sp_unit = "CFM", "mm WC"
    else:
        target_flow = st.number_input("Target Airflow (m³/h)", min_value=0.0, value=1700.0, step=50.0)
        target_sp = st.number_input("Required Static Pressure (Pa)", min_value=0.0, value=250.0, step=10.0)
        flow_unit, sp_unit = "m³/h", "Pa"

    max_db_filter = st.slider("Max Noise Limit dB(A)", min_value=25, max_value=80, value=75)
# 5. PERFORMANCE CALCULATION ENGINE
series_data = CATALOG[selected_series]
valid_matches = []
all_at_target_flow = []

for model, info in series_data.items():
    for speed_name, (max_cmh, max_pa, rpm, db_a) in info["speeds"].items():
        if db_a > max_db_filter:
            continue

        max_q = max_cmh * CMH_TO_CFM if is_imperial else float(max_cmh)
        max_p = max_pa * PA_TO_MMWC if is_imperial else float(max_pa)

        if target_flow <= max_q:
            avail_p = max_p * (1 - (target_flow / max_q) ** 2)
            avail_pa_raw = max_pa * (1 - (target_flow / max_q) ** 2)
            avail_mmwc_raw = avail_pa_raw * PA_TO_MMWC

            all_at_target_flow.append({
                "Model": model,
                "Speed": speed_name,
                "RPM": rpm,
                "Noise dB(A)": db_a,
                "Static @ Target Flow (mm WC)": round(avail_mmwc_raw, 2),
                "Static @ Target Flow (Pa)": round(avail_pa_raw, 1),
                "Max Flow (CFM)": round(max_cmh * CMH_TO_CFM, 0),
                "Power": info["power"],
                "Duct / Collar": info["duct"],
                "Meets Static Req?": "✅ Yes" if avail_p >= target_sp else "❌ Low Static"
            })

            if avail_p >= target_sp:
                optimal_q = max_q * 0.58
                bep_distance = abs(target_flow - optimal_q)
                valid_matches.append({
                    "score": bep_distance,
                    "model": model,
                    "speed": speed_name,
                    "avail_p": avail_p,
                    "avail_pa": avail_pa_raw,
                    "avail_mmwc": avail_mmwc_raw,
                    "rpm": rpm,
                    "db": db_a,
                    "power": info["power"],
                    "duct": info["duct"],
                    "phase": info["phase"]
                })

# 6. MAIN DASHBOARD LAYOUT
col_left, col_right = st.columns([1.15, 1.85])

with col_left:
    st.subheader("💡 Optimal Fan Selection")
    if valid_matches:
        valid_matches.sort(key=lambda x: x["score"])
        best = valid_matches[0]

        st.markdown(f"""
        <div class="metric-card">
            <h4>🏆 {best['model']}</h4>
            <p><b>Operating Speed:</b> {best['speed']} ({best['rpm']} RPM)</p>
            <p><b>Available Static at {target_flow:.0f} {flow_unit}:</b> {best['avail_mmwc']:.2f} mm WC ({best['avail_pa']:.1f} Pa)</p>
            <p><b>Noise Level:</b> {best['db']} dB(A)</p>
            <p><b>Motor Input Power:</b> {best['power']} ({best['phase']})</p>
            <p><b>Duct / Outlet Size:</b> {best['duct']}</p>
        </div>
        """, unsafe_allow_html=True)

        if len(valid_matches) > 1:
            with st.expander(f"View {len(valid_matches) - 1} Alternative Valid Options"):
                for alt in valid_matches[1:5]:
                    st.markdown(
                        f"**{alt['model']}** ({alt['speed']} @ {alt['rpm']} RPM) — "
                        f"Static: **{alt['avail_mmwc']:.2f} mm WC** ({alt['avail_pa']:.0f} Pa) | Noise: **{alt['db']} dB(A)**"
                    )
    else:
        st.error(
            f"❌ No single fan in **{selected_series}** meets **{target_flow:.0f} {flow_unit}** at "
            f"**{target_sp:.1f} {sp_unit}** within {max_db_filter} dB(A). Try switching product series or increasing the noise limit."
        )

    st.subheader(f"📊 Static Pressure Achieved at {target_flow:.0f} {flow_unit}")
    if all_at_target_flow:
        df_results = pd.DataFrame(all_at_target_flow)
        st.dataframe(df_results, use_container_width=True, hide_index=True)

        # Download Buttons (CSV & Excel)
        dl_col1, dl_col2 = st.columns(2)
        with dl_col1:
            csv_data = df_results.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"fan_selection_{int(target_flow)}_{flow_unit.replace('/', '')}.csv",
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
                file_name=f"fan_selection_{int(target_flow)}_{flow_unit.replace('/', '')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
    else:
        st.info("Target airflow exceeds the maximum free-air capacity of all models in this series.")

with col_right:
    st.subheader("📈 System Performance Curve Matrix")
    fig = go.Figure()

    palette = [
        "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd",
        "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf",
        "#003f5c", "#bc5090", "#ffa600", "#2f4b7c", "#665191", "#a05195"
    ]
    dash_styles = {"High Speed": "solid", "Mid Speed": "dashdot", "Low Speed": "dash"}

    max_x_plot, max_y_plot = 100, 10

    for idx, (model, info) in enumerate(series_data.items()):
        color = palette[idx % len(palette)]
        for speed_name, (max_cmh, max_pa, rpm, db_a) in info["speeds"].items():
            if db_a > max_db_filter:
                continue

            max_q = max_cmh * CMH_TO_CFM if is_imperial else float(max_cmh)
            max_p = max_pa * PA_TO_MMWC if is_imperial else float(max_pa)

            max_x_plot = max(max_x_plot, max_q * 1.05)
            max_y_plot = max(max_y_plot, max_p * 1.1)

            q_vals = np.linspace(0, max_q, 60)
            p_vals = max_p * (1 - (q_vals / max_q) ** 2)

            fig.add_trace(go.Scatter(
                x=q_vals,
                y=p_vals,
                mode="lines",
                name=f"{model} ({speed_name[:2]})",
                line=dict(color=color, width=2 if speed_name == "High Speed" else 1.4, dash=dash_styles.get(speed_name, "solid")),
                hovertemplate=(
                    f"<b>{model}</b><br>"
                    f"Speed: {speed_name} ({rpm} RPM)<br>"
                    f"Noise: {db_a} dB(A)<br>"
                    f"Flow: %{{x:.1f}} {flow_unit}<br>"
                    f"Static: %{{y:.2f}} {sp_unit}<extra></extra>"
                )
            ))

    # Plot user's target duty point
    fig.add_trace(go.Scatter(
        x=[target_flow],
        y=[target_sp],
        mode="markers+text",
        name="Your Duty Point",
        text=[f"  Target ({target_flow:.0f} {flow_unit}, {target_sp:.1f} {sp_unit})"],
        textposition="top right",
        marker=dict(color="black", size=13, symbol="x", line=dict(width=2, color="red"))
    ))

    fig.update_layout(
        xaxis=dict(title=f"Airflow Volume ({flow_unit})", range=[0, max(max_x_plot, target_flow * 1.15)]),
        yaxis=dict(title=f"Static Pressure ({sp_unit})", range=[0, max(max_y_plot, target_sp * 1.2)]),
        height=640,
        hovermode="closest",
        legend=dict(orientation="v", yanchor="top", y=1, xanchor="left", x=1.02)
    )
    st.plotly_chart(fig, use_container_width=True)
