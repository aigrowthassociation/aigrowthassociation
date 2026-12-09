#!/usr/bin/env python3
"""
Builds high-craft dark and light 2x PNG panels for the AI Growth Association (AiGA)
GitHub profile README using the official AiGA brand palette (Ivory, Gold, Peacock Blue)
and editorial typography (Playfair Display + Inter Tight + Inter).
"""

import json
import os
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "aiga.json"
ASSETS_DIR = ROOT / "assets"
LOGO_PATH = ASSETS_DIR / "aga-logo.png"

THEMES = {
    "dark": {
        "bg": "#061D22",
        "bg_deep": "#041216",
        "surface": "#0D2C33",
        "surface_2": "#0A4A55",
        "border": "rgba(179, 205, 209, 0.20)",
        "border_gold": "rgba(215, 183, 124, 0.50)",
        "text": "#EFECE3",
        "subtext": "#B3CDD1",
        "muted": "#7FA1A8",
        "gold": "#D7B77C",
        "gold_bright": "#F5C518",
        "peacock": "#1593AB",
        "pill_bg": "#EFECE3",
        "pill_fg": "#061D22",
        "chip_bg": "rgba(6, 29, 34, 0.72)",
        "divider": "rgba(179, 205, 209, 0.18)",
        "dot": "rgba(179, 205, 209, 0.12)",
    },
    "light": {
        "bg": "#EFECE3",
        "bg_deep": "#E7E2D5",
        "surface": "#F7F5EE",
        "surface_2": "#FFFFFF",
        "border": "#D9D4C5",
        "border_gold": "rgba(185, 146, 79, 0.55)",
        "text": "#111110",
        "subtext": "#4A5254",
        "muted": "#7A8386",
        "gold": "#8C6A2E",
        "gold_bright": "#B9924F",
        "peacock": "#0A4A55",
        "pill_bg": "#0A4A55",
        "pill_fg": "#EFECE3",
        "chip_bg": "#FFFFFF",
        "divider": "#D9D4C5",
        "dot": "rgba(10, 74, 85, 0.10)",
    },
}

LOCAL_FONTS_CSS = Path("/tmp/aiga_fonts/fonts.css")
FONTS_IMPORT = (
    LOCAL_FONTS_CSS.read_text(encoding="utf-8")
    if LOCAL_FONTS_CSS.exists()
    else "@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,600;1,400&family=Inter+Tight:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap');"
)


def base_css(t: dict, w: int, h: int) -> str:
    return f"""
    {FONTS_IMPORT}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: {w}px; height: {h}px; overflow: hidden;
      background: {t['bg']};
      color: {t['text']};
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
      -webkit-font-smoothing: antialiased;
    }}
    .frame {{
      width: 100%; height: 100%; padding: 18px;
      background: radial-gradient(circle at 85% 15%, rgba(21,147,171,0.12), transparent 55%),
                  linear-gradient(180deg, {t['bg']} 0%, {t['bg_deep']} 100%);
    }}
    .card {{
      width: 100%; height: 100%;
      background: {t['surface']};
      border: 1px solid {t['border']};
      border-radius: 20px;
      padding: 28px 34px;
      position: relative;
      overflow: hidden;
    }}
    .eyebrow {{
      font-family: 'Inter', sans-serif;
      font-size: 11px; font-weight: 700; letter-spacing: 0.16em;
      text-transform: uppercase; color: {t['gold']};
      margin-bottom: 6px;
    }}
    .title {{
      font-family: 'Playfair Display', Georgia, serif;
      font-size: 28px; font-weight: 500; letter-spacing: -0.015em;
      color: {t['text']}; line-height: 1.15;
    }}
    .tight {{ font-family: 'Inter Tight', 'Inter', sans-serif; }}
    """


def render_html(args: tuple) -> None:
    html, out_path, w, h = args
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
            "--virtual-time-budget=300",
            f"--window-size={w},{h}",
            "--force-device-scale-factor=2",
            f"--screenshot={out_path}",
            f"file://{tmp_html}",
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        im = Image.open(out_path)
        im.save(out_path, "PNG", optimize=True)
    finally:
        os.unlink(tmp_html)


def build_hero(t: dict, theme_name: str, data: dict) -> str:
    w, h = 960, 340
    logo_uri = LOGO_PATH.resolve().as_uri()
    # Hero uses deep obsidian-peacock band in dark mode, and deep peacock #0A4A55 editorial card in light mode (matching aiga-web-main-visiters.vercel.app)
    hero_bg = "#04080A" if theme_name == "dark" else "#0A4A55"
    hero_border = "rgba(215, 183, 124, 0.35)" if theme_name == "dark" else "#2B717D"
    cities = " · ".join(["Davos", "London", "Silicon Valley", "Austin", "Singapore", "Stockholm", "Berlin", "Paris", "Tokyo", "Riyadh", "Bengaluru", "Dubai", "New York"])

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .hero {{
      width:100%; height:100%; border-radius:22px;
      background: radial-gradient(circle at 82% 28%, rgba(21,147,171,0.22), transparent 52%),
                  radial-gradient(circle at 18% 85%, rgba(185,146,79,0.14), transparent 45%),
                  {hero_bg};
      border: 1px solid {hero_border};
      padding: 30px 42px 24px 42px;
      display:flex; flex-direction:column; justify-content:space-between;
      position:relative; overflow:hidden;
    }}
    .top {{ display:flex; justify-content:space-between; align-items:center; }}
    .logo img {{ height:38px; display:block; }}
    .est {{
      font-size:11px; font-weight:600; letter-spacing:0.14em; text-transform:uppercase;
      color:#D7B77C; padding:7px 14px; border-radius:999px;
      border:1px solid rgba(215,183,124,0.35); background:rgba(255,255,255,0.03);
    }}
    .mid {{ display:flex; justify-content:space-between; align-items:center; gap:28px; }}
    .copy {{ max-width:560px; }}
    .h1 {{
      font-family:'Inter Tight',sans-serif; font-size:44px; font-weight:700;
      line-height:1.05; letter-spacing:-0.03em; color:#FFFFFF;
    }}
    .h1 .gold {{ color:#F5C518; }}
    .sub {{
      margin-top:12px; font-size:14px; line-height:1.5; color:#B3CDD1; font-weight:400;
    }}
    .ctas {{ margin-top:16px; display:flex; gap:10px; align-items:center; }}
    .btn-primary {{
      background:#FFFFFF; color:#061D22; font-size:12px; font-weight:700;
      padding:9px 18px; border-radius:999px; display:inline-flex; align-items:center; gap:8px;
    }}
    .btn-ghost {{
      background:rgba(255,255,255,0.06); color:#EFECE3; font-size:12px; font-weight:600;
      padding:9px 18px; border-radius:999px; border:1px solid rgba(239,236,227,0.28);
    }}
    .tex {{ display:grid; grid-template-columns:repeat(3,64px); grid-gap:12px; opacity:0.92; }}
    .t-hatch {{ width:64px;height:64px;border-radius:50%;background:repeating-linear-gradient(-45deg,#1593AB 0,#1593AB 2px,transparent 2px,transparent 7px); }}
    .t-dots {{ width:64px;height:64px;background-image:radial-gradient(#D7B77C 1.8px,transparent 1.8px);background-size:12px 12px; }}
    .t-ring {{ width:64px;height:64px;border-radius:50%;border:1.5px solid rgba(239,236,227,0.65);display:flex;align-items:center;justify-content:center; }}
    .t-ring > div {{ width:36px;height:36px;border-radius:50%;border:1.5px solid #D7B77C; }}
    .t-solid {{ width:64px;height:64px;border-radius:14px;background:#0A4A55;border:1px solid #2B717D;display:flex;align-items:center;justify-content:center; }}
    .t-solid > div {{ width:30px;height:30px;border-radius:7px;border:1.5px solid #D7B77C; }}
    .t-globe {{ width:64px;height:64px;border-radius:50%;background:repeating-linear-gradient(0deg,#D7B77C 0,#D7B77C 2px,transparent 2px,transparent 7px); }}
    .t-sq {{ width:64px;height:64px;border-radius:14px;border:1.5px solid rgba(21,147,171,0.75);background-image:radial-gradient(#B3CDD1 1.5px,transparent 1.5px);background-size:14px 14px;background-position:5px 5px; }}
    .marquee {{
      border-top:1px solid rgba(179,205,209,0.16); padding-top:11px;
      display:flex; justify-content:space-between; align-items:center;
    }}
    .m-lbl {{ font-size:9.5px; font-weight:700; letter-spacing:0.15em; color:#D7B77C; text-transform:uppercase; white-space:nowrap; margin-right:16px; }}
    .m-cities {{ font-size:11px; color:rgba(239,236,227,0.78); letter-spacing:0.02em; white-space:nowrap; overflow:hidden; }}
    </style></head><body><div class="frame"><div class="hero">
      <div class="top">
        <div class="logo"><img src="{logo_uri}" alt="AiGA"></div>
        <div class="est">Est. 2006 (MGA) &nbsp;→&nbsp; 2026 (AiGA)</div>
      </div>
      <div class="mid">
        <div class="copy">
          <div class="h1">The AI Industry Association<br>for <span class="gold">Global Leaders</span></div>
          <div class="sub">Summits · VIP Dinners · Workshops · Meeting Accelerator — curated rooms for enterprise builders and institutional investors.</div>
          <div class="ctas">
            <span class="btn-primary">Explore 2027 Events →</span>
            <span class="btn-ghost">Partner with Us</span>
          </div>
        </div>
        <div class="tex">
          <div class="t-hatch"></div><div class="t-dots"></div><div class="t-ring"><div></div></div>
          <div class="t-solid"><div></div></div><div class="t-globe"></div><div class="t-sq"></div>
        </div>
      </div>
      <div class="marquee">
        <div class="m-lbl">2027 Summit Cities</div>
        <div class="m-cities">{cities}</div>
      </div>
    </div></div></body></html>"""


def build_pill(t: dict, label: str, primary: bool = False, w: int = 152, h: int = 44) -> str:
    bg = t["pill_bg"] if primary else t["surface"]
    fg = t["pill_fg"] if primary else t["text"]
    bd = t["pill_bg"] if primary else t["border"]
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {FONTS_IMPORT}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    html,body {{ width:{w}px; height:{h}px; background:{t['bg']}; font-family:'Inter',sans-serif;
      display:flex; align-items:center; justify-content:center; }}
    .btn {{
      width:{w-6}px; height:{h-6}px; border-radius:999px;
      background:{bg}; border:1px solid {bd}; color:{fg};
      font-size:12.5px; font-weight:600; letter-spacing:0.01em;
      display:flex; align-items:center; justify-content:center;
    }}
    </style></head><body><div class="btn">{label}</div></body></html>"""


def build_metrics_streak(t: dict, data: dict) -> str:
    w, h = 960, 295
    m = data["metrics"]
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .top {{ display:grid; grid-template-columns:1fr 1px 1.1fr 1px 1fr; align-items:center; height:142px; }}
    .div {{ width:1px; height:96px; background:{t['divider']}; }}
    .col {{ text-align:center; padding:0 16px; }}
    .num {{ font-family:'Inter Tight',sans-serif; font-size:40px; font-weight:800; color:{t['text']}; letter-spacing:-0.03em; line-height:1; }}
    .lbl {{ font-size:13.5px; font-weight:600; color:{t['subtext']}; margin-top:8px; }}
    .sub {{ font-size:11.5px; color:{t['muted']}; margin-top:3px; }}
    .ring {{
      width:92px; height:92px; border-radius:50%; margin:0 auto;
      border:4px solid {t['gold_bright']};
      box-shadow: 0 0 0 6px {t['chip_bg']};
      display:flex; flex-direction:column; align-items:center; justify-content:center;
    }}
    .ring-num {{ font-family:'Inter Tight',sans-serif; font-size:28px; font-weight:800; color:{t['gold']}; line-height:1; }}
    .ring-unit {{ font-size:9.5px; font-weight:700; color:{t['muted']}; text-transform:uppercase; letter-spacing:0.12em; margin-top:3px; }}
    .bottom {{
      margin-top:12px; padding-top:14px; border-top:1px solid {t['divider']};
      display:grid; grid-template-columns:repeat(4,1fr); text-align:center;
    }}
    .b-num {{ font-family:'Inter Tight',sans-serif; font-size:20px; font-weight:800; color:{t['gold']}; }}
    .b-lbl {{ font-size:11.5px; color:{t['muted']}; margin-top:2px; }}
    </style></head><body><div class="frame"><div class="card">
      <div class="top">
        <div class="col">
          <div class="num">{m['events_delivered']}</div>
          <div class="lbl">Events Delivered</div>
          <div class="sub">Global Summits, Dinners &amp; Workshops</div>
        </div>
        <div class="div"></div>
        <div class="col">
          <div class="ring">
            <div class="ring-num">20</div>
            <div class="ring-unit">Years</div>
          </div>
          <div class="lbl" style="color:{t['gold']};margin-top:8px;">MGA → AiGA Track Record</div>
          <div class="sub">2006 – 2026</div>
        </div>
        <div class="div"></div>
        <div class="col">
          <div class="num">{m['meetings_facilitated']}</div>
          <div class="lbl">1:1 Meetings Facilitated</div>
          <div class="sub">Pre-Qualified Executive Introductions</div>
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
    w, h = 960, 360
    cards_html = ""
    for idx, item in enumerate(data["thesis"], start=1):
        cards_html += f"""
        <div class="tcard">
          <div class="t-top"><span class="t-num">0{idx}</span><span class="eyebrow" style="margin:0;">{item['tag']}</span></div>
          <div class="ttitle">{item['title']}</div>
          <div class="tbody">{item['body']}</div>
        </div>"""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .hdr {{ display:flex; justify-content:space-between; align-items:flex-end; margin-bottom:18px; }}
    .grid {{ display:grid; grid-template-columns:1fr 1fr; grid-gap:14px; }}
    .tcard {{
      background:{t['chip_bg']}; border:1px solid {t['border']};
      border-radius:14px; padding:16px 20px;
    }}
    .t-top {{ display:flex; align-items:center; gap:10px; margin-bottom:6px; }}
    .t-num {{ font-family:'Playfair Display',serif; font-size:13px; color:{t['peacock']}; font-weight:600; }}
    .ttitle {{ font-family:'Inter Tight',sans-serif; font-size:17px; font-weight:700; margin-bottom:5px; color:{t['text']}; }}
    .tbody {{ font-size:12.5px; line-height:1.45; color:{t['subtext']}; }}
    </style></head><body><div class="frame"><div class="card">
      <div class="hdr">
        <div><div class="eyebrow">Investment &amp; Competitive Thesis</div><div class="title">Four Structural Advantages</div></div>
        <div style="font-size:12px;color:{t['muted']};">Institutional Moat</div>
      </div>
      <div class="grid">{cards_html}</div>
    </div></div></body></html>"""


def build_audience(t: dict, data: dict) -> str:
    w, h = 960, 420
    sen = data["audience"]["seniority"]
    colors = [t["gold_bright"], t["peacock"], t["gold"], t["muted"]]
    stops, acc = [], 0
    for idx, s in enumerate(sen):
        start = acc
        acc += s["pct"]
        stops.append(f"{colors[idx]} {start}% {acc}%")
    conic = ", ".join(stops)

    legend_html = "".join(f"""
        <div class="leg-row">
          <span class="dot" style="background:{colors[idx]};"></span>
          <span class="leg-lbl">{s['label']}</span>
          <span class="leg-val">{s['pct']}%</span>
        </div>""" for idx, s in enumerate(sen))

    bar_colors = [t["gold_bright"], t["peacock"], t["gold"]]
    bars_html = "".join(f"""
        <div class="bar-item">
          <div class="bar-top"><span>{c['label']}</span><span style="font-weight:700;color:{t['text']};">{c['pct']}%</span></div>
          <div class="bar-track"><div class="bar-fill" style="width:{c['pct']}%;background:{bar_colors[idx]};"></div></div>
        </div>""" for idx, c in enumerate(data["audience"]["company_size"]))

    hl_html = "".join(f"""
        <div class="hl">
          <div class="hl-city">{hl['city']}</div>
          <div class="hl-stat">{hl['stats']}</div>
        </div>""" for hl in data["audience"]["highlights_2026"])

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .cols {{ display:grid; grid-template-columns:1.08fr 1fr; grid-gap:18px; margin-top:14px; }}
    .box {{ background:{t['chip_bg']}; border:1px solid {t['border']}; border-radius:14px; padding:16px 20px; }}
    .box-t {{ font-size:10.5px; font-weight:700; color:{t['gold']}; text-transform:uppercase; letter-spacing:0.12em; margin-bottom:12px; }}
    .donut-wrap {{ display:flex; align-items:center; gap:22px; }}
    .donut {{
      width:106px; height:106px; border-radius:50%; flex-shrink:0;
      background:conic-gradient({conic});
      display:flex; align-items:center; justify-content:center;
    }}
    .donut-hole {{
      width:64px; height:64px; border-radius:50%; background:{t['surface']};
      display:flex; flex-direction:column; align-items:center; justify-content:center;
      font-family:'Inter Tight',sans-serif; font-size:16px; font-weight:800; color:{t['text']};
    }}
    .leg {{ flex:1; display:flex; flex-direction:column; gap:7px; }}
    .leg-row {{ display:flex; align-items:center; font-size:12.5px; }}
    .dot {{ width:9px; height:9px; border-radius:50%; margin-right:9px; flex-shrink:0; }}
    .leg-lbl {{ flex:1; color:{t['subtext']}; }}
    .leg-val {{ font-weight:700; color:{t['text']}; }}
    .bar-item {{ margin-bottom:13px; }}
    .bar-top {{ display:flex; justify-content:space-between; font-size:12.5px; color:{t['subtext']}; margin-bottom:5px; }}
    .bar-track {{ width:100%; height:9px; border-radius:999px; background:{t['divider']}; overflow:hidden; }}
    .bar-fill {{ height:100%; border-radius:999px; }}
    .hl-row {{ display:grid; grid-template-columns:repeat(4,1fr); grid-gap:12px; margin-top:14px; }}
    .hl {{ background:{t['chip_bg']}; border:1px solid {t['border']}; border-radius:12px; padding:10px 14px; }}
    .hl-city {{ font-family:'Inter Tight',sans-serif; font-size:13.5px; font-weight:700; color:{t['gold']}; }}
    .hl-stat {{ font-size:11px; color:{t['subtext']}; margin-top:3px; line-height:1.35; }}
    </style></head><body><div class="frame"><div class="card">
      <div class="eyebrow">Audience Telemetry</div>
      <div class="title">Seniority, Enterprise Footprint &amp; 2026 Flagships</div>
      <div class="cols">
        <div class="box">
          <div class="box-t">Seniority Breakdown</div>
          <div class="donut-wrap">
            <div class="donut"><div class="donut-hole">62%<span style="font-size:9px;color:{t['muted']};font-weight:600;">VP+</span></div></div>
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


def build_program_card(t: dict, prog: dict, w: int = 310, h: int = 160) -> str:
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .frame {{ padding:7px; }}
    .card {{ padding:18px 20px; border-radius:16px; display:flex; flex-direction:column; justify-content:space-between; }}
    .stat {{ font-size:10px; font-weight:700; color:{t['gold']}; text-transform:uppercase; letter-spacing:0.12em; }}
    .name {{ font-family:'Playfair Display',serif; font-size:19px; font-weight:600; color:{t['text']}; margin-top:4px; }}
    .desc {{ font-size:11.5px; line-height:1.42; color:{t['subtext']}; margin-top:6px; }}
    .cta {{ font-size:11px; font-weight:700; color:{t['peacock']}; margin-top:8px; }}
    </style></head><body><div class="frame"><div class="card">
      <div>
        <div class="stat">{prog['stat']}</div>
        <div class="name">{prog['name']}</div>
        <div class="desc">{prog['desc']}</div>
      </div>
      <div class="cta">Explore Program →</div>
    </div></div></body></html>"""


def build_sponsorship(t: dict, data: dict) -> str:
    w, h = 960, 395
    cards = ""
    for idx, s in enumerate(data["sponsorship_tiers"]):
        is_top = idx == 0
        bd = t["border_gold"] if is_top else t["border"]
        tier_c = t["gold_bright"] if is_top else t["gold"]
        cards += f"""
        <div class="scard" style="border-color:{bd};">
          <div class="s-hdr">
            <div class="stier" style="color:{tier_c};">{s['tier']}</div>
            <div class="spass">{s['passes']}</div>
          </div>
          <div class="sslot">{s['slot']}</div>
          <div class="sperk">{s['perks']}</div>
        </div>"""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .hdr {{ display:flex; justify-content:space-between; align-items:flex-end; margin-bottom:16px; }}
    .grid {{ display:grid; grid-template-columns:repeat(3,1fr); grid-gap:12px; }}
    .scard {{ background:{t['chip_bg']}; border:1px solid {t['border']}; border-radius:14px; padding:15px 17px; }}
    .s-hdr {{ display:flex; justify-content:space-between; align-items:baseline; }}
    .stier {{ font-family:'Playfair Display',serif; font-size:18px; font-weight:600; }}
    .spass {{ font-size:11px; font-weight:700; color:{t['text']}; }}
    .sslot {{ font-size:11.5px; font-weight:600; color:{t['peacock']}; margin-top:4px; }}
    .sperk {{ font-size:11px; line-height:1.42; color:{t['subtext']}; margin-top:6px; }}
    </style></head><body><div class="frame"><div class="card">
      <div class="hdr">
        <div><div class="eyebrow">Commercial Architecture</div><div class="title">Per-Event Sponsorship Tiers</div></div>
        <div style="font-size:12px;color:{t['muted']};">Custom inquiry-based packages · Event add-ons available</div>
      </div>
      <div class="grid">{cards}</div>
    </div></div></body></html>"""


def build_calendar(t: dict, data: dict) -> str:
    w, h = 960, 450
    region_colors = {
        "Europe": t["gold_bright"],
        "North America": t["peacock"],
        "Asia-Pacific": t["gold"],
        "Middle East": t["subtext"],
    }
    reg_cards = ""
    for reg, cities in data["calendar_2027"].items():
        rc = region_colors[reg]
        rows = "".join(
            f'<div class="crow"><span class="cname">{c["city"]}</span><span class="cdate">{c["date"]} · {c["anchor"]}</span></div>'
            for c in cities
        )
        reg_cards += f"""
        <div class="rcard">
          <div class="rtitle"><span class="rdot" style="background:{rc};"></span>{reg} <span class="rcnt">({len(cities)})</span></div>
          {rows}
        </div>"""

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .hdr {{ display:flex; justify-content:space-between; align-items:flex-end; margin-bottom:16px; }}
    .rgrid {{ display:grid; grid-template-columns:1fr 1fr; grid-gap:12px; }}
    .rcard {{ background:{t['chip_bg']}; border:1px solid {t['border']}; border-radius:14px; padding:13px 16px; }}
    .rtitle {{ font-family:'Inter Tight',sans-serif; font-size:13.5px; font-weight:700; color:{t['text']}; display:flex; align-items:center; gap:7px; margin-bottom:7px; }}
    .rcnt {{ color:{t['muted']}; font-weight:500; }}
    .rdot {{ width:8px; height:8px; border-radius:50%; display:inline-block; }}
    .crow {{ display:flex; justify-content:space-between; font-size:11.2px; padding:2.5px 0; border-top:1px solid {t['divider']}; }}
    .cname {{ font-weight:600; color:{t['text']}; }}
    .cdate {{ color:{t['muted']}; }}
    </style></head><body><div class="frame"><div class="card">
      <div class="hdr">
        <div><div class="eyebrow">2027 Global Calendar (Tentative)</div><div class="title">15 Cities Across 4 Regions</div></div>
        <div style="font-size:12px;color:{t['muted']};">Co-located with major global anchor weeks</div>
      </div>
      <div class="rgrid">{reg_cards}</div>
    </div></div></body></html>"""


def build_ecosystem(t: dict, data: dict) -> str:
    w, h = 960, 345
    leaders = "".join(f"""
        <div class="lcard">
          <div class="lname">{l['name']}</div>
          <div class="lrole">{l['role']}</div>
          <div class="lnote">{l['note']}</div>
        </div>""" for l in data["leadership"])

    chips = "".join(
        f'<span class="chip" style="border-color:{t["border_gold"]};color:{t["gold"]};">{s}</span>'
        for s in data["ecosystem"]["sponsors"]
    ) + "".join(
        f'<span class="chip">{b}</span>'
        for b in data["ecosystem"]["brands"][:16]
    )
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    {base_css(t, w, h)}
    .lgrid {{ display:grid; grid-template-columns:repeat(3,1fr); grid-gap:12px; margin-top:14px; margin-bottom:14px; }}
    .lcard {{ background:{t['chip_bg']}; border:1px solid {t['border']}; border-radius:14px; padding:13px 16px; }}
    .lname {{ font-family:'Playfair Display',serif; font-size:16px; font-weight:600; color:{t['text']}; }}
    .lrole {{ font-size:11px; font-weight:700; color:{t['gold']}; margin-top:2px; text-transform:uppercase; letter-spacing:0.06em; }}
    .lnote {{ font-size:11px; color:{t['subtext']}; margin-top:4px; }}
    .chips {{ display:flex; flex-wrap:wrap; gap:7px; }}
    .chip {{
      font-size:11px; font-weight:600; color:{t['subtext']};
      background:{t['chip_bg']}; border:1px solid {t['border']};
      border-radius:999px; padding:5px 12px;
    }}
    </style></head><body><div class="frame"><div class="card">
      <div class="eyebrow">Leadership &amp; Verified Ecosystem</div>
      <div class="title">Executive Team &amp; Participating Brands</div>
      <div class="lgrid">{leaders}</div>
      <div class="chips">{chips}</div>
    </div></div></body></html>"""


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    nav_items = [
        ("nav_01_events.png", "Events", False),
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

    jobs = []
    for theme_name, t in THEMES.items():
        out = ASSETS_DIR / theme_name
        jobs.append((build_hero(t, theme_name, data), out / "hero.png", 960, 340))
        for fname, label, primary in nav_items:
            jobs.append((build_pill(t, label, primary, 152, 44), out / fname, 152, 44))
        jobs.append((build_metrics_streak(t, data), out / "metrics_streak.png", 960, 295))
        jobs.append((build_thesis(t, data), out / "thesis.png", 960, 360))
        jobs.append((build_audience(t, data), out / "audience.png", 960, 420))
        for idx, prog in enumerate(data["programs"], start=1):
            jobs.append((build_program_card(t, prog, 310, 160), out / f"prog_0{idx}.png", 310, 160))
        jobs.append((build_sponsorship(t, data), out / "sponsorship.png", 960, 395))
        jobs.append((build_calendar(t, data), out / "calendar_2027.png", 960, 450))
        jobs.append((build_ecosystem(t, data), out / "ecosystem.png", 960, 345))
        for fname, label, primary in footer_items:
            jobs.append((build_pill(t, label, primary, 178, 44), out / fname, 178, 44))

    print(f"Rendering {len(jobs)} panels in parallel...")
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(render_html, jobs))
    print("Done! All dark and light AiGA-themed panels generated.")


if __name__ == "__main__":
    main()
