#!/usr/bin/env python3
"""Generate the complete Strata-Weather Iconography guide page (site/symbols.html + site/symbols-data.js).

Mirrors the clean Apple Support Weather User Guide layout while covering all 90 Strata Icons
across all four rendering modes: Filled Color, Filled Mono, Outline Color, and Outline Mono.
"""
from __future__ import annotations

import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
OUTLINE_DIR = ROOT / "candidates" / "r13-type" / "icons"
FILLED_DIR = ROOT / "candidates" / "r13-type" / "icons-filled"
LAYERS_PATH = ROOT / "icons" / "layers.json"
VERSION_PATH = ROOT / "VERSION"
SITE_DIR = ROOT / "site"

# Complete 90-symbol editorial catalog, ordered to open with the exact sky/weather
# progression familiar from Apple's Weather User Guide and expand cleanly across
# all precipitation intensities, winter/ice hazards, severe weather, metrics, alerts, and UI.
SECTIONS: list[dict] = [
    {
        "id": "sky",
        "short": "Sky",
        "title": "Sky & Atmospheric Conditions",
        "intro": "Daytime sky states, solar horizon events, visibility obstructions, and wind conditions.",
        "items": [
            ("sunrise", "Sunrise", "The sun rising over the horizon."),
            ("sunset", "Sunset", "The sun setting below the horizon."),
            ("clear-day", "Clear / Mostly clear", "Sunny daytime sky with little or no cloud cover."),
            ("partly-cloudy-day", "Partly cloudy", "Sun partially obscured by scattered clouds."),
            ("mostly-cloudy", "Mostly cloudy", "Layered cloud deck covering most of the sky."),
            ("cloudy", "Cloudy", "Full overcast cloud cover."),
            ("cloudy-windy", "Cloudy & windy", "Overcast skies paired with brisk sustained wind."),
            ("haze", "Haze", "Sun filtered through suspended atmospheric haze."),
            ("fog", "Fog", "Low stratus cloud and dense ground-level mist reducing visibility."),
            ("freezing-fog", "Freezing fog", "Sub-freezing mist depositing rime ice on exposed surfaces."),
            ("smoke", "Smoke", "Wildfire or surface smoke plume reducing visibility and air quality."),
            ("dust", "Blowing dust / Sand", "Gusty winds lifting suspended dust or sand particles."),
            ("wind", "Windy / Breezy", "Sustained wind across the forecast area."),
            ("wind-gust", "Wind gusts", "Sudden, strong bursts of wind above sustained speed."),
        ],
    },
    {
        "id": "rain",
        "short": "Rain & Storms",
        "title": "Rain, Showers & Thunderstorms",
        "intro": "Liquid precipitation intensities, convective showers, and lightning, including day and night pairings.",
        "items": [
            ("drizzle", "Drizzle", "Light, fine mist-like rain droplets."),
            ("rain", "Rain", "Steady liquid rainfall."),
            ("heavy-rain", "Heavy rain", "Intense, high-rate downpour."),
            ("showers", "Showers", "Intermittent rain bursts starting and stopping."),
            ("thunderstorm", "Thunderstorm", "Convective storm producing lightning and thunder."),
            ("rain-day", "Rain (day)", "Steady daytime rain with breaks of sun."),
            ("rain-night", "Rain (night)", "Steady nighttime rainfall."),
            ("showers-day", "Showers (day)", "Scattered daytime rain showers with sun breaks."),
            ("showers-night", "Showers (night)", "Scattered nighttime rain showers."),
            ("thunderstorm-day", "Thunderstorm (day)", "Daytime convective storm with lightning."),
            ("thunderstorm-night", "Thunderstorm (night)", "Nighttime convective storm with lightning."),
        ],
    },
    {
        "id": "snow",
        "short": "Snow & Ice",
        "title": "Snow, Ice & Wintry Mix",
        "intro": "Monotonic snow intensity ladder, blowing snow, freezing precipitation, and frozen surface hazards.",
        "items": [
            ("light-snow", "Light snow / Flurries", "Brief, light snowflakes with minimal accumulation."),
            ("snow-showers", "Snow showers", "Intermittent snow bursts of varying intensity."),
            ("snow", "Snow", "Steady accumulating snowfall."),
            ("heavy-snow", "Heavy snow", "Dense, rapid snow accumulation reducing visibility."),
            ("blizzard", "Blizzard / Blowing snow", "Strong winds whipping heavy or drifting snow."),
            ("freezing-rain", "Freezing rain", "Supercooled rain freezing into surface ice glaze on contact."),
            ("sleet", "Sleet", "Rain mixed with refrozen translucent ice pellets."),
            ("wintry-mix", "Wintry mix / Rain & snow", "Simultaneous liquid rain and falling snowflakes."),
            ("hail", "Hail", "Solid ice stones produced by strong thunderstorm updrafts."),
            ("frost", "Frost / Freeze", "Sub-freezing surface crystal formation under calm air."),
            ("black-ice", "Black ice", "Thin, transparent roadway glaze creating hazardous travel."),
            ("snow-day", "Snow (day)", "Daytime steady snowfall with pale sun."),
            ("snow-night", "Snow (night)", "Nighttime steady snowfall."),
            ("snow-showers-day", "Snow showers (day)", "Scattered daytime snow bursts."),
            ("snow-showers-night", "Snow showers (night)", "Scattered nighttime snow bursts."),
        ],
    },
    {
        "id": "night",
        "short": "Night Sky",
        "title": "Nighttime Sky",
        "intro": "Clear and partly cloudy lunar sky conditions after sunset.",
        "items": [
            ("clear-night", "Clear / Mostly clear (night)", "Clear nighttime sky with little or no cloud cover."),
            ("partly-cloudy-night", "Partly cloudy (night)", "Crescent moon partially obscured by passing clouds."),
        ],
    },
    {
        "id": "hazards",
        "short": "Hazards",
        "title": "Severe Weather & Hazards",
        "intro": "High-impact mesoscale, tropical, hydrologic, and fire-weather threats.",
        "items": [
            ("tornado", "Tornado", "Violently rotating funnel cloud in contact with the ground."),
            ("hurricane", "Hurricane / Tropical storm", "Organized warm-core cyclone with spiraling rainbands."),
            ("flood", "Flood", "Rising water inundating structures and low-lying terrain."),
            ("storm-surge", "Storm surge / Coastal flood", "Breaking coastal wave surge driven ashore by storms."),
            ("wildfire", "Wildfire / Fire weather", "Active wildfire threat or red-flag fire conditions."),
        ],
    },
    {
        "id": "metrics",
        "short": "Metrics",
        "title": "Atmospheric Metrics & Solar",
        "intro": "Instrument readings, comfort indices, visibility, and precipitation probability indicators.",
        "items": [
            ("thermometer", "Temperature", "Ambient air temperature reading."),
            ("heat", "Heat / Excessive heat", "Dangerous high temperature or heat-index advisory."),
            ("cold", "Cold / Wind chill", "Bitter cold air mass or sub-freezing wind chill."),
            ("humidity", "Humidity", "Relative atmospheric moisture percentage."),
            ("dew-point", "Dew point", "Temperature at which air saturates and condensation begins."),
            ("pressure", "Barometric pressure", "Sea-level atmospheric pressure and trend."),
            ("visibility", "Visibility", "Horizontal viewing distance through the atmosphere."),
            ("uv-index", "UV index", "Solar ultraviolet radiation intensity."),
            ("air-quality", "Air quality (AQI)", "Composite particulate and ozone air quality index."),
            ("umbrella", "Precipitation chance", "Probability of measurable precipitation."),
        ],
    },
    {
        "id": "alerts",
        "short": "Alerts",
        "title": "NWS Weather Alerts",
        "intro": "Distinct geometric container shapes paired with severity color tokens and text labels.",
        "items": [
            ("alert", "General alert", "Generic weather notification or active hazard indicator."),
            ("alert-advisory", "Advisory", "NWS Advisory — notable weather requiring routine caution."),
            ("alert-watch", "Watch", "NWS Watch — atmospheric conditions are favorable for hazards."),
            ("alert-warning", "Warning", "NWS Warning — imminent or occurring hazardous weather."),
            ("alert-emergency", "Emergency", "NWS Emergency — rare, extreme life-safety threat."),
        ],
    },
    {
        "id": "ui",
        "short": "Controls & UI",
        "title": "Navigation, Radar & Controls",
        "intro": "Core Strata-Weather app destinations, radar playback, map layers, and interface controls.",
        "items": [
            ("today", "Today", "Primary daily forecast destination."),
            ("radar", "Radar", "Live precipitation and Doppler radar destination."),
            ("places", "Places", "Saved locations and place switcher."),
            ("map", "Map view", "Regional weather map and overlay view."),
            ("layers", "Map layers", "Switch radar, wind, temperature, and hazard layers."),
            ("locate", "Current location", "Center the forecast or map on your GPS location."),
            ("search", "Search", "Find cities, airports, or coordinates."),
            ("settings", "Settings", "Units, appearance, notifications, and preferences."),
            ("play", "Play radar loop", "Start animating radar and forecast timelines."),
            ("pause", "Pause radar loop", "Pause timeline playback at the current frame."),
            ("clock", "Time / History", "Hourly schedule, valid time, or recent history."),
            ("refresh", "Refresh", "Fetch the latest observations and model run."),
            ("bell", "Notifications", "Severe alert and daily briefing notifications."),
            ("info", "Information", "Model metadata, glossary, or metric explanation."),
            ("share", "Share", "Share a forecast snapshot or location link."),
            ("external-link", "External source", "Open an official NWS or authority forecast link."),
            ("menu", "Menu", "Open navigation drawer or section list."),
            ("more", "More actions", "Reveal secondary options and overflow actions."),
            ("add", "Add", "Add a saved place or custom view."),
            ("edit", "Edit", "Modify saved places or layout order."),
            ("delete", "Delete", "Remove a saved place or alert rule."),
            ("check", "Selected / Confirmed", "Active option or completed confirmation."),
            ("close", "Close", "Dismiss a dialog, banner, or overlay."),
            ("back", "Back", "Return to the previous screen."),
            ("chevron-up", "Chevron up", "Collapse section or sort ascending."),
            ("chevron-down", "Chevron down", "Expand section or open selector."),
            ("chevron-left", "Chevron left", "Step backward in time or navigation."),
            ("chevron-right", "Chevron right", "Drill into details or step forward."),
        ],
    },
]


def pascal(stem: str) -> str:
    return "".join(w.title() for w in stem.split("-"))


def minify_svg(svg: str) -> str:
    svg = re.sub(r">\s+<", "><", svg.strip())
    return svg


def resolve_font_urls(out_dir: Path) -> tuple[str, str]:
    fonts_root = out_dir / "fonts"
    search_dirs: list[Path] = []
    if (fonts_root / "r13-type").is_dir():
        search_dirs.append(fonts_root / "r13-type")
    if (fonts_root / "r12-type").is_dir():
        search_dirs.append(fonts_root / "r12-type")
    if fonts_root.is_dir():
        for d in sorted(fonts_root.iterdir(), reverse=True):
            if d.is_dir() and d.name != "_tofu" and d not in search_dirs:
                search_dirs.append(d)
    sans_url = "fonts/r13-type/StrataSans.woff2"
    mono_url = "fonts/r13-type/StrataMono.woff2"
    for d in search_dirs:
        sans = sorted(d.glob("StrataSans*.woff2"))
        sans = [p for p in sans if "Rounded" not in p.name]
        mono = sorted(d.glob("StrataMono*.woff2"))
        if sans and mono:
            sans_url = sans[0].relative_to(out_dir).as_posix()
            mono_url = mono[0].relative_to(out_dir).as_posix()
            break
    return sans_url, mono_url


def build_page(out_dir: Path = SITE_DIR) -> tuple[Path, Path]:
    outline_map = {p.stem: minify_svg(p.read_text()) for p in sorted(OUTLINE_DIR.glob("*.svg"))}
    filled_map = {p.stem: minify_svg(p.read_text()) for p in sorted(FILLED_DIR.glob("*.svg"))}
    layers_map = json.loads(LAYERS_PATH.read_text())
    version = VERSION_PATH.read_text().strip()

    listed = [stem for sec in SECTIONS for stem, _, _ in sec["items"]]
    if len(listed) != len(set(listed)):
        dupes = sorted(s for s in set(listed) if listed.count(s) > 1)
        raise SystemExit(f"Duplicate stems in iconography catalog: {dupes}")
    if set(listed) != set(outline_map):
        missing = sorted(set(outline_map) - set(listed))
        extra = sorted(set(listed) - set(outline_map))
        raise SystemExit(f"Catalog mismatch vs outline icons: missing={missing}, extra={extra}")
    if set(listed) != set(filled_map):
        missing = sorted(set(filled_map) - set(listed))
        extra = sorted(set(listed) - set(filled_map))
        raise SystemExit(f"Catalog mismatch vs filled icons: missing={missing}, extra={extra}")

    payload = {
        "version": version,
        "count": len(listed),
        "sections": [
            {
                "id": sec["id"],
                "short": sec["short"],
                "title": sec["title"],
                "intro": sec["intro"],
                "items": [
                    {
                        "name": stem,
                        "label": label,
                        "desc": desc,
                        "outlineComponent": f"{pascal(stem)}Icon",
                        "filledComponent": f"{pascal(stem)}FilledIcon",
                        "layers": sorted({l for l in layers_map.get(stem, []) if l}),
                        "outline": outline_map[stem],
                        "filled": filled_map[stem],
                    }
                    for stem, label, desc in sec["items"]
                ],
            }
            for sec in SECTIONS
        ],
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    data_path = out_dir / "symbols-data.js"
    data_path.write_text("window.STRATA_SYMBOLS = " + json.dumps(payload, separators=(",", ":")) + ";\n")

    sans_url, mono_url = resolve_font_urls(out_dir)
    rendered_html = (
        PAGE_HTML
        .replace("__STRATA_SANS_URL__", sans_url)
        .replace("__STRATA_MONO_URL__", mono_url)
        .replace("__SYMBOL_COUNT__", str(len(listed)))
        .replace("__VERSION__", version)
    )
    html_path = out_dir / "symbols.html"
    html_path.write_text(rendered_html)
    return html_path, data_path


PAGE_HTML = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark light">
<title>Strata Icons — Weather Symbol Guide &amp; Specimen</title>
<script>
  try {
    var saved = JSON.parse(localStorage.getItem('strata-site.theme') || '"auto"');
    if (saved === 'light' || saved === 'dark') document.documentElement.setAttribute('data-theme', saved);
  } catch (e) {}
</script>
<style>
@font-face {
  font-family: "Strata Sans";
  src: url("__STRATA_SANS_URL__") format("woff2");
  font-weight: 100 900;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: "Strata Mono";
  src: url("__STRATA_MONO_URL__") format("woff2");
  font-weight: 300 700;
  font-style: normal;
  font-display: swap;
}

:root {
  color-scheme: light;
  --bg: #ffffff;
  --bg-elev: #f5f5f7;
  --bg-glass: rgba(255, 255, 255, 0.84);
  --ink: #1d1d1f;
  --ink-2: #515154;
  --ink-3: #86868b;
  --line: #d2d2d7;
  --line-soft: #e8e8ed;
  --accent: #0066cc;
  --accent-soft: rgba(0, 102, 204, 0.1);
  --seg-bg: #e8e8ed;
  --seg-active: #ffffff;
  --seg-shadow: 0 1px 3px rgba(0, 0, 0, 0.12), 0 0.5px 1px rgba(0, 0, 0, 0.08);
  --row-hover: rgba(0, 0, 0, 0.025);
  /* Multi-tone weather tokens (WCAG 1.4.11 >= 3.65:1 on white) */
  --t-sun: #d97706;
  --t-moon: #5b4bc4;
  --t-cloud-outline: #1d1d1f;
  --t-cloud-filled: #6b7685;
  --t-rain: #2563eb;
  --t-snow: #0284c7;
  --t-ice: #0284c7;
  --t-bolt: #b45309;
  --t-wind: #64748b;
  --t-fog: #64748b;
  --t-heat: #dc381c;
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --bg: #000000;
    --bg-elev: #1d1d1f;
    --bg-glass: rgba(22, 22, 23, 0.82);
    --ink: #f5f5f7;
    --ink-2: #a1a1a6;
    --ink-3: #6e6e73;
    --line: rgba(255, 255, 255, 0.15);
    --line-soft: rgba(255, 255, 255, 0.09);
    --accent: #2997ff;
    --accent-soft: rgba(41, 151, 255, 0.16);
    --seg-bg: #1d1d1f;
    --seg-active: #323236;
    --seg-shadow: 0 1px 3px rgba(0, 0, 0, 0.45);
    --row-hover: rgba(255, 255, 255, 0.035);
    --t-sun: #ffbe0b;
    --t-moon: #b8adff;
    --t-cloud-outline: #f5f5f7;
    --t-cloud-filled: #d8dde6;
    --t-rain: #4da6ff;
    --t-snow: #b8e8ff;
    --t-ice: #93dcff;
    --t-bolt: #ffd426;
    --t-wind: #9aa4b2;
    --t-fog: #9aa4b2;
    --t-heat: #ff613d;
  }
}

:root[data-theme="dark"] {
  color-scheme: dark;
  --bg: #000000;
  --bg-elev: #1d1d1f;
  --bg-glass: rgba(22, 22, 23, 0.82);
  --ink: #f5f5f7;
  --ink-2: #a1a1a6;
  --ink-3: #6e6e73;
  --line: rgba(255, 255, 255, 0.15);
  --line-soft: rgba(255, 255, 255, 0.09);
  --accent: #2997ff;
  --accent-soft: rgba(41, 151, 255, 0.16);
  --seg-bg: #1d1d1f;
  --seg-active: #323236;
  --seg-shadow: 0 1px 3px rgba(0, 0, 0, 0.45);
  --row-hover: rgba(255, 255, 255, 0.035);
  --t-sun: #ffbe0b;
  --t-moon: #b8adff;
  --t-cloud-outline: #f5f5f7;
  --t-cloud-filled: #d8dde6;
  --t-rain: #4da6ff;
  --t-snow: #b8e8ff;
  --t-ice: #93dcff;
  --t-bolt: #ffd426;
  --t-wind: #9aa4b2;
  --t-fog: #9aa4b2;
  --t-heat: #ff613d;
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; scroll-padding-top: 132px; -webkit-font-smoothing: antialiased; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  font: 16px/1.5 "Strata Sans", -apple-system, BlinkMacSystemFont, "SF Pro Text", system-ui, sans-serif;
  font-optical-sizing: auto;
}

/* Apple Support–style minimal guide header bar */
.topbar {
  border-bottom: 1px solid var(--line-soft);
  background: var(--bg);
}
.topbar-in {
  max-width: 920px;
  margin: 0 auto;
  padding: 12px clamp(16px, 4vw, 32px);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}
.brand {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  letter-spacing: -0.01em;
  color: var(--ink);
  text-decoration: none;
}
.brand-dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: var(--accent);
}
.navlinks {
  display: flex;
  align-items: center;
  gap: 18px;
  font-size: 13px;
}
.navlinks a {
  color: var(--ink-2);
  text-decoration: none;
}
.navlinks a:hover { color: var(--ink); text-decoration: underline; }
.theme-btn {
  border: 1px solid var(--line);
  background: transparent;
  color: var(--ink-2);
  border-radius: 999px;
  padding: 4px 11px;
  font: inherit;
  font-size: 12px;
  cursor: pointer;
}
.theme-btn:hover { color: var(--ink); border-color: var(--ink-3); }

/* Main editorial column */
.page {
  max-width: 920px;
  margin: 0 auto;
  padding: clamp(28px, 5vw, 52px) clamp(16px, 4vw, 32px) 84px;
}

.eyebrow {
  font-size: 13px;
  font-weight: 600;
  color: var(--accent);
  margin: 0 0 8px;
  letter-spacing: -0.005em;
}
h1 {
  margin: 0 0 14px;
  font-size: clamp(30px, 5vw, 44px);
  line-height: 1.08;
  font-weight: 650;
  letter-spacing: -0.025em;
}
.lead {
  margin: 0 0 28px;
  font-size: 17px;
  line-height: 1.5;
  color: var(--ink-2);
  max-width: 66ch;
}

/* Sticky frosted Apple segmented control bar */
.toolbar-wrap {
  position: sticky;
  top: 0;
  z-index: 20;
  margin: 0 calc(clamp(16px, 4vw, 32px) * -1) 28px;
  padding: 12px clamp(16px, 4vw, 32px);
  background: var(--bg-glass);
  backdrop-filter: saturate(180%) blur(20px);
  -webkit-backdrop-filter: saturate(180%) blur(20px);
  border-top: 1px solid var(--line-soft);
  border-bottom: 1px solid var(--line);
}
.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 12px;
  align-items: center;
}
.seg {
  display: inline-flex;
  padding: 3px;
  border-radius: 9px;
  background: var(--seg-bg);
  gap: 2px;
}
.seg button {
  border: 0;
  background: transparent;
  color: var(--ink-2);
  padding: 5px 11px;
  border-radius: 6.5px;
  font: inherit;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
  transition: background .12s, color .12s;
}
.seg button[aria-pressed="true"] {
  background: var(--seg-active);
  color: var(--ink);
  font-weight: 600;
  box-shadow: var(--seg-shadow);
}
.search {
  flex: 1 1 170px;
  min-width: 150px;
  border: 1px solid var(--line);
  background: var(--bg);
  color: var(--ink);
  border-radius: 9px;
  padding: 6px 12px;
  font: inherit;
  font-size: 13.5px;
}
.search::placeholder { color: var(--ink-3); }
.search:focus { outline: 2px solid var(--accent); outline-offset: 1px; border-color: transparent; }

.jumps {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 10px;
}
.jumps a {
  flex: 0 0 auto;
  text-decoration: none;
  font-size: 12px;
  font-weight: 500;
  color: var(--ink-2);
  background: var(--bg-elev);
  border: 1px solid var(--line-soft);
  border-radius: 999px;
  padding: 4px 10px;
  transition: border-color .12s, color .12s;
}
.jumps a:hover { color: var(--ink); border-color: var(--line); }

/* Editorial symbol guide sections */
.sec {
  margin-bottom: 44px;
  scroll-margin-top: 144px;
}
.sec-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 4px;
}
.sec h2 {
  margin: 0;
  font-size: 22px;
  font-weight: 650;
  letter-spacing: -0.015em;
}
.sec-count {
  font-size: 12.5px;
  color: var(--ink-3);
  font-variant-numeric: tabular-nums;
}
.sec-intro {
  margin: 0 0 14px;
  font-size: 14.5px;
  color: var(--ink-2);
}

/* Apple-mirror Symbol | Description hairline table */
table.sym-table {
  width: 100%;
  border-collapse: collapse;
  table-layout: fixed;
}
table.sym-table th {
  text-align: left;
  font-size: 13px;
  font-weight: 600;
  color: var(--ink-2);
  padding: 10px 10px 10px 0;
  border-bottom: 1px solid var(--line);
}
table.sym-table th.col-sym { width: 124px; }
table.sym-table.mode-all th.col-sym { width: 78px; text-align: center; padding-right: 6px; }
table.sym-table tbody tr {
  cursor: pointer;
  transition: background .1s;
}
table.sym-table tbody tr:hover {
  background: var(--row-hover);
}
table.sym-table td {
  padding: 16px 12px 16px 0;
  border-bottom: 1px solid var(--line);
  vertical-align: middle;
}
table.sym-table td.sym-cell {
  width: 124px;
  padding-left: 8px;
}
table.sym-table.mode-all td.sym-cell {
  width: 78px;
  padding: 14px 4px;
  text-align: center;
}
.glyph {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: var(--sz, 36px);
  height: var(--sz, 36px);
  color: var(--ink);
}
.glyph svg {
  width: 100%;
  height: 100%;
  display: block;
}

/* Multi-tone tinting — works identically for Outline & Filled */
.tint-filled [data-layer="sun"]   { color: var(--t-sun); }
.tint-filled [data-layer="moon"]  { color: var(--t-moon); }
.tint-filled [data-layer="cloud"] { color: var(--t-cloud-filled); }
.tint-filled [data-layer="rain"]  { color: var(--t-rain); }
.tint-filled [data-layer="snow"]  { color: var(--t-snow); }
.tint-filled [data-layer="ice"]   { color: var(--t-ice); }
.tint-filled [data-layer="bolt"]  { color: var(--t-bolt); }
.tint-filled [data-layer="wind"]  { color: var(--t-wind); }
.tint-filled [data-layer="fog"]   { color: var(--t-fog); }
.tint-filled [data-layer="heat"]  { color: var(--t-heat); }

.tint-outline [data-layer="sun"]   { color: var(--t-sun); }
.tint-outline [data-layer="moon"]  { color: var(--t-moon); }
.tint-outline [data-layer="cloud"] { color: var(--t-cloud-outline); }
.tint-outline [data-layer="rain"]  { color: var(--t-rain); }
.tint-outline [data-layer="snow"]  { color: var(--t-snow); }
.tint-outline [data-layer="ice"]   { color: var(--t-ice); }
.tint-outline [data-layer="bolt"]  { color: var(--t-bolt); }
.tint-outline [data-layer="wind"]  { color: var(--t-wind); }
.tint-outline [data-layer="fog"]   { color: var(--t-fog); }
.tint-outline [data-layer="heat"]  { color: var(--t-heat); }

.desc-wrap {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
}
.desc-main { min-width: 0; }
.desc-title {
  font-size: 16.5px;
  font-weight: 500;
  color: var(--ink);
  letter-spacing: -0.01em;
}
.desc-sub {
  font-size: 13.5px;
  color: var(--ink-2);
  margin-top: 2px;
}
.stem-tag {
  flex: 0 0 auto;
  font: 12px/1.2 "Strata Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
  color: var(--ink-3);
  background: var(--bg-elev);
  border: 1px solid var(--line-soft);
  border-radius: 6px;
  padding: 4px 8px;
}
@media (max-width: 640px) {
  .stem-tag { display: none; }
  table.sym-table th.col-sym, table.sym-table td.sym-cell { width: 72px; }
  table.sym-table.mode-all th.col-sym, table.sym-table.mode-all td.sym-cell { width: 46px; }
}

.empty {
  text-align: center;
  padding: 56px 20px;
  color: var(--ink-2);
  font-size: 15px;
}

/* Modal Inspector */
dialog {
  max-width: 720px;
  width: calc(100% - 28px);
  border: 1px solid var(--line);
  border-radius: 16px;
  background: var(--bg-elev);
  color: var(--ink);
  padding: 22px 24px 24px;
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.45);
}
dialog::backdrop {
  background: rgba(0, 0, 0, 0.55);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
}
.m-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 14px;
}
.m-head h3 { margin: 0; font-size: 21px; font-weight: 650; letter-spacing: -0.015em; }
.m-desc { margin: 4px 0 0; font-size: 14px; color: var(--ink-2); }
.m-close {
  border: 1px solid var(--line);
  background: var(--bg);
  color: var(--ink);
  border-radius: 999px;
  padding: 5px 13px;
  font: inherit;
  font-size: 13px;
  cursor: pointer;
}
.m-grid4 {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
  margin-bottom: 14px;
}
@media (max-width: 600px) { .m-grid4 { grid-template-columns: repeat(2, 1fr); } }
.m-box {
  background: var(--bg);
  border: 1px solid var(--line-soft);
  border-radius: 12px;
  padding: 14px 8px 10px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}
.m-box .m-lbl { font-size: 11px; color: var(--ink-2); font-weight: 500; }
.m-box .m-sizes { display: flex; align-items: flex-end; gap: 10px; }
.m-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 14px;
  align-items: center;
  justify-content: space-between;
  padding-top: 12px;
  border-top: 1px solid var(--line-soft);
  font-size: 12.5px;
  color: var(--ink-2);
}
.m-code {
  font-family: "Strata Mono", ui-monospace, monospace;
  font-size: 12px;
  color: var(--ink);
}
.m-actions { display: flex; flex-wrap: wrap; gap: 8px; }
.m-btn {
  border: 1px solid var(--line);
  background: var(--bg);
  color: var(--ink);
  border-radius: 8px;
  padding: 6px 11px;
  font: inherit;
  font-size: 12.5px;
  font-weight: 500;
  cursor: pointer;
}
.m-btn:hover { border-color: var(--accent); color: var(--accent); }
.m-btn.primary { background: var(--accent); border-color: var(--accent); color: #fff; }
.m-btn.primary:hover { opacity: 0.92; color: #fff; }
.layers-row { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 12px; }
.lpill {
  font: 11.5px/1 "Strata Mono", ui-monospace, monospace;
  padding: 4px 8px;
  border-radius: 999px;
  background: var(--bg);
  border: 1px solid var(--line-soft);
  color: var(--ink-2);
}

footer {
  margin-top: 56px;
  padding-top: 20px;
  border-top: 1px solid var(--line-soft);
  font-size: 13px;
  color: var(--ink-3);
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 10px;
}
footer a { color: var(--ink-2); text-decoration: none; }
footer a:hover { text-decoration: underline; }
</style>
<script src="symbols-data.js"></script>
</head>
<body>
<div class="topbar">
  <div class="topbar-in">
    <a class="brand" href="./symbols.html"><span class="brand-dot"></span>Strata Icons</a>
    <nav class="navlinks" aria-label="Guide links">
      <a href="index.html#icons">Specimens</a>
      <a href="./review.html">Refinement Review</a>
      <button class="theme-btn" id="themeBtn" type="button">Theme: Auto</button>
    </nav>
  </div>
</div>

<main class="page">
  <p class="eyebrow" id="eyebrow">v__VERSION__ · __SYMBOL_COUNT__ encoded symbols · Filled &amp; Outline</p>
  <h1>Weather Symbol Guide &amp; Specimen</h1>
  <p class="lead">
    The strata-type package includes these symbols for Strata-Weather, from sky conditions and winter hazards to alerts and map controls. Compare filled and outline styles in color or monochrome. Select a row to inspect sizes, copy an SVG, or copy the filled React component tag.
  </p>

  <div class="toolbar-wrap">
    <div class="toolbar">
      <div class="seg" id="modeSeg" role="group" aria-label="Symbol style">
        <button type="button" data-mode="filled-color" aria-pressed="true">Filled Color</button>
        <button type="button" data-mode="filled-mono" aria-pressed="false">Filled Mono</button>
        <button type="button" data-mode="outline-color" aria-pressed="false">Outline Color</button>
        <button type="button" data-mode="outline-mono" aria-pressed="false">Outline Mono</button>
        <button type="button" data-mode="all" aria-pressed="false">All 4</button>
      </div>
      <div class="seg" id="sizeSeg" role="group" aria-label="Symbol size">
        <button type="button" data-sz="20" aria-pressed="false">20</button>
        <button type="button" data-sz="28" aria-pressed="false">28</button>
        <button type="button" data-sz="36" aria-pressed="true">36</button>
        <button type="button" data-sz="48" aria-pressed="false">48</button>
      </div>
      <input class="search" id="searchBox" type="search" placeholder="Search __SYMBOL_COUNT__ symbols…" aria-label="Search symbols">
    </div>
    <div class="jumps" id="jumps" aria-label="Jump to section"></div>
  </div>

  <div id="catalog"></div>

  <footer>
    <span id="footMeta">Strata Icons v__VERSION__ · __SYMBOL_COUNT__ encoded symbols</span>
    <span><a href="index.html">Type &amp; Icon Specimens</a> · <a href="./review.html">Before/After Review</a></span>
  </footer>
</main>

<dialog id="modal">
  <div class="m-head">
    <div>
      <h3 id="mTitle"></h3>
      <p class="m-desc" id="mDesc"></p>
    </div>
    <button class="m-close" id="mClose" type="button">Done</button>
  </div>
  <div class="layers-row" id="mLayers"></div>
  <div class="m-grid4" id="mGrid"></div>
  <div class="m-meta">
    <div>
      <div class="m-code" id="mComponents"></div>
      <div id="mStem" style="margin-top:2px"></div>
    </div>
    <div class="m-actions">
      <button class="m-btn primary" id="copyFilledBtn" type="button">Copy Filled SVG</button>
      <button class="m-btn" id="copyOutlineBtn" type="button">Copy Outline SVG</button>
      <button class="m-btn" id="copyReactBtn" type="button">Copy React</button>
    </div>
  </div>
</dialog>

<script>
(function () {
  const DATA = window.STRATA_SYMBOLS;
  const jumps = document.getElementById('jumps');
  for (const sec of DATA.sections) {
    const a = document.createElement('a');
    a.href = '#' + sec.id;
    a.textContent = sec.short || sec.title;
    jumps.appendChild(a);
  }

  let state = { mode: 'filled-color', size: 36, q: '' };
  const catalog = document.getElementById('catalog');
  const modal = document.getElementById('modal');
  let activeItem = null;

  function renderGlyph(svg, cls) {
    return `<span class="glyph ${cls}">${svg}</span>`;
  }

  function render() {
    catalog.style.setProperty('--sz', state.size + 'px');
    const q = state.q.trim().toLowerCase();
    const frag = document.createDocumentFragment();
    let totalShown = 0;

    for (const sec of DATA.sections) {
      const items = sec.items.filter(it => {
        if (!q) return true;
        return (
          it.name.includes(q) ||
          it.label.toLowerCase().includes(q) ||
          it.desc.toLowerCase().includes(q) ||
          it.outlineComponent.toLowerCase().includes(q) ||
          it.filledComponent.toLowerCase().includes(q) ||
          it.layers.some(l => l.includes(q)) ||
          sec.title.toLowerCase().includes(q)
        );
      });
      if (!items.length) continue;
      totalShown += items.length;

      const section = document.createElement('section');
      section.className = 'sec';
      section.id = sec.id;

      const isAll = state.mode === 'all';
      const headHtml = isAll
        ? `<tr>
            <th class="col-sym">Filled Color</th>
            <th class="col-sym">Filled Mono</th>
            <th class="col-sym">Outline Color</th>
            <th class="col-sym">Outline Mono</th>
            <th>Description</th>
          </tr>`
        : `<tr>
            <th class="col-sym">Symbol</th>
            <th>Description</th>
          </tr>`;

      section.innerHTML = `
        <div class="sec-head">
          <h2>${sec.title}</h2>
          <span class="sec-count">${items.length} ${items.length === 1 ? 'symbol' : 'symbols'}</span>
        </div>
        <p class="sec-intro">${sec.intro}</p>
        <table class="sym-table ${isAll ? 'mode-all' : ''}">
          <thead>${headHtml}</thead>
          <tbody></tbody>
        </table>`;

      const tbody = section.querySelector('tbody');
      for (const it of items) {
        const tr = document.createElement('tr');
        let cells;
        if (isAll) {
          cells = `
            <td class="sym-cell">${renderGlyph(it.filled, 'tint-filled')}</td>
            <td class="sym-cell">${renderGlyph(it.filled, '')}</td>
            <td class="sym-cell">${renderGlyph(it.outline, 'tint-outline')}</td>
            <td class="sym-cell">${renderGlyph(it.outline, '')}</td>`;
        } else {
          const isFilled = state.mode.startsWith('filled');
          const isColor = state.mode.endsWith('color');
          const svg = isFilled ? it.filled : it.outline;
          const cls = isColor ? (isFilled ? 'tint-filled' : 'tint-outline') : '';
          cells = `<td class="sym-cell">${renderGlyph(svg, cls)}</td>`;
        }
        tr.innerHTML = `${cells}
          <td>
            <div class="desc-wrap">
              <div class="desc-main">
                <div class="desc-title">${it.label}</div>
                <div class="desc-sub">${it.desc}</div>
              </div>
              <span class="stem-tag">${it.name}</span>
            </div>
          </td>`;
        tr.addEventListener('click', () => openModal(it));
        tbody.appendChild(tr);
      }
      frag.appendChild(section);
    }

    catalog.innerHTML = '';
    if (!totalShown) {
      catalog.innerHTML = `<div class="empty">No symbols match “${state.q.replace(/</g, '&lt;')}”.</div>`;
    } else {
      catalog.appendChild(frag);
    }
  }

  function openModal(it) {
    activeItem = it;
    document.getElementById('mTitle').textContent = it.label;
    document.getElementById('mDesc').textContent = it.desc;
    const layers = document.getElementById('mLayers');
    layers.innerHTML = (it.layers.length ? it.layers : ['monochrome']).map(
      l => `<span class="lpill">${l === 'monochrome' ? 'monochrome (currentColor)' : 'data-layer="' + l + '"'}</span>`
    ).join('');

    const variants = [
      ['Filled Color', it.filled, 'tint-filled'],
      ['Filled Mono', it.filled, ''],
      ['Outline Color', it.outline, 'tint-outline'],
      ['Outline Mono', it.outline, ''],
    ];
    const grid = document.getElementById('mGrid');
    grid.innerHTML = variants.map(([title, svg, cls]) => `
      <div class="m-box">
        <div class="m-sizes">
          <span class="glyph ${cls}" style="--sz:16px">${svg}</span>
          <span class="glyph ${cls}" style="--sz:24px">${svg}</span>
          <span class="glyph ${cls}" style="--sz:44px">${svg}</span>
        </div>
        <span class="m-lbl">${title}</span>
      </div>`).join('');

    document.getElementById('mComponents').textContent =
      `<${it.filledComponent} />  ·  <${it.outlineComponent} />`;
    document.getElementById('mStem').textContent =
      `SVG stems: dist/icons/filled/svg/${it.name}.svg  ·  dist/icons/svg/${it.name}.svg`;
    modal.showModal();
  }

  function copyWithSelection(text) {
    const field = document.createElement('textarea');
    field.value = text;
    field.readOnly = true;
    field.style.cssText = 'position:fixed;top:0;opacity:0';
    modal.append(field);
    try {
      field.select();
      return document.execCommand('copy');
    } finally {
      field.remove();
    }
  }

  function bindCopy(id, getText) {
    const button = document.getElementById(id);
    const label = button.textContent;
    let timer;
    modal.addEventListener('close', () => {
      clearTimeout(timer);
      button.textContent = label;
    });
    button.addEventListener('click', async () => {
      const item = activeItem;
      const text = getText(item);
      let copied = false;
      try {
        if (navigator.clipboard) {
          await navigator.clipboard.writeText(text);
          copied = true;
        } else {
          copied = copyWithSelection(text);
          button.focus({ preventScroll: true });
        }
      } catch {
        copied = false;
      }
      if (!modal.open || item !== activeItem) return;
      clearTimeout(timer);
      button.textContent = copied ? 'Copied!' : 'Copy failed';
      timer = setTimeout(() => { button.textContent = label; }, 1400);
    });
  }
  bindCopy('copyFilledBtn', item => item.filled);
  bindCopy('copyOutlineBtn', item => item.outline);
  bindCopy('copyReactBtn', item => `<${item.filledComponent} />`);
  document.getElementById('mClose').addEventListener('click', () => modal.close());
  modal.addEventListener('click', e => { if (e.target === modal) modal.close(); });

  document.getElementById('modeSeg').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    state.mode = b.dataset.mode;
    for (const x of document.querySelectorAll('#modeSeg button')) x.setAttribute('aria-pressed', String(x === b));
    render();
  });
  document.getElementById('sizeSeg').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    state.size = Number(b.dataset.sz);
    for (const x of document.querySelectorAll('#sizeSeg button')) x.setAttribute('aria-pressed', String(x === b));
    render();
  });
  document.getElementById('searchBox').addEventListener('input', e => { state.q = e.target.value; render(); });

  const themeBtn = document.getElementById('themeBtn');
  const modes = ['auto', 'light', 'dark'];
  let mode = 'auto';
  try { mode = JSON.parse(localStorage.getItem('strata-site.theme') || '"auto"'); } catch (e) {}
  function applyTheme() {
    if (mode === 'auto') document.documentElement.removeAttribute('data-theme');
    else document.documentElement.setAttribute('data-theme', mode);
    themeBtn.textContent = 'Theme: ' + mode[0].toUpperCase() + mode.slice(1);
    try { localStorage.setItem('strata-site.theme', JSON.stringify(mode)); } catch (e) {}
  }
  themeBtn.addEventListener('click', () => { mode = modes[(modes.indexOf(mode) + 1) % modes.length]; applyTheme(); });
  applyTheme();
  render();
})();
</script>
</body>
</html>
'''


if __name__ == "__main__":
    html_p, data_p = build_page()
    print(f"Generated {html_p.relative_to(ROOT)} + {data_p.relative_to(ROOT)}")
