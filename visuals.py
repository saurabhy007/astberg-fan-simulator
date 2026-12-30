import streamlit.components.v1 as components

def render_svg(svg_str: str, height_px: int = 185):
    """Renders crisp inline SVG with smooth entrance & hover zoom transitions."""
    html_code = f"""
    <style>
      @keyframes popIn {{
        0% {{ opacity: 0; transform: scale(0.9) translateY(10px); }}
        100% {{ opacity: 1; transform: scale(1) translateY(0); }}
      }}
      .svg-stage {{
        display: flex;
        justify-content: center;
        align-items: center;
        width: 100%;
        height: 100%;
        background: #ffffff;
        border-radius: 10px;
        box-sizing: border-box;
        padding: 6px;
        animation: popIn 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
        transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.3s ease;
      }}
      .svg-stage:hover {{
        transform: scale(1.04) translateY(-2px);
        box-shadow: 0 10px 22px rgba(2, 132, 199, 0.22);
      }}
      .svg-stage svg {{
        max-width: 100%;
        max-height: 100%;
        height: auto;
      }}
    </style>
    <div class="svg-stage">
        {svg_str}
    </div>
    """
    components.html(html_code, height=height_px)

def get_fan_photo_cutout_svg(photo_type: str, brand: str = "KRUGER") -> str:
    """Returns a clean isolated product photo-style cutout SVG for each fan category."""
    badge_color = "#e11d48" if "KRUGER" in brand.upper() else "#0284c7"
    badge_txt = "KRUGER" if "KRUGER" in brand.upper() else "ASTBERG"

    if photo_type in ("cassette_grille", "cassette_led"):
        led_ring = (
            '<circle cx="100" cy="100" r="46" fill="none" stroke="#38bdf8" stroke-width="5" opacity="0.85"/>'
            if photo_type == "cassette_led"
            else ""
        )
        louvers = "".join(
            f'<line x1="48" y1="{y}" x2="152" y2="{y}" stroke="#94a3b8" stroke-width="3"/>'
            for y in range(54, 148, 10)
        )
        parts = [
            '<svg xmlns="http://w3.org" viewBox="0 0 200 200">',
            '<defs><filter id="sh" x="-10%" y="-10%" width="125%" height="125%">',
            '<feDropShadow dx="2" dy="5" stdDeviation="4" flood-opacity="0.22"/></filter>',
            '<linearGradient id="cbody" x1="0" y1="0" x2="1" y2="1">',
            '<stop offset="0%" stop-color="#ffffff"/><stop offset="100%" stop-color="#e2e8f0"/></linearGradient></defs>',
            '<path d="M55,35 L145,35 L155,65 L45,65 Z" fill="#cbd5e1" stroke="#94a3b8" stroke-width="1.5"/>',
            '<ellipse cx="158" cy="48" rx="12" ry="16" fill="#94a3b8" stroke="#64748b" stroke-width="1.5"/>',
            '<rect x="28" y="45" width="144" height="130" rx="10" fill="url(#cbody)" stroke="#cbd5e1" stroke-width="2" filter="url(#sh)"/>',
            '<rect x="42" y="50" width="116" height="105" rx="4" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>',
            louvers,
            led_ring,
            f'<rect x="82" y="160" width="36" height="10" rx="2" fill="{badge_color}"/>',
            f'<text x="100" y="167" font-family="Arial" font-size="6.5" font-weight="bold" fill="#fff" text-anchor="middle">{badge_txt}</text>',
            '</svg>'
        ]
        return "".join(parts)

    elif photo_type in ("inline_mixed", "inline_ec"):
        body_fill = "#1e293b" if photo_type == "inline_ec" else "#334155"
        accent = "#0ea5e9" if photo_type == "inline_ec" else "#64748b"
        parts = [
            '<svg xmlns="http://w3.org" viewBox="0 0 220 180">',
            '<defs><filter id="sh2" x="-10%" y="-10%" width="125%" height="125%">',
            '<feDropShadow dx="2" dy="5" stdDeviation="4" flood-opacity="0.25"/></filter></defs>',
            '<rect x="52" y="132" width="116" height="14" rx="3" fill="#475569"/>',
            '<rect x="18" y="62" width="32" height="56" rx="4" fill="#1e293b" stroke="#475569" stroke-width="1.5"/>',
            '<rect x="170" y="62" width="32" height="56" rx="4" fill="#1e293b" stroke="#475569" stroke-width="1.5"/>',
            f'<rect x="44" y="42" width="132" height="96" rx="28" fill="{body_fill}" stroke="{accent}" stroke-width="2.5" filter="url(#sh2)"/>',
            f'<rect x="58" y="42" width="10" height="96" fill="{accent}"/>',
            f'<rect x="152" y="42" width="10" height="96" fill="{accent}"/>',
            f'<rect x="86" y="24" width="48" height="22" rx="4" fill="#0f172a" stroke="{accent}" stroke-width="1.5"/>',
            f'<rect x="85" y="82" width="50" height="16" rx="3" fill="{badge_color}"/>',
            f'<text x="110" y="93" font-family="Arial" font-size="8" font-weight="bold" fill="#fff" text-anchor="middle">{badge_txt}</text>',
            '</svg>'
        ]
        return "".join(parts)

    elif photo_type == "circular_duct":
        parts = [
            '<svg xmlns="http://w3.org" viewBox="0 0 210 190">',
            '<defs><radialGradient id="steel" cx="40%" cy="35%" r="65%">',
            '<stop offset="0%" stop-color="#f8fafc"/><stop offset="55%" stop-color="#cbd5e1"/><stop offset="100%" stop-color="#64748b"/>',
            '</radialGradient><filter id="sh3" x="-10%" y="-10%" width="125%" height="125%">',
            '<feDropShadow dx="2" dy="5" stdDeviation="4" flood-opacity="0.25"/></filter></defs>',
            '<rect x="78" y="18" width="54" height="26" rx="3" fill="#94a3b8" stroke="#475569" stroke-width="1.5"/>',
            '<rect x="78" y="146" width="54" height="26" rx="3" fill="#94a3b8" stroke="#475569" stroke-width="1.5"/>',
            '<ellipse cx="105" cy="95" rx="76" ry="56" fill="url(#steel)" stroke="#475569" stroke-width="2" filter="url(#sh3)"/>',
            '<line x1="29" y1="95" x2="181" y2="95" stroke="#475569" stroke-width="2"/>',
            '<rect x="165" y="72" width="22" height="30" rx="3" fill="#1e293b"/>',
            f'<rect x="82" y="104" width="46" height="14" rx="2" fill="{badge_color}"/>',
            f'<text x="105" y="114" font-family="Arial" font-size="7.5" font-weight="bold" fill="#fff" text-anchor="middle">{badge_txt}</text>',
            '</svg>'
        ]
        return "".join(parts)

    elif photo_type == "cabinet_fan":
        parts = [
            '<svg xmlns="http://w3.org" viewBox="0 0 220 190">',
            '<defs><linearGradient id="galv" x1="0" y1="0" x2="1" y2="1">',
            '<stop offset="0%" stop-color="#f1f5f9"/><stop offset="60%" stop-color="#cbd5e1"/><stop offset="100%" stop-color="#94a3b8"/>',
            '</linearGradient><filter id="sh4" x="-10%" y="-10%" width="125%" height="125%">',
            '<feDropShadow dx="3" dy="5" stdDeviation="4" flood-opacity="0.25"/></filter></defs>',
            '<polygon points="35,45 125,25 185,48 185,148 125,168 35,145" fill="url(#galv)" stroke="#475569" stroke-width="2" filter="url(#sh4)"/>',
            '<line x1="125" y1="25" x2="125" y2="168" stroke="#475569" stroke-width="2"/>',
            '<line x1="35" y1="45" x2="125" y2="168" stroke="#94a3b8" stroke-width="1"/>',
            '<line x1="125" y1="25" x2="35" y2="145" stroke="#94a3b8" stroke-width="1"/>',
            '<rect x="136" y="64" width="38" height="62" rx="2" fill="#334155" stroke="#1e293b" stroke-width="2"/>',
            '<rect x="142" y="72" width="26" height="46" fill="#64748b"/>',
            f'<rect x="65" y="84" width="34" height="16" rx="2" fill="{badge_color}"/>',
            f'<text x="82" y="95" font-family="Arial" font-size="7" font-weight="bold" fill="#fff" text-anchor="middle">{badge_txt}</text>',
            '</svg>'
        ]
        return "".join(parts)

    else:
        louvers = "".join(
            f'<line x1="42" y1="{y}" x2="158" y2="{y}" stroke="#94a3b8" stroke-width="3.5"/>'
            for y in range(44, 156, 12)
        )
        parts = [
            '<svg xmlns="http://w3.org" viewBox="0 0 200 200">',
            '<defs><filter id="sh5" x="-10%" y="-10%" width="125%" height="125%">',
            '<feDropShadow dx="2" dy="4" stdDeviation="3.5" flood-opacity="0.2"/></filter></defs>',
            '<rect x="30" y="30" width="140" height="140" rx="12" fill="#ffffff" stroke="#cbd5e1" stroke-width="2.5" filter="url(#sh5)"/>',
            '<circle cx="100" cy="96" r="50" fill="#e2e8f0" stroke="#94a3b8" stroke-width="2"/>',
            '<circle cx="100" cy="96" r="16" fill="#cbd5e1"/>',
            louvers,
            f'<rect x="42" y="146" width="34" height="12" rx="2" fill="{badge_color}"/>',
            f'<text x="59" y="155" font-family="Arial" font-size="6.5" font-weight="bold" fill="#fff" text-anchor="middle">{badge_txt}</text>',
            '<rect x="144" y="148" width="10" height="10" rx="1" fill="#ef4444"/>',
            '</svg>'
        ]
        return "".join(parts)
def get_ga_drawing_cutout_svg(model_name: str, info: dict) -> str:
    """Generates a clean technical GA Orthographic Drawing Cutout with Width, Depth, Height & Cutout callouts."""
    w = info.get("dim_w", "-")
    d = info.get("dim_d", "-")
    h = info.get("dim_h", "-")
    cutout = info.get("cutout", info.get("duct", "-"))
    ga_type = info.get("ga_type", "cabinet_fan")

    header = "".join([
        '<rect x="0" y="0" width="560" height="250" rx="8" fill="#ffffff" stroke="#1e293b" stroke-width="2"/>',
        '<rect x="0" y="0" width="560" height="32" rx="6" fill="#0f172a"/>',
        f'<text x="14" y="21" font-family="monospace" font-size="13" font-weight="bold" fill="#ffffff">GA DRAWING CUTOUT — {model_name}</text>',
        '<text x="546" y="21" font-family="monospace" font-size="11" fill="#38bdf8" text-anchor="end">ALL DIMS IN MM</text>'
    ])

    footer = "".join([
        '<rect x="12" y="212" width="536" height="28" rx="4" fill="#f1f5f9" stroke="#cbd5e1" stroke-width="1"/>',
        f'<text x="22" y="230" font-family="monospace" font-size="11.5" font-weight="bold" fill="#0f172a">W: {w} mm  |  D: {d} mm  |  H: {h} mm  |  Cutout/Spigot: {cutout}</text>'
    ])

    if ga_type == "cabinet_fan":
        body = "".join([
            '<text x="135" y="50" font-family="monospace" font-size="11" font-weight="bold" fill="#334155" text-anchor="middle">FRONT VIEW (OUTLET)</text>',
            '<rect x="65" y="65" width="140" height="115" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>',
            '<rect x="95" y="88" width="80" height="65" fill="#e2e8f0" stroke="#0f172a" stroke-width="1.5"/>',
            f'<text x="135" y="124" font-family="monospace" font-size="9" fill="#0f172a" text-anchor="middle">{info.get("duct", "")}</text>',
            '<line x1="65" y1="192" x2="205" y2="192" stroke="#dc2626" stroke-width="1.5"/>',
            '<line x1="65" y1="184" x2="65" y2="198" stroke="#dc2626" stroke-width="1.5"/>',
            '<line x1="205" y1="184" x2="205" y2="198" stroke="#dc2626" stroke-width="1.5"/>',
            f'<text x="135" y="205" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="middle">W = {w} mm</text>',
            '<line x1="45" y1="65" x2="45" y2="180" stroke="#dc2626" stroke-width="1.5"/>',
            '<line x1="38" y1="65" x2="52" y2="65" stroke="#dc2626" stroke-width="1.5"/>',
            '<line x1="38" y1="180" x2="52" y2="180" stroke="#dc2626" stroke-width="1.5"/>',
            f'<text x="38" y="125" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="end">H={h}</text>',
            '<text x="395" y="50" font-family="monospace" font-size="11" font-weight="bold" fill="#334155" text-anchor="middle">SIDE VIEW (AIRFLOW)</text>',
            '<rect x="330" y="65" width="130" height="115" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>',
            '<rect x="315" y="82" width="15" height="80" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.5"/>',
            '<rect x="460" y="88" width="15" height="65" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.5"/>',
            '<line x1="265" y1="122" x2="305" y2="122" stroke="#0284c7" stroke-width="2.5"/>',
            '<polygon points="305,117 314,122 305,127" fill="#0284c7"/>',
            '<text x="285" y="112" font-family="monospace" font-size="9" font-weight="bold" fill="#0284c7" text-anchor="middle">AIR</text>',
            '<line x1="482" y1="122" x2="520" y2="122" stroke="#0284c7" stroke-width="2.5"/>',
            '<polygon points="520,117 529,122 520,127" fill="#0284c7"/>',
            '<line x1="330" y1="192" x2="460" y2="192" stroke="#dc2626" stroke-width="1.5"/>',
            '<line x1="330" y1="184" x2="330" y2="198" stroke="#dc2626" stroke-width="1.5"/>',
            '<line x1="460" y1="184" x2="460" y2="198" stroke="#dc2626" stroke-width="1.5"/>',
            f'<text x="395" y="205" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="middle">D = {d} mm</text>'
        ])
    elif ga_type in ("inline_mixed", "circular_duct"):
        body = "".join([
            '<text x="135" y="50" font-family="monospace" font-size="11" font-weight="bold" fill="#334155" text-anchor="middle">END VIEW (Ø / W x H)</text>',
            '<circle cx="135" cy="122" r="54" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>',
            '<circle cx="135" cy="122" r="32" fill="#e2e8f0" stroke="#0f172a" stroke-width="1.5" stroke-dasharray="4,2"/>',
            '<line x1="81" y1="192" x2="189" y2="192" stroke="#dc2626" stroke-width="1.5"/>',
            f'<text x="135" y="205" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="middle">W = {w} mm</text>',
            f'<text x="48" y="125" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="end">H={h}</text>',
            '<text x="395" y="50" font-family="monospace" font-size="11" font-weight="bold" fill="#334155" text-anchor="middle">INLINE PROFILE (DEPTH)</text>',
            '<rect x="315" y="96" width="24" height="52" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.5"/>',
            '<rect x="339" y="72" width="112" height="100" rx="14" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>',
            '<rect x="451" y="96" width="24" height="52" fill="#cbd5e1" stroke="#0f172a" stroke-width="1.5"/>',
            '<line x1="265" y1="122" x2="305" y2="122" stroke="#0284c7" stroke-width="2.5"/>',
            '<polygon points="305,117 314,122 305,127" fill="#0284c7"/>',
            '<line x1="482" y1="122" x2="520" y2="122" stroke="#0284c7" stroke-width="2.5"/>',
            '<polygon points="520,117 529,122 520,127" fill="#0284c7"/>',
            '<line x1="315" y1="192" x2="475" y2="192" stroke="#dc2626" stroke-width="1.5"/>',
            f'<text x="395" y="205" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="middle">D (Length) = {d} mm</text>'
        ])
    else:
        body = "".join([
            '<text x="135" y="50" font-family="monospace" font-size="11" font-weight="bold" fill="#334155" text-anchor="middle">FACE GRILLE (W x D)</text>',
            '<rect x="80" y="68" width="110" height="110" rx="6" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>',
            '<rect x="94" y="82" width="82" height="82" fill="#e2e8f0" stroke="#64748b" stroke-width="1" stroke-dasharray="3,2"/>',
            '<line x1="80" y1="192" x2="190" y2="192" stroke="#dc2626" stroke-width="1.5"/>',
            f'<text x="135" y="205" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="middle">W = {w} mm</text>',
            f'<text x="53" y="125" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="end">D={d}</text>',
            '<text x="395" y="50" font-family="monospace" font-size="11" font-weight="bold" fill="#334155" text-anchor="middle">RECESS / DEPTH PROFILE</text>',
            '<rect x="335" y="75" width="90" height="95" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>',
            '<rect x="425" y="62" width="14" height="120" fill="#cbd5e1" stroke="#0f172a" stroke-width="2"/>',
            '<rect x="305" y="102" width="30" height="36" fill="#e2e8f0" stroke="#0f172a" stroke-width="1.5"/>',
            '<line x1="335" y1="192" x2="439" y2="192" stroke="#dc2626" stroke-width="1.5"/>',
            f'<text x="387" y="205" font-family="monospace" font-size="11" font-weight="bold" fill="#dc2626" text-anchor="middle">H (Recess) = {h} mm</text>'
        ])

    return f'<svg xmlns="http://w3.org" viewBox="0 0 560 250">{header}{body}{footer}</svg>'
