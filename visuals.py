import os
import re
import base64
import streamlit as st
import streamlit.components.v1 as components

def _find_real_photo(model_name: str, folder: str = "assets") -> str | None:
    """Checks if an actual cropped catalog photo exists in assets/ for this fan model."""
    if not os.path.isdir(folder):
        return None
    clean_base = re.sub(r"[^A-Za-z0-9_-]+", "_", model_name).strip("_")
    short_base = model_name.split("/")[0].split("(")[0].strip()
    short_clean = re.sub(r"[^A-Za-z0-9_-]+", "_", short_base).strip("_")
    for candidate in (model_name, clean_base, short_base, short_clean):
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            path = os.path.join(folder, candidate + ext)
            if os.path.isfile(path):
                return path
    return None

def render_fan_photo(model_name: str, photo_type: str, brand: str = "KRUGER", height_px: int = 190):
    """Displays real catalog photo from assets/ if available, else clean unclipped 2D technical silhouette."""
    real_path = _find_real_photo(model_name, "assets")
    if real_path:
        with open(real_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        ext = os.path.splitext(real_path)[1].lstrip(".").lower()
        mime = "jpeg" if ext in ("jpg", "jpeg") else ext
        html = f"""
        <div style="display:flex;justify-content:center;align-items:center;height:{height_px-12}px;background:#fff;border-radius:10px;padding:6px;box-sizing:border-box;transition:transform 0.3s ease;"
             onmouseover="this.style.transform='scale(1.04)'" onmouseout="this.style.transform='scale(1)'">
            <img src="data:image/{mime};base64,{b64}" style="max-width:100%;max-height:100%;object-fit:contain;border-radius:6px;"/>
        </div>
        """
        components.html(html, height=height_px)
        return

    svg_str = get_fan_2d_outline_svg(photo_type, brand)
    render_svg(svg_str, height_px=height_px)

def render_svg(svg_str: str, height_px: int = 260):
    """Renders full-frame responsive SVG with zero clipping and smooth entrance transition."""
    html_code = f"""
    <style>
      @keyframes smoothReveal {{
        from {{ opacity: 0; transform: translateY(8px) scale(0.97); }}
        to {{ opacity: 1; transform: translateY(0) scale(1); }}
      }}
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      body {{ background: transparent; overflow: hidden; }}
      .frame {{
        width: 100%;
        height: {height_px - 6}px;
        background: #ffffff;
        border-radius: 10px;
        padding: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        animation: smoothReveal 0.4s cubic-bezier(0.22, 1, 0.36, 1) both;
        transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.3s ease;
      }}
      .frame:hover {{
        transform: scale(1.02);
        box-shadow: 0 8px 20px rgba(2, 132, 199, 0.18);
      }}
      svg {{
        width: 100%;
        height: 100%;
        object-fit: contain;
      }}
    </style>
    <div class="frame">{svg_str}</div>
    """
    components.html(html_code, height=height_px)

def get_fan_2d_outline_svg(photo_type: str, brand: str = "KRUGER") -> str:
    """Clean flat 2D technical silhouette (fallback when real photo is not yet in assets/)."""
    accent = "#e11d48" if "KRUGER" in brand.upper() else "#0284c7"
    label = "KRUGER" if "KRUGER" in brand.upper() else "ASTBERG"

    if photo_type in ("cassette_grille", "cassette_led"):
        lines = "".join(f'<line x1="45" y1="{y}" x2="155" y2="{y}" stroke="#64748b" stroke-width="2.5"/>' for y in range(48, 145, 11))
        ring = '<circle cx="100" cy="95" r="42" fill="none" stroke="#0ea5e9" stroke-width="4"/>' if photo_type == "cassette_led" else ""
        return f"""<svg xmlns="http://w3.org" viewBox="0 0 200 180">
          <rect x="25" y="18" width="150" height="144" rx="8" fill="#f8fafc" stroke="#334155" stroke-width="2.5"/>
          <rect x="38" y="32" width="124" height="114" rx="4" fill="#e2e8f0" stroke="#94a3b8" stroke-width="1.5"/>
          {lines}{ring}
          <rect x="72" y="148" width="56" height="12" rx="3" fill="{accent}"/>
          <text x="100" y="157" font-family="sans-serif" font-size="7.5" font-weight="bold" fill="#fff" text-anchor="middle">{label}</text>
        </svg>"""

    elif photo_type in ("inline_mixed", "inline_ec"):
        fill = "#1e293b" if photo_type == "inline_ec" else "#475569"
        return f"""<svg xmlns="http://w3.org" viewBox="0 0 220 160">
          <rect x="14" y="54" width="32" height="52" rx="3" fill="#334155" stroke="#0f172a" stroke-width="2"/>
          <rect x="174" y="54" width="32" height="52" rx="3" fill="#334155" stroke="#0f172a" stroke-width="2"/>
          <rect x="44" y="34" width="132" height="92" rx="22" fill="{fill}" stroke="#0f172a" stroke-width="2.5"/>
          <rect x="86" y="18" width="48" height="18" rx="3" fill="#0f172a"/>
          <rect x="60" y="126" width="100" height="12" rx="2" fill="#64748b"/>
          <rect x="80" y="72" width="60" height="16" rx="3" fill="{accent}"/>
          <text x="110" y="83" font-family="sans-serif" font-size="8" font-weight="bold" fill="#fff" text-anchor="middle">{label}</text>
        </svg>"""

    elif photo_type == "circular_duct":
        return f"""<svg xmlns="http://w3.org" viewBox="0 0 210 170">
          <rect x="80" y="12" width="50" height="24" rx="2" fill="#94a3b8" stroke="#334155" stroke-width="2"/>
          <rect x="80" y="134" width="50" height="24" rx="2" fill="#94a3b8" stroke="#334155" stroke-width="2"/>
          <ellipse cx="105" cy="85" rx="74" ry="50" fill="#e2e8f0" stroke="#334155" stroke-width="2.5"/>
          <line x1="31" y1="85" x2="179" y2="85" stroke="#475569" stroke-width="2"/>
          <rect x="80" y="94" width="50" height="15" rx="3" fill="{accent}"/>
          <text x="105" y="104" font-family="sans-serif" font-size="7.5" font-weight="bold" fill="#fff" text-anchor="middle">{label}</text>
        </svg>"""

    elif photo_type == "cabinet_fan":
        return f"""<svg xmlns="http://w3.org" viewBox="0 0 220 170">
          <rect x="28" y="24" width="164" height="122" rx="4" fill="#e2e8f0" stroke="#334155" stroke-width="2.5"/>
          <line x1="28" y1="24" x2="192" y2="146" stroke="#94a3b8" stroke-width="1.2"/>
          <line x1="192" y1="24" x2="28" y2="146" stroke="#94a3b8" stroke-width="1.2"/>
          <rect x="14" y="54" width="14" height="62" fill="#94a3b8" stroke="#334155" stroke-width="2"/>
          <rect x="192" y="58" width="14" height="54" fill="#94a3b8" stroke="#334155" stroke-width="2"/>
          <rect x="82" y="76" width="56" height="18" rx="3" fill="{accent}"/>
          <text x="110" y="88" font-family="sans-serif" font-size="8" font-weight="bold" fill="#fff" text-anchor="middle">{label}</text>
        </svg>"""

    else:
        lines = "".join(f'<line x1="42" y1="{y}" x2="158" y2="{y}" stroke="#64748b" stroke-width="3"/>' for y in range(42, 138, 12))
        return f"""<svg xmlns="http://w3.org" viewBox="0 0 200 180">
          <rect x="30" y="20" width="140" height="140" rx="10" fill="#f8fafc" stroke="#334155" stroke-width="2.5"/>
          <circle cx="100" cy="88" r="46" fill="#e2e8f0" stroke="#94a3b8" stroke-width="2"/>
          {lines}
          <rect x="44" y="140" width="46" height="13" rx="2" fill="{accent}"/>
          <text x="67" y="149" font-family="sans-serif" font-size="7" font-weight="bold" fill="#fff" text-anchor="middle">{label}</text>
        </svg>"""
def get_ga_drawing_cutout_svg(model_name: str, info: dict) -> str:
    """Generates a full-frame unclipped 2D GA Orthographic Drawing with W, D, H & Cutout callouts."""
    w = info.get("dim_w", "-")
    d = info.get("dim_d", "-")
    h = info.get("dim_h", "-")
    cutout = info.get("cutout", info.get("duct", "-"))
    ga_type = info.get("ga_type", "cabinet_fan")

    header = "".join([
        '<rect x="2" y="2" width="556" height="256" rx="8" fill="#ffffff" stroke="#1e293b" stroke-width="2"/>',
        '<rect x="2" y="2" width="556" height="30" rx="6" fill="#0f172a"/>',
        f'<text x="14" y="21" font-family="monospace" font-size="12.5" font-weight="bold" fill="#ffffff">GA DRAWING CUTOUT — {model_name}</text>',
        '<text x="546" y="21" font-family="monospace" font-size="11" fill="#38bdf8" text-anchor="end">ALL DIMS IN MM</text>'
    ])

    footer = "".join([
        '<rect x="12" y="220" width="536" height="28" rx="4" fill="#f1f5f9" stroke="#cbd5e1" stroke-width="1"/>',
        f'<text x="22" y="238" font-family="monospace" font-size="11.5" font-weight="bold" fill="#0f172a">W: {w} mm  |  D: {d} mm  |  H: {h} mm  |  Cutout/Spigot: {cutout}</text>'
    ])

    if ga_type == "cabinet_fan":
        body = "".join([
            '<text x="140" y="48" font-family="monospace" font-size="11" font-weight="bold" fill="#334155" text-anchor="middle">FRONT VIEW (OUTLET)</text>',
            '<rect x="75" y="60" width="130" height="112" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>',
            '<rect x="102" y="84" width="76" height="62" fill="#e2e8f0" stroke="#0f172a" stroke-width="1.5"/>',
            f'<text x="140" y="119" font-family="monospace" font-size="9" fill="#0f172a" text-anchor="middle">{info.get("duct", "")}</text>',
            '<line x1="75" y1="186" x2="205" y2="186" stroke="#dc2626" stroke-width="1.5"/>',
            '<line x1="75" y1="178" x2="75" y2="192" stroke="#dc2626" stroke-width="1.5"/>',
            '<line x1="205" y1="178" x2="205" y2="192" stroke="#dc2626" stroke-width="1.5"/>',
            f'<text x="140" y="205" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="middle">W = {w} mm</text>',
            '<line x1="55" y1="60" x2="55" y2="172" stroke="#dc2626" stroke-width="1.5"/>',
            '<line x1="48" y1="60" x2="62" y2="60" stroke="#dc2626" stroke-width="1.5"/>',
            '<line x1="48" y1="172" x2="62" y2="172" stroke="#dc2626" stroke-width="1.5"/>',
            f'<text x="46" y="120" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="end">H={h}</text>',
            '<text x="395" y="48" font-family="monospace" font-size="11" font-weight="bold" fill="#334155" text-anchor="middle">SIDE VIEW (AIRFLOW)</text>',
            '<rect x="330" y="60" width="130" height="112" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>',
            '<rect x="315" y="78" width="15" height="76" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.5"/>',
            '<rect x="460" y="84" width="15" height="62" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.5"/>',
            '<line x1="265" y1="116" x2="305" y2="116" stroke="#0284c7" stroke-width="2.5"/>',
            '<polygon points="305,111 314,116 305,121" fill="#0284c7"/>',
            '<text x="285" y="106" font-family="monospace" font-size="9" font-weight="bold" fill="#0284c7" text-anchor="middle">AIR</text>',
            '<line x1="482" y1="116" x2="520" y2="116" stroke="#0284c7" stroke-width="2.5"/>',
            '<polygon points="520,111 529,116 520,121" fill="#0284c7"/>',
            '<line x1="330" y1="186" x2="460" y2="186" stroke="#dc2626" stroke-width="1.5"/>',
            '<line x1="330" y1="178" x2="330" y2="192" stroke="#dc2626" stroke-width="1.5"/>',
            '<line x1="460" y1="178" x2="460" y2="192" stroke="#dc2626" stroke-width="1.5"/>',
            f'<text x="395" y="205" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="middle">D = {d} mm</text>'
        ])
    elif ga_type in ("inline_mixed", "circular_duct"):
        body = "".join([
            '<text x="140" y="48" font-family="monospace" font-size="11" font-weight="bold" fill="#334155" text-anchor="middle">END VIEW (Ø / W x H)</text>',
            '<circle cx="140" cy="116" r="52" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>',
            '<circle cx="140" cy="116" r="30" fill="#e2e8f0" stroke="#0f172a" stroke-width="1.5" stroke-dasharray="4,2"/>',
            '<line x1="88" y1="186" x2="192" y2="186" stroke="#dc2626" stroke-width="1.5"/>',
            f'<text x="140" y="205" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="middle">W = {w} mm</text>',
            f'<text x="72" y="120" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="end">H={h}</text>',
            '<text x="395" y="48" font-family="monospace" font-size="11" font-weight="bold" fill="#334155" text-anchor="middle">INLINE PROFILE (DEPTH)</text>',
            '<rect x="315" y="90" width="24" height="52" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.5"/>',
            '<rect x="339" y="68" width="112" height="96" rx="14" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>',
            '<rect x="451" y="90" width="24" height="52" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.5"/>',
            '<line x1="265" y1="116" x2="305" y2="116" stroke="#0284c7" stroke-width="2.5"/>',
            '<polygon points="305,111 314,116 305,121" fill="#0284c7"/>',
            '<line x1="482" y1="116" x2="520" y2="116" stroke="#0284c7" stroke-width="2.5"/>',
            '<polygon points="520,111 529,116 520,121" fill="#0284c7"/>',
            '<line x1="315" y1="186" x2="475" y2="186" stroke="#dc2626" stroke-width="1.5"/>',
            f'<text x="395" y="205" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="middle">D (Length) = {d} mm</text>'
        ])
    else:
        body = "".join([
            '<text x="140" y="48" font-family="monospace" font-size="11" font-weight="bold" fill="#334155" text-anchor="middle">FACE GRILLE (W x D)</text>',
            '<rect x="88" y="62" width="104" height="104" rx="6" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>',
            '<rect x="102" y="76" width="76" height="76" fill="#e2e8f0" stroke="#64748b" stroke-width="1" stroke-dasharray="3,2"/>',
            '<line x1="88" y1="186" x2="192" y2="186" stroke="#dc2626" stroke-width="1.5"/>',
            f'<text x="140" y="205" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="middle">W = {w} mm</text>',
            f'<text x="72" y="118" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="end">D={d}</text>',
            '<text x="395" y="48" font-family="monospace" font-size="11" font-weight="bold" fill="#334155" text-anchor="middle">RECESS / DEPTH PROFILE</text>',
            '<rect x="335" y="68" width="90" height="92" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>',
            '<rect x="425" y="56" width="14" height="116" fill="#cbd5e1" stroke="#0f172a" stroke-width="2"/>',
            '<rect x="305" y="96" width="30" height="36" fill="#e2e8f0" stroke="#0f172a" stroke-width="1.5"/>',
            '<line x1="335" y1="186" x2="439" y2="186" stroke="#dc2626" stroke-width="1.5"/>',
            f'<text x="387" y="205" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="middle">H (Recess) = {h} mm</text>'
        ])

    return f'<svg xmlns="http://w3.org" viewBox="0 0 560 260">{header}{body}{footer}</svg>'
