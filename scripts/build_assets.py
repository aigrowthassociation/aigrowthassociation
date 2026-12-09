#!/usr/bin/env python3
"""
Builds dark and light 2x PNG panels for the AI Growth Association (AiGA) GitHub README
from verified facts in data/aiga.json using headless Google Chrome.
"""

import json
import math
import os
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "aiga.json"
ASSETS_DIR = ROOT / "assets"
LOGO_PATH = ASSETS_DIR / "aga-logo.png"

THEMES = {
    "dark": {
        "bg": "#0b0f1c",
        "bg2": "#131c36",
        "card": "rgba(255, 255, 255, 0.045)",
        "card_strong": "rgba(28, 36, 68, 0.72)",
        "border": "rgba(147, 197, 253, 0.22)",
        "border_gold": "rgba(236, 209, 50, 0.45)",
        "text": "#f1f5f9",
        "muted": "#94a3b8",
        "subtext": "#cbd5e1",
        "navy": "#1c2444",
        "blue": "#60a5fa",
        "blue_strong": "#2563eb",
        "teal": "#2dd4bf",
        "gold": "#ecd132",
        "chip_bg": "rgba(15, 23, 42, 0.75)",
        "divider": "rgba(148, 163, 184, 0.22)",
        "dot_bg": "rgba(147, 197, 253, 0.14)",
        "logo_filter": "none",
    },
    "light": {
        "bg": "#f8fafc",
        "bg2": "#eef2ff",
        "card": "rgba(255, 255, 255, 0.88)",
        "card_strong": "rgba(255, 255, 255, 0.96)",
        "border": "rgba(28, 36, 68, 0.14)",
        "border_gold": "rgba(180, 130, 10, 0.35)",
        "text": "#0f172a",
        "muted": "#475569",
        "subtext": "#334155",
        "navy": "#1c2444",
        "blue": "#2563eb",
        "blue_strong": "#1d4ed8",
        "teal": "#0d9488",
        "gold": "#b45309",
        "chip_bg": "rgba(241, 245, 249, 0.95)",
        "divider": "rgba(15, 23, 42, 0.12)",
        "dot_bg": "rgba(28, 36, 68, 0.10)",
        "logo_filter": "drop-shadow(0 1px 2px rgba(28,36,68,0.65))",
    },
}


def base_css(t: dict, w: int, h: int) -> str:
    return f"""
    @import url('https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap');
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: {w}px; height: {h}px; overflow: hidden;
      background: linear-gradient(145deg, {t['bg']} 0%, {t['bg2']} 100%);
      color: {t['text']};
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      -webkit-font-smoothing: antialiased;
    }}
    .wrap {{
      width: 100%; height: 100%; padding: 14px;
      background-image: radial-gradient({t['dot_bg']} 1px, transparent 1px);
      background-size: 16px 16px;
    }}
    .glass {{
      width: 100%; height: 100%;
      background: {t['card']};
      border: 1px solid {t['border']};
      border-radius: 14px;
      padding: 18px 20px;
      backdrop-filter: blur(12px);
      position: relative;
      overflow: hidden;
    }}
    .h-font {{ font-family: 'Inter Tight', 'Inter', sans-serif; }}
    .eyebrow {{
      font-size: 9px; font-weight: 700; letter-spacing: 0.12em;
      text-transform: uppercase; color: {t['blue']}; margin-bottom: 4px;
    }}
    .sec-title {{
      font-family: 'Inter Tight', 'Inter', sans-serif;
      font-size: 17px; font-weight: 800; letter-spacing: -0.02em; color: {t['text']};
    }}
    """


def render_html(html: str, out_path: Path, w: int, h: int) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html)
        tmp_html = f.name
    try:
        cmd = [
            "google-chrome",
            "--headless",
            "--no-sandbox",
            "--disable-gpu",
            "--hide-scrollbars",
            "--virtual-time-budget=1200",
            f"--window-size={w},{h}",
            "--force-device-scale-factor=2",
            f"--screenshot={out_path}",
            f"file://{tmp_html}",
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Optimize PNG slightly while keeping 2x crispness
        im = Image.open(out_path)
        im.save(out_path, "PNG", optimize=True)
    finally:
        os.unlink(tmp_html)


def build_hero(t: dict, theme_name: str, data: dict) -> str:
    w, h = 700, 230
    logo_uri = LOGO_PATH.resolve().as_uri()
    logo_box_bg = "transparent" if theme_name == "dark" else "#1c2444"
    logo_box_pad = "0" if theme_name == "dark" else "6px 12px"
    logo_box_rad = "0" if theme_name == "dark" else "8px"

    # Geometric 3x2 texture tiles using pure CSS (no SVG)
    hatch_tile = f"""
      <div style="width:62px;height:62px;border-radius:50%;
        background:repeating-linear-gradient(-45deg,{t['blue']} 0,{t['blue']} 2px,transparent 2px,transparent 6px);opacity:0.85;"></div>
    """
    dots_tile = f"""
      <div style="width:62px;height:62px;
        background-image:radial-gradient({t['blue']} 1.6px,transparent 1.6px);
        background-size:11px 11px;opacity:0.75;"></div>
    """
    rings_tile = f"""
      <div style="width:62px;height:62px;border-radius:50%;border:2px solid {t['subtext']};
        display:flex;align-items:center;justify-content:center;opacity:0.8;">
        <div style="width:36px;height:36px;border-radius:50%;border:2px solid {t['blue']};"></div>
      </div>
    """
    cobalt_tile = f"""
      <div style="width:62px;height:62px;border-radius:10px;background:{t['blue_strong']};
        display:flex;align-items:center;justify-content:center;">
        <div style="width:34px;height:34px;border-radius:5px;border:1.5px solid rgba(255,255,255,0.6);"></div>
      </div>
    """
    globe_tile = f"""
      <div style="width:62px;height:62px;border-radius:50%;
        background:repeating-linear-gradient(0deg,{t['teal']} 0,{t['teal']} 2px,transparent 2px,transparent 6px);opacity:0.85;"></div>
    """
    gold_tile = f"""
      <div style="width:62px;height:62px;border-radius:10px;border:1.5px solid {t['gold']};
        background-image:radial-gradient({t['gold']} 1.6px,transparent 1.6px);
        background-size:14px 14px;background-position:4px 4px;opacity:0.9;"></div>
    """

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .grid {{ display:flex; justify-content:space-between; align-items:center; height:100%; padding:4px 8px; }}
    .left {{ max-width: 410px; }}
    .logo-wrap {{ display:inline-block; background:{logo_box_bg}; padding:{logo_box_pad}; border-radius:{logo_box_rad}; margin-bottom:10px; }}
    .logo-wrap img {{ height:30px; display:block; }}
    .headline {{ font-family:'Inter Tight',sans-serif; font-size:29px; font-weight:800; line-height:1.08; letter-spacing:-0.025em; margin-bottom:10px; }}
    .c-blue {{ color:{t['blue']}; }}
    .sub {{ font-size:11px; line-height:1.45; color:{t['subtext']}; }}
    .tex {{ display:grid; grid-template-columns:repeat(3,62px); grid-gap:12px; }}
    </style></head><body><div class="wrap"><div class="glass"><div class="grid">
      <div class="left">
        <div class="logo-wrap"><img src="{logo_uri}" alt="AiGA"></div>
        <div class="headline"><span class="c-blue">Curated.</span><br>Global.<br><span class="c-blue">Executive-Led.</span></div>
        <div class="sub">{data['company']['tagline']} — 15 global summits &amp; 53+ VIP dinner cities.</div>
      </div>
      <div class="tex">{hatch_tile}{dots_tile}{rings_tile}{cobalt_tile}{globe_tile}{gold_tile}</div>
    </div></div></div></body></html>"""


def build_pill(t: dict, label: str, accent: bool = False, w: int = 112, h: int = 36) -> str:
    bg = t["blue_strong"] if accent else t["card"]
    fg = "#ffffff" if accent else t["text"]
    bd = t["blue_strong"] if accent else t["border"]
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@600;700&display=swap');
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    html,body {{ width:{w}px; height:{h}px; background:{t['bg']}; font-family:'Inter',sans-serif;
      display:flex; align-items:center; justify-content:center; }}
    .btn {{
      width:{w-4}px; height:{h-4}px; border-radius:9px;
      background:{bg}; border:1px solid {bd}; color:{fg};
      font-size:10.5px; font-weight:600; letter-spacing:0.01em;
      display:flex; align-items:center; justify-content:center;
    }}
    </style></head><body><div class="btn">{label}</div></body></html>"""


def build_metrics_streak(t: dict, data: dict) -> str:
    w, h = 700, 215
    m = data["metrics"]
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .top {{ display:grid; grid-template-columns:1fr 1px 1fr 1px 1fr; align-items:center; height:112px; }}
    .div {{ width:1px; height:76px; background:{t['divider']}; }}
    .col {{ text-align:center; padding:0 10px; }}
    .num {{ font-family:'Inter Tight',sans-serif; font-size:26px; font-weight:800; color:{t['text']}; letter-spacing:-0.02em; }}
    .lbl {{ font-size:11px; font-weight:600; color:{t['subtext']}; margin-top:4px; }}
    .sub {{ font-size:9.5px; color:{t['muted']}; margin-top:2px; }}
    .ring {{
      width:74px; height:74px; border-radius:50%; margin:0 auto;
      border:3.5px solid {t['gold']};
      box-shadow: 0 0 0 4px {t['card']};
      display:flex; flex-direction:column; align-items:center; justify-content:center;
    }}
    .ring-num {{ font-family:'Inter Tight',sans-serif; font-size:20px; font-weight:800; color:{t['gold']}; line-height:1; }}
    .ring-unit {{ font-size:8.5px; font-weight:700; color:{t['muted']}; text-transform:uppercase; letter-spacing:0.06em; margin-top:2px; }}
    .bottom {{
      margin-top:10px; padding-top:10px; border-top:1px solid {t['divider']};
      display:grid; grid-template-columns:repeat(4,1fr); text-align:center;
    }}
    .b-num {{ font-family:'Inter Tight',sans-serif; font-size:14px; font-weight:800; color:{t['blue']}; }}
    .b-lbl {{ font-size:9.5px; color:{t['muted']}; margin-top:1px; }}
    </style></head><body><div class="wrap"><div class="glass">
      <div class="top">
        <div class="col">
          <div class="num">{m['events_delivered']}</div>
          <div class="lbl">Events Delivered</div>
          <div class="sub">Summits, VIP Dinners &amp; Workshops</div>
        </div>
        <div class="div"></div>
        <div class="col">
          <div class="ring">
            <div class="ring-num">20</div>
            <div class="ring-unit">Years</div>
          </div>
          <div class="lbl" style="color:{t['gold']};margin-top:6px;">MGA → AiGA Track Record</div>
          <div class="sub">2006 – 2026</div>
        </div>
        <div class="div"></div>
        <div class="col">
          <div class="num">{m['meetings_facilitated']}</div>
          <div class="lbl">1:1 Meetings Facilitated</div>
          <div class="sub">Pre-Qualified Executive Intros</div>
        </div>
      </div>
      <div class="bottom">
        <div><div class="b-num">{m['executives_hosted']}</div><div class="b-lbl">Executives Hosted</div></div>
        <div><div class="b-num">{m['speakers_hosted']}</div><div class="b-lbl">Industry Speakers</div></div>
        <div><div class="b-num">{m['sponsors_history']}</div><div class="b-lbl">Historical Sponsors</div></div>
        <div><div class="b-num">{m['continents']} Continents</div><div class="b-lbl">Global Footprint</div></div>
      </div>
    </div></div></body></html>"""


def build_thesis(t: dict, data: dict) -> str:
    w, h = 700, 235
    cards_html = ""
    for item in data["thesis"]:
        cards_html += f"""
        <div class="tcard">
          <div class="eyebrow">{item['tag']}</div>
          <div class="ttitle">{item['title']}</div>
          <div class="tbody">{item['body']}</div>
        </div>"""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .hdr {{ display:flex; justify-content:space-between; align-items:baseline; margin-bottom:10px; }}
    .grid {{ display:grid; grid-template-columns:1fr 1fr; grid-gap:10px; }}
    .tcard {{
      background:{t['chip_bg']}; border:1px solid {t['border']};
      border-radius:10px; padding:11px 13px;
    }}
    .ttitle {{ font-family:'Inter Tight',sans-serif; font-size:13px; font-weight:700; margin-bottom:4px; color:{t['text']}; }}
    .tbody {{ font-size:10px; line-height:1.4; color:{t['subtext']}; }}
    </style></head><body><div class="wrap"><div class="glass">
      <div class="hdr">
        <div><div class="eyebrow">INVESTMENT &amp; COMPETITIVE THESIS</div><div class="sec-title">Structural Advantages</div></div>
        <div style="font-size:10px;color:{t['muted']};">4 Core Moats</div>
      </div>
      <div class="grid">{cards_html}</div>
    </div></div></body></html>"""


def build_audience(t: dict, data: dict) -> str:
    w, h = 700, 285
    sen = data["audience"]["seniority"]
    colors = [t["blue_strong"], t["blue"], t["teal"], t["gold"]]
    # Conic gradient stops
    stops = []
    acc = 0
    for idx, s in enumerate(sen):
        start = acc
        acc += s["pct"]
        stops.append(f"{colors[idx]} {start}% {acc}%")
    conic = ", ".join(stops)

    legend_html = ""
    for idx, s in enumerate(sen):
        legend_html += f"""
        <div class="leg-row">
          <span class="dot" style="background:{colors[idx]};"></span>
          <span class="leg-lbl">{s['label']}</span>
          <span class="leg-val">{s['pct']}%</span>
        </div>"""

    bars_html = ""
    bar_colors = [t["blue_strong"], t["blue"], t["teal"]]
    for idx, c in enumerate(data["audience"]["company_size"]):
        bars_html += f"""
        <div class="bar-item">
          <div class="bar-top"><span>{c['label']}</span><span style="font-weight:700;">{c['pct']}%</span></div>
          <div class="bar-track"><div class="bar-fill" style="width:{c['pct']}%;background:{bar_colors[idx]};"></div></div>
        </div>"""

    hl_html = ""
    for hl in data["audience"]["highlights_2026"]:
        hl_html += f"""
        <div class="hl">
          <div class="hl-city">{hl['city']}</div>
          <div class="hl-stat">{hl['stats']}</div>
        </div>"""

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .cols {{ display:grid; grid-template-columns:1.05fr 1fr; grid-gap:16px; margin-top:8px; }}
    .box {{ background:{t['chip_bg']}; border:1px solid {t['border']}; border-radius:10px; padding:12px; }}
    .box-t {{ font-size:10px; font-weight:700; color:{t['muted']}; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:8px; }}
    .donut-wrap {{ display:flex; align-items:center; gap:14px; }}
    .donut {{
      width:84px; height:84px; border-radius:50%; flex-shrink:0;
      background:conic-gradient({conic});
      display:flex; align-items:center; justify-content:center;
    }}
    .donut-hole {{
      width:48px; height:48px; border-radius:50%; background:{t['bg2']};
      display:flex; flex-direction:column; align-items:center; justify-content:center;
      font-family:'Inter Tight',sans-serif; font-size:12px; font-weight:800; color:{t['text']};
    }}
    .leg {{ flex:1; display:flex; flex-direction:column; gap:5px; }}
    .leg-row {{ display:flex; align-items:center; font-size:10px; }}
    .dot {{ width:7px; height:7px; border-radius:50%; margin-right:6px; flex-shrink:0; }}
    .leg-lbl {{ flex:1; color:{t['subtext']}; }}
    .leg-val {{ font-weight:700; color:{t['text']}; }}
    .bar-item {{ margin-bottom:8px; }}
    .bar-top {{ display:flex; justify-content:space-between; font-size:10px; color:{t['subtext']}; margin-bottom:3px; }}
    .bar-track {{ width:100%; height:7px; border-radius:4px; background:{t['divider']}; overflow:hidden; }}
    .bar-fill {{ height:100%; border-radius:4px; }}
    .hl-row {{ display:grid; grid-template-columns:repeat(4,1fr); grid-gap:8px; margin-top:10px; }}
    .hl {{ background:{t['chip_bg']}; border:1px solid {t['border']}; border-radius:8px; padding:7px 9px; }}
    .hl-city {{ font-family:'Inter Tight',sans-serif; font-size:11px; font-weight:700; color:{t['blue']}; }}
    .hl-stat {{ font-size:9px; color:{t['muted']}; margin-top:2px; line-height:1.3; }}
    </style></head><body><div class="wrap"><div class="glass">
      <div class="eyebrow">AUDIENCE TELEMETRY</div>
      <div class="sec-title">Seniority, Enterprise Mix &amp; 2026 Highlights</div>
      <div class="cols">
        <div class="box">
          <div class="box-t">Seniority Breakdown</div>
          <div class="donut-wrap">
            <div class="donut"><div class="donut-hole">62%<span style="font-size:7px;color:{t['muted']};font-weight:600;">VP+</span></div></div>
            <div class="leg">{legend_html}</div>
          </div>
        </div>
        <div class="box">
          <div class="box-t">Company Size Mix</div>
          {bars_html}
        </div>
      </div>
      <div class="hl-row">{hl_html}</div>
    </div></div></body></html>"""


def build_program_card(t: dict, prog: dict, w: int = 224, h: int = 120) -> str:
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .wrap {{ padding:5px; }}
    .glass {{ padding:12px 14px; border-radius:11px; display:flex; flex-direction:column; justify-content:space-between; }}
    .stat {{ font-size:9px; font-weight:700; color:{t['blue']}; text-transform:uppercase; letter-spacing:0.08em; }}
    .name {{ font-family:'Inter Tight',sans-serif; font-size:13.5px; font-weight:800; color:{t['text']}; margin-top:2px; }}
    .desc {{ font-size:9.5px; line-height:1.35; color:{t['subtext']}; margin-top:4px; }}
    .cta {{ font-size:9px; font-weight:700; color:{t['gold']}; margin-top:6px; }}
    </style></head><body><div class="wrap"><div class="glass">
      <div>
        <div class="stat">{prog['stat']}</div>
        <div class="name">{prog['name']}</div>
        <div class="desc">{prog['desc']}</div>
      </div>
      <div class="cta">Explore →</div>
    </div></div></body></html>"""


def build_sponsorship(t: dict, data: dict) -> str:
    w, h = 700, 260
    cards = ""
    for idx, s in enumerate(data["sponsorship_tiers"]):
        is_top = idx == 0
        bd = t["border_gold"] if is_top else t["border"]
        badge_c = t["gold"] if is_top else t["blue"]
        cards += f"""
        <div class="scard" style="border-color:{bd};">
          <div class="stier" style="color:{badge_c};">{s['tier']}</div>
          <div class="spass">{s['passes']}</div>
          <div class="sslot">{s['slot']}</div>
          <div class="sperk">{s['perks']}</div>
        </div>"""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .hdr {{ display:flex; justify-content:space-between; align-items:baseline; margin-bottom:10px; }}
    .grid {{ display:grid; grid-template-columns:repeat(3,1fr); grid-gap:9px; }}
    .scard {{ background:{t['chip_bg']}; border:1px solid {t['border']}; border-radius:10px; padding:10px 11px; }}
    .stier {{ font-family:'Inter Tight',sans-serif; font-size:13px; font-weight:800; }}
    .spass {{ font-size:9.5px; font-weight:700; color:{t['text']}; margin-top:2px; }}
    .sslot {{ font-size:9px; font-weight:600; color:{t['teal']}; margin-top:2px; }}
    .sperk {{ font-size:8.8px; line-height:1.35; color:{t['muted']}; margin-top:4px; }}
    </style></head><body><div class="wrap"><div class="glass">
      <div class="hdr">
        <div><div class="eyebrow">COMMERCIAL MODEL</div><div class="sec-title">Per-Event Sponsorship Ladder</div></div>
        <div style="font-size:9.5px;color:{t['muted']};">Custom rates via inquiry · Add-ons available</div>
      </div>
      <div class="grid">{cards}</div>
    </div></div></body></html>"""


def build_calendar(t: dict, data: dict) -> str:
    w, h = 700, 275
    region_colors = {
        "Europe": t["blue"],
        "North America": t["teal"],
        "Asia-Pacific": t["gold"],
        "Middle East": "#f472b6",
    }
    pins_html = ""
    reg_cards = ""
    for reg, cities in data["calendar_2027"].items():
        rc = region_colors[reg]
        city_list = ", ".join(f"{c['city']} ({c['date']})" for c in cities)
        reg_cards += f"""
        <div class="rcard">
          <div class="rtitle"><span class="rdot" style="background:{rc};"></span>{reg} ({len(cities)})</div>
          <div class="rlist">{city_list}</div>
        </div>"""
        for c in cities:
            # Equirectangular projection inside map box (630x120)
            px = ((c["lon"] + 180.0) / 360.0) * 100.0
            py = ((75.0 - c["lat"]) / 115.0) * 100.0
            px = max(4.0, min(95.0, px))
            py = max(8.0, min(90.0, py))
            pins_html += f"""
            <div class="pin" style="left:{px:.1f}%;top:{py:.1f}%;">
              <span class="pdot" style="background:{rc};box-shadow:0 0 0 3px {t['card']};"></span>
              <span class="plbl">{c['city']}</span>
            </div>"""

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .hdr {{ display:flex; justify-content:space-between; align-items:baseline; margin-bottom:8px; }}
    .map {{
      position:relative; width:100%; height:112px; border-radius:10px;
      background:{t['chip_bg']}; border:1px solid {t['border']};
      background-image:radial-gradient({t['dot_bg']} 1.2px, transparent 1.2px);
      background-size:12px 12px;
      margin-bottom:10px; overflow:hidden;
    }}
    .pin {{ position:absolute; transform:translate(-50%,-50%); display:flex; align-items:center; gap:3px; }}
    .pdot {{ width:7px; height:7px; border-radius:50%; flex-shrink:0; }}
    .plbl {{ font-size:7.8px; font-weight:700; color:{t['text']}; background:{t['bg']}; padding:1px 3px; border-radius:3px; white-space:nowrap; opacity:0.9; }}
    .rgrid {{ display:grid; grid-template-columns:1fr 1fr; grid-gap:8px; }}
    .rcard {{ background:{t['chip_bg']}; border:1px solid {t['border']}; border-radius:8px; padding:7px 10px; }}
    .rtitle {{ font-size:10px; font-weight:700; color:{t['text']}; display:flex; align-items:center; gap:5px; margin-bottom:2px; }}
    .rdot {{ width:7px; height:7px; border-radius:50%; display:inline-block; }}
    .rlist {{ font-size:8.7px; color:{t['muted']}; line-height:1.35; }}
    </style></head><body><div class="wrap"><div class="glass">
      <div class="hdr">
        <div><div class="eyebrow">2027 GLOBAL CALENDAR (TENTATIVE)</div><div class="sec-title">15 Cities Across 4 Regions</div></div>
        <div style="font-size:9.5px;color:{t['muted']};">Anchor-week co-located</div>
      </div>
      <div class="map">{pins_html}</div>
      <div class="rgrid">{reg_cards}</div>
    </div></div></body></html>"""


def build_ecosystem(t: dict, data: dict) -> str:
    w, h = 700, 225
    leaders = ""
    for l in data["leadership"]:
        leaders += f"""
        <div class="lcard">
          <div class="lname">{l['name']}</div>
          <div class="lrole">{l['role']}</div>
          <div class="lnote">{l['note']}</div>
        </div>"""
    chips = "".join(
        f'<span class="chip" style="border-color:{t["border_gold"]};color:{t["gold"]};">{s}</span>'
        for s in data["ecosystem"]["sponsors"]
    ) + "".join(
        f'<span class="chip">{b}</span>'
        for b in data["ecosystem"]["brands"][:14]
    )
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .lgrid {{ display:grid; grid-template-columns:repeat(3,1fr); grid-gap:9px; margin-top:8px; margin-bottom:10px; }}
    .lcard {{ background:{t['chip_bg']}; border:1px solid {t['border']}; border-radius:9px; padding:9px 11px; }}
    .lname {{ font-family:'Inter Tight',sans-serif; font-size:12px; font-weight:800; color:{t['text']}; }}
    .lrole {{ font-size:9px; font-weight:700; color:{t['blue']}; margin-top:1px; }}
    .lnote {{ font-size:8.5px; color:{t['muted']}; margin-top:2px; }}
    .chips {{ display:flex; flex-wrap:wrap; gap:5px; }}
    .chip {{
      font-size:8.8px; font-weight:600; color:{t['subtext']};
      background:{t['chip_bg']}; border:1px solid {t['border']};
      border-radius:6px; padding:3px 7px;
    }}
    </style></head><body><div class="wrap"><div class="glass">
      <div class="eyebrow">LEADERSHIP &amp; VERIFIED ECOSYSTEM</div>
      <div class="sec-title">Executive Team &amp; Participating Organizations</div>
      <div class="lgrid">{leaders}</div>
      <div class="chips">{chips}</div>
    </div></div></body></html>"""


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    nav_items = [
        ("nav_01_events.png", "Summits", False),
        ("nav_02_dinners.png", "VIP Dinners", False),
        ("nav_03_workshops.png", "Workshops", False),
        ("nav_04_sponsor.png", "Sponsorship", False),
        ("nav_05_insights.png", "Insights", False),
        ("nav_06_portal.png", "Member Portal", True),
    ]
    footer_items = [
        ("footer_01_site.png", "Website", True),
        ("footer_02_linkedin.png", "LinkedIn", False),
        ("footer_03_x.png", "X / Twitter", False),
        ("footer_04_ig.png", "Instagram", False),
        ("footer_05_email.png", "Email AiGA", False),
    ]

    for theme_name, t in THEMES.items():
        out = ASSETS_DIR / theme_name
        print(f"Rendering {theme_name} theme assets...")
        render_html(build_hero(t, theme_name, data), out / "hero.png", 700, 230)
        for fname, label, accent in nav_items:
            render_html(build_pill(t, label, accent, 112, 36), out / fname, 112, 36)
        render_html(build_metrics_streak(t, data), out / "metrics_streak.png", 700, 195)
        render_html(build_thesis(t, data), out / "thesis.png", 700, 235)
        render_html(build_audience(t, data), out / "audience.png", 700, 255)
        for idx, prog in enumerate(data["programs"], start=1):
            render_html(build_program_card(t, prog, 224, 120), out / f"prog_0{idx}.png", 224, 120)
        render_html(build_sponsorship(t, data), out / "sponsorship.png", 700, 260)
        render_html(build_calendar(t, data), out / "calendar_2027.png", 700, 275)
        render_html(build_ecosystem(t, data), out / "ecosystem.png", 700, 225)
        for fname, label, accent in footer_items:
            render_html(build_pill(t, label, accent, 132, 36), out / fname, 132, 36)

    print("All dark and light 2x PNG assets generated successfully.")


if __name__ == "__main__":
    main()
