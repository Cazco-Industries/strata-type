#!/usr/bin/env python3
"""Generate filled Strata Icons (candidates/r13-type/icons-filled/*.svg)
deterministically from flat outline sources (icons/source/*.svg) and
icons/layers.json.

Produces clean, mask-free, defs-free vector SVGs that:
  - match the exact outer optical silhouette (+stroke/2 = +0.9375) of the outline set
  - carve inner details and overlapping composite moats via Skia pathops boolean difference
  - keep open-stroke layers (rain, snow, rays, bolts, wind, line UI) as pure crisp strokes
  - preserve <g data-layer="..."> groups so both Filled Mono (currentColor) and
    Filled Color (CSS multi-tone tokens) work from a single SVG/TSX source.
"""
from __future__ import annotations

from itertools import groupby
import json
import math
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

import pathops
from fontTools.svgLib import SVGPath

ROOT = Path(__file__).resolve().parent.parent
SOURCE_DIR = ROOT / "icons" / "source"
LAYERS_PATH = ROOT / "icons" / "layers.json"
TARGET_DIR = ROOT / "candidates" / "r13-type" / "icons-filled"

SW = 1.875
HALF = SW / 2.0
MOAT = 1.05  # clean negative-space moat separating rear solid shapes from front shapes


def clean_path(p: pathops.Path, tol: float = 0.03) -> pathops.Path:
    p.convertConicsToQuads(tol)
    p.simplify()
    return p


def op_union(*paths: pathops.Path) -> pathops.Path:
    out = pathops.Path()
    pathops.union(list(paths), out.getPen())
    return clean_path(out)


def op_diff(subject: pathops.Path, *clips: pathops.Path) -> pathops.Path:
    out = pathops.Path()
    pathops.difference([subject], list(clips), out.getPen())
    return clean_path(out)


def svg_el_to_path(el: ET.Element) -> pathops.Path:
    s = ET.tostring(el, encoding="unicode")
    full = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{s}</svg>'
    p = pathops.Path()
    SVGPath.fromstring(full).draw(p.getPen())
    return p


def d_to_path(d: str) -> pathops.Path:
    return svg_el_to_path(ET.Element("path", {"d": d}))


def circle_path(cx: float, cy: float, r: float) -> pathops.Path:
    return svg_el_to_path(ET.Element("circle", {"cx": str(cx), "cy": str(cy), "r": str(r)}))


def rect_path(x: float, y: float, w: float, h: float, rx: float = 0.0) -> pathops.Path:
    attrs = {"x": str(x), "y": str(y), "width": str(w), "height": str(h)}
    if rx:
        attrs["rx"] = str(rx)
    return svg_el_to_path(ET.Element("rect", attrs))


def expand_stroke(p: pathops.Path, width: float = SW) -> pathops.Path:
    q = pathops.Path()
    p.draw(q.getPen())
    q.stroke(width, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
    return clean_path(q)


def fill_plus_stroke(p: pathops.Path, extra_width: float = SW) -> pathops.Path:
    filled = pathops.Path()
    p.draw(filled.getPen())
    clean_path(filled)
    stroked = expand_stroke(p, extra_width)
    return op_union(filled, stroked)


def path_to_d(p: pathops.Path) -> str:
    cmds: list[str] = []
    for verb, pts in p:
        if verb == pathops.PathVerb.MOVE:
            cmds.append(f"M{pts[0][0]:.2f} {pts[0][1]:.2f}")
        elif verb == pathops.PathVerb.LINE:
            cmds.append(f"L{pts[0][0]:.2f} {pts[0][1]:.2f}")
        elif verb == pathops.PathVerb.QUAD:
            cmds.append(f"Q{pts[0][0]:.2f} {pts[0][1]:.2f} {pts[1][0]:.2f} {pts[1][1]:.2f}")
        elif verb == pathops.PathVerb.CUBIC:
            cmds.append(
                f"C{pts[0][0]:.2f} {pts[0][1]:.2f} {pts[1][0]:.2f} {pts[1][1]:.2f} "
                f"{pts[2][0]:.2f} {pts[2][1]:.2f}"
            )
        elif verb == pathops.PathVerb.CLOSE:
            cmds.append("Z")
    s = " ".join(cmds)
    s = re.sub(r"(\.\d*?[1-9])0+\b", r"\1", s)
    s = re.sub(r"\.00\b", "", s)
    return s


def split_subpaths(d: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?=M)", d.strip()) if s.strip()]


def serialize_stroked(el: ET.Element) -> str:
    tag = el.tag.split("}")[-1]
    attrs = " ".join(f'{k}="{v}"' for k, v in el.attrib.items())
    return f'<{tag} {attrs} fill="none" stroke="currentColor" stroke-width="{SW}" stroke-linecap="round" stroke-linejoin="round" />'


def serialize_filled_d(d: str, stroke: bool = False) -> str:
    if stroke:
        return f'<path d="{d}" fill="currentColor" stroke="currentColor" stroke-width="{SW}" stroke-linecap="round" stroke-linejoin="round" />'
    return f'<path d="{d}" fill="currentColor" />'


def serialize_filled_el(el: ET.Element, stroke: bool = True) -> str:
    tag = el.tag.split("}")[-1]
    attrs = " ".join(f'{k}="{v}"' for k, v in el.attrib.items())
    if stroke:
        return f'<{tag} {attrs} fill="currentColor" stroke="currentColor" stroke-width="{SW}" stroke-linecap="round" stroke-linejoin="round" />'
    return f'<{tag} {attrs} fill="currentColor" />'


def serialize_stroked_d(d: str) -> str:
    return f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{SW}" stroke-linecap="round" stroke-linejoin="round" />'


def circle_from_arc(x1: float, y1: float, x2: float, y2: float, r: float, large_arc: int, sweep: int) -> tuple[float, float]:
    """Compute circle center (cx, cy) from SVG circular arc endpoints & flags."""
    mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    dx, dy = (x2 - x1) / 2.0, (y2 - y1) / 2.0
    d = math.hypot(dx, dy)
    h = math.sqrt(max(0.0, r * r - d * d))
    # Normal unit vector
    nx, ny = -dy / d, dx / d
    sign = 1.0 if (large_arc != sweep) else -1.0
    return mx + sign * h * nx, my + sign * h * ny


def full_crescent(x1: float, y1: float, r_out: float, x2: float, y2: float, r_in: float, x3: float, y3: float) -> pathops.Path:
    """Reconstruct the complete solid crescent behind a composite cloud from its two circular arcs."""
    cx1, cy1 = circle_from_arc(x1, y1, x2, y2, r_out, 0, 1)
    cx2, cy2 = circle_from_arc(x2, y2, x3, y3, r_in, 0, 0)
    # Expand outer contour by HALF while keeping the inner bite generous so the
    # crescent horns read unmistakably sharp even at 16 px behind the cloud moat.
    outer = circle_path(cx1, cy1, r_out + HALF)
    inner = circle_path(cx2, cy2, r_in + 0.15)
    return op_diff(outer, inner)


def read_children(name: str) -> list[ET.Element]:
    return list(ET.fromstring((SOURCE_DIR / f"{name}.svg").read_text()))


def wrap_layers(items: list[tuple[str | None, str]]) -> str:
    groups = []
    for layer, grp in groupby(items, key=lambda pair: pair[0]):
        inner = "".join(markup for _, markup in grp if markup)
        if not inner:
            continue
        if layer is None:
            groups.append(inner)
        else:
            groups.append(f'<g data-layer="{layer}">{inner}</g>')
    body = "".join(groups)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
        'viewBox="0 0 24 24" fill="none">\n'
        f"  {body}\n"
        "</svg>\n"
    )


def build_one(name: str, layers_map: dict[str, list[str | None]]) -> str:
    c = read_children(name)

    # ── 1. Simple closed-cloud + precip/wind icons ──────────────────────────
    if name == "cloudy":
        return wrap_layers([("cloud", serialize_filled_el(c[0], stroke=True))])

    if name in (
        "fog", "drizzle", "rain", "heavy-rain", "light-snow", "snow",
        "heavy-snow", "snow-showers", "cloudy-windy",
    ):
        layer_list = layers_map[name]
        return wrap_layers([
            (layer_list[0], serialize_filled_el(c[0], stroke=True)),
            (layer_list[1], serialize_stroked(c[1])),
        ])

    if name == "showers":
        # Solid cloud + 2 solid filled teardrops
        return wrap_layers([
            ("cloud", serialize_filled_el(c[0], stroke=True)),
            ("rain", serialize_filled_el(c[1], stroke=True)),
        ])

    if name == "hail":
        # Solid cloud + 2 solid hailstones
        return wrap_layers([
            ("cloud", serialize_filled_el(c[0], stroke=True)),
            ("ice", serialize_filled_el(c[1], stroke=True)),
            ("ice", serialize_filled_el(c[2], stroke=True)),
        ])

    if name in ("sleet", "freezing-rain", "wintry-mix"):
        layer_list = layers_map[name]
        items: list[tuple[str | None, str]] = [(layer_list[0], serialize_filled_el(c[0], stroke=True))]
        for layer, el in zip(layer_list[1:], c[1:]):
            items.append((layer, serialize_stroked(el)))
        return wrap_layers(items)

    # ── 2. Celestial solo ───────────────────────────────────────────────────
    if name == "clear-day":
        return wrap_layers([
            ("sun", serialize_filled_el(c[0], stroke=True)),
            ("sun", serialize_stroked(c[1])),
        ])

    if name == "clear-night":
        return wrap_layers([("moon", serialize_filled_el(c[0], stroke=True))])

    # ── 3. Day / Night Sky & Precip Composites (solid rear carved by cloud moat) ──
    if name == "partly-cloudy-day":
        cloud_raw = svg_el_to_path(c[2])
        cloud_moat = fill_plus_stroke(cloud_raw, SW + MOAT * 2)
        sun_disc = op_diff(circle_path(8.75, 11.75, 3.1 + HALF), cloud_moat)
        return wrap_layers([
            ("sun", serialize_filled_d(path_to_d(sun_disc))),
            ("sun", serialize_stroked(c[1])),
            ("cloud", serialize_filled_el(c[2], stroke=True)),
        ])

    if name == "partly-cloudy-night":
        cloud_raw = svg_el_to_path(c[1])
        cloud_moat = fill_plus_stroke(cloud_raw, SW + MOAT * 2)
        cres = full_crescent(6.139, 13.267, 4.75, 8.218, 6.097, 3.9, 10.547, 11.46)
        cres = op_diff(cres, cloud_moat)
        return wrap_layers([
            ("moon", serialize_filled_d(path_to_d(cres))),
            ("cloud", serialize_filled_el(c[1], stroke=True)),
        ])

    if name == "mostly-cloudy":
        # Close back cloud cleanly behind front cloud, carve crisp slightly tighter moat
        back_raw = d_to_path(c[0].get("d") + " L11 16 Z")
        front_raw = svg_el_to_path(c[1])
        front_moat = fill_plus_stroke(front_raw, SW + 0.85 * 2)
        back_cut = op_diff(fill_plus_stroke(back_raw), front_moat)
        return wrap_layers([
            ("cloud", f'<path d="{path_to_d(back_cut)}" fill="currentColor" opacity="0.72" />'),
            ("cloud", serialize_filled_el(c[1], stroke=True)),
        ])

    if name in ("rain-day", "showers-day", "snow-day", "snow-showers-day"):
        cloud_raw = svg_el_to_path(c[2])
        cloud_moat = fill_plus_stroke(cloud_raw, SW + MOAT * 2)
        sun_disc = op_diff(circle_path(8.6, 8.6, 3.15 + HALF), cloud_moat)
        precip_layer = layers_map[name][3]
        precip_markup = serialize_filled_el(c[3], stroke=True) if name == "showers-day" else serialize_stroked(c[3])
        return wrap_layers([
            ("sun", serialize_filled_d(path_to_d(sun_disc))),
            ("sun", serialize_stroked(c[1])),
            ("cloud", serialize_filled_el(c[2], stroke=True)),
            (precip_layer, precip_markup),
        ])

    if name in ("rain-night", "showers-night", "snow-night", "snow-showers-night"):
        cloud_raw = svg_el_to_path(c[1])
        cloud_moat = fill_plus_stroke(cloud_raw, SW + MOAT * 2)
        cres = full_crescent(6.714, 9.828, 4.65, 9.225, 2.203, 3.8, 11.431, 7.566)
        cres = op_diff(cres, cloud_moat)
        precip_layer = layers_map[name][2]
        precip_markup = serialize_filled_el(c[2], stroke=True) if name == "showers-night" else serialize_stroked(c[2])
        return wrap_layers([
            ("moon", serialize_filled_d(path_to_d(cres))),
            ("cloud", serialize_filled_el(c[1], stroke=True)),
            (precip_layer, precip_markup),
        ])

    if name == "thunderstorm":
        cloud_solid = fill_plus_stroke(svg_el_to_path(read_children("rain")[0]))
        bolt_moat = expand_stroke(svg_el_to_path(c[1]), SW + 1.15 * 2)
        cloud_cut = op_diff(cloud_solid, bolt_moat)
        return wrap_layers([
            ("cloud", serialize_filled_d(path_to_d(cloud_cut))),
            ("bolt", serialize_stroked(c[1])),
        ])

    if name == "thunderstorm-day":
        cloud_comp = svg_el_to_path(read_children("rain-day")[2])
        cloud_solid = fill_plus_stroke(cloud_comp)
        cloud_moat = fill_plus_stroke(cloud_comp, SW + MOAT * 2)
        sun_disc = op_diff(circle_path(8.6, 8.6, 3.15 + HALF), cloud_moat)
        bolt_moat = expand_stroke(svg_el_to_path(c[3]), SW + 1.15 * 2)
        cloud_cut = op_diff(cloud_solid, bolt_moat)
        return wrap_layers([
            ("sun", serialize_filled_d(path_to_d(sun_disc))),
            ("sun", serialize_stroked(c[1])),
            ("cloud", serialize_filled_d(path_to_d(cloud_cut))),
            ("bolt", serialize_stroked(c[3])),
        ])

    if name == "thunderstorm-night":
        cloud_comp = svg_el_to_path(read_children("rain-night")[1])
        cloud_solid = fill_plus_stroke(cloud_comp)
        cloud_moat = fill_plus_stroke(cloud_comp, SW + MOAT * 2)
        cres = full_crescent(6.714, 9.828, 4.65, 9.225, 2.203, 3.8, 11.431, 7.566)
        cres = op_diff(cres, cloud_moat)
        bolt_moat = expand_stroke(svg_el_to_path(c[2]), SW + 1.15 * 2)
        cloud_cut = op_diff(cloud_solid, bolt_moat)
        return wrap_layers([
            ("moon", serialize_filled_d(path_to_d(cres))),
            ("cloud", serialize_filled_d(path_to_d(cloud_cut))),
            ("bolt", serialize_stroked(c[2])),
        ])

    # ── 4. Solar, Atmospheric & Hazards ─────────────────────────────────────
    if name == "haze":
        subs = split_subpaths(c[0].get("d"))
        dome = subs[0] + " Z"
        rays = " ".join(subs[1:])
        return wrap_layers([
            ("sun", serialize_filled_d(dome, stroke=True)),
            ("sun", serialize_stroked_d(rays)),
            ("fog", serialize_stroked(c[1])),
        ])

    if name in ("sunrise", "sunset"):
        subs = split_subpaths(c[0].get("d"))
        dome = subs[0] + " Z"
        rest = " ".join(subs[1:])
        return wrap_layers([
            ("sun", serialize_filled_d(dome, stroke=True)),
            ("sun", serialize_stroked_d(rest)),
        ])

    if name == "uv-index":
        return wrap_layers([
            ("sun", serialize_filled_el(c[0], stroke=True)),
            ("sun", serialize_stroked(c[1])),
            ("sun", serialize_stroked(c[2])),
        ])

    if name == "smoke":
        subs = split_subpaths(c[0].get("d"))
        plume = fill_plus_stroke(d_to_path(subs[0] + " Z"))
        wisp = expand_stroke(d_to_path(subs[1]), 1.45)
        return wrap_layers([("fog", serialize_filled_d(path_to_d(op_diff(plume, wisp))))])

    if name == "wildfire":
        outer = fill_plus_stroke(svg_el_to_path(c[0]))
        inner = d_to_path(
            "M12.25 18.5 C10.6 18.5 9.75 17.2 10 15.6 C10.2 14.3 11.2 13.4 12.2 12.3 "
            "C13.2 13.4 14.2 14.4 14.4 15.8 C14.6 17.3 13.7 18.5 12.25 18.5 Z"
        )
        return wrap_layers([("heat", serialize_filled_d(path_to_d(op_diff(outer, inner))))])

    if name == "flood":
        # Solid neutral house silhouette + roof eaves, cleanly carved by upper wave moat
        roof_eaves = expand_stroke(d_to_path("M4 10.5 L12 2.5 L20 10.5"))
        house_body = fill_plus_stroke(d_to_path("M6 8.5 L12 2.5 L18 8.5 V15.5 H6 Z"))
        house = op_union(roof_eaves, house_body)
        waves_raw = svg_el_to_path(c[1])
        waves_moat = expand_stroke(waves_raw, SW + MOAT * 2)
        house_cut = op_diff(house, waves_moat)
        return wrap_layers([
            (None, serialize_filled_d(path_to_d(house_cut))),
            ("rain", serialize_stroked(c[1])),
        ])

    if name == "umbrella":
        subs = split_subpaths(c[0].get("d"))
        return wrap_layers([
            ("rain", serialize_filled_d(subs[0], stroke=True)),
            ("rain", serialize_stroked_d(" ".join(subs[1:]))),
        ])

    # ── 5. Weather Metrics ──────────────────────────────────────────────────
    if name == "humidity":
        drop = fill_plus_stroke(svg_el_to_path(c[0]))
        glint = expand_stroke(d_to_path("M8.5 14.75 A3.5 3.5 0 0 0 11.5 18.2"), 1.5)
        return wrap_layers([("rain", serialize_filled_d(path_to_d(op_diff(drop, glint))))])

    if name in ("thermometer", "heat", "cold"):
        body = fill_plus_stroke(svg_el_to_path(c[0]))
        # Upper tube hollow cavity showing liquid mercury level (heat=high, therm=mid, cold=low)
        cut_end = {"heat": 8.0, "thermometer": 10.5, "cold": 13.0}[name]
        cavity = expand_stroke(d_to_path(f"M7.5 4.25 V{cut_end}"), 1.7)
        # Keep a clean solid bulb at bottom (y=17.5, r=4.25)
        therm_cut = op_diff(body, cavity)
        layer_list = layers_map[name]
        return wrap_layers([
            (layer_list[0], serialize_filled_d(path_to_d(therm_cut))),
            (layer_list[1], serialize_stroked(c[1])),
        ])

    if name == "dew-point":
        drop = fill_plus_stroke(svg_el_to_path(c[0]))
        glint = expand_stroke(d_to_path("M5.2 11.8 A2.1 2.1 0 0 0 7.1 13.7"), 1.2)
        therm = fill_plus_stroke(svg_el_to_path(c[1]))
        cavity = expand_stroke(d_to_path("M17.75 6.75 V12.5"), 1.6)
        return wrap_layers([
            ("rain", serialize_filled_d(path_to_d(op_diff(drop, glint)))),
            ("heat", serialize_filled_d(path_to_d(op_diff(therm, cavity)))),
        ])

    if name == "pressure":
        # Solid barometer sector with dial ticks, needle & pivot highlight cut out cleanly
        subs = split_subpaths(c[0].get("d"))
        dial = fill_plus_stroke(d_to_path(subs[0] + " Z"))
        ticks_needle = expand_stroke(d_to_path(" ".join(subs[1:])), 1.65)
        hub_ring = op_diff(circle_path(12, 13.5, 2.2), circle_path(12, 13.5, 1.0))
        cut = op_diff(dial, ticks_needle)
        cut = op_union(op_diff(cut, circle_path(12, 13.5, 2.0)), circle_path(12, 13.5, 1.15))
        # Actually simpler & super clean at 16px: solid sector minus ticks & needle & crisp hollow hub ring!
        dial_clean = op_diff(dial, expand_stroke(d_to_path(" ".join(subs[1:])), 1.75))
        dial_clean = op_diff(dial_clean, circle_path(12, 13.5, 2.0))
        return wrap_layers([(None, serialize_filled_d(path_to_d(dial_clean)))])

    if name == "visibility":
        almond = fill_plus_stroke(svg_el_to_path(c[0]))
        iris_cut = circle_path(12, 12, 4.1)
        pupil = circle_path(12, 12, 2.15)
        eye = op_union(op_diff(almond, iris_cut), pupil)
        return wrap_layers([(None, serialize_filled_d(path_to_d(eye)))])

    # ── 6. NWS Alerts (solid geometric badges with crisp ! cutouts) ─────────
    if name in ("alert", "alert-watch", "alert-warning"):
        subs = split_subpaths(c[0].get("d"))
        body = fill_plus_stroke(d_to_path(subs[0]))
        excl = expand_stroke(d_to_path(" ".join(subs[1:])), SW)
        return wrap_layers([(None, serialize_filled_d(path_to_d(op_diff(body, excl))))])

    if name in ("alert-advisory", "info"):
        body = fill_plus_stroke(svg_el_to_path(c[0]))
        mark = expand_stroke(svg_el_to_path(c[1]), SW)
        return wrap_layers([(None, serialize_filled_d(path_to_d(op_diff(body, mark))))])

    if name == "alert-emergency":
        subs = split_subpaths(c[0].get("d"))
        dome = fill_plus_stroke(d_to_path(subs[0] + " Z"))
        base = fill_plus_stroke(d_to_path(subs[1]))
        # Clean horizontal seam cutout between dome & base + crisp flash sheen inside dome
        seam = rect_path(5.0, 15.85, 14.0, 1.45)
        sheen = expand_stroke(d_to_path("M10.25 11.25 A2.2 2.2 0 0 1 12 9.5"), 1.35)
        siren = op_diff(op_union(dome, base), seam, sheen)
        rays = " ".join(subs[2:])
        return wrap_layers([
            (None, serialize_filled_d(path_to_d(siren))),
            (None, serialize_stroked_d(rays)),
        ])

    # ── 7. Navigation, Map & UI Controls ────────────────────────────────────
    if name == "today":
        subs = split_subpaths(c[0].get("d"))
        body = fill_plus_stroke(d_to_path(subs[0]))
        rings = " ".join(subs[1:3])
        divider = expand_stroke(d_to_path(subs[3]), 1.65)
        dot_cut = circle_path(12, 15.5, 1.7)
        cal = op_diff(body, divider, dot_cut)
        return wrap_layers([
            (None, serialize_filled_d(path_to_d(cal))),
            (None, serialize_stroked_d(rings)),
        ])

    if name == "places":
        subs = split_subpaths(c[0].get("d"))
        pin = fill_plus_stroke(d_to_path(subs[0]))
        hole = circle_path(12, 9, 3.0)
        return wrap_layers([
            (None, serialize_filled_d(path_to_d(op_diff(pin, hole)))),
            (None, serialize_stroked_d(subs[1])),
        ])

    if name == "map":
        subs = split_subpaths(c[0].get("d"))
        body = fill_plus_stroke(d_to_path(subs[0]))
        creases = expand_stroke(d_to_path(" ".join(subs[1:])), 1.55)
        return wrap_layers([(None, serialize_filled_d(path_to_d(op_diff(body, creases))))])

    if name == "layers":
        subs = split_subpaths(c[0].get("d"))
        return wrap_layers([
            (None, serialize_filled_d(subs[0], stroke=True)),
            (None, serialize_stroked_d(" ".join(subs[1:]))),
        ])

    if name == "settings":
        gear = fill_plus_stroke(svg_el_to_path(c[0]))
        bore = circle_path(12, 12, 2.75)
        return wrap_layers([(None, serialize_filled_d(path_to_d(op_diff(gear, bore))))])

    if name == "bell":
        subs = split_subpaths(c[0].get("d"))
        return wrap_layers([
            (None, serialize_filled_d(subs[0], stroke=True)),
            (None, serialize_stroked_d(subs[1])),
        ])

    if name == "clock":
        disc = fill_plus_stroke(svg_el_to_path(c[0]))
        hands = expand_stroke(svg_el_to_path(c[1]), SW)
        return wrap_layers([(None, serialize_filled_d(path_to_d(op_diff(disc, hands))))])

    if name in ("play", "pause"):
        return wrap_layers([(None, serialize_filled_el(el, stroke=True)) for el in c])

    if name == "delete":
        subs = split_subpaths(c[0].get("d"))
        lid = subs[0]
        bin_body = fill_plus_stroke(d_to_path("M5.5 8.5 V19 A2 2 0 0 0 7.5 21 H16.5 A2 2 0 0 0 18.5 19 V8.5 Z"))
        handle = subs[2]
        slats = expand_stroke(d_to_path(" ".join(subs[3:])), 1.65)
        bin_cut = op_diff(bin_body, slats)
        return wrap_layers([
            (None, serialize_filled_d(path_to_d(bin_cut))),
            (None, serialize_stroked_d(f"{lid} {handle}")),
        ])

    if name == "edit":
        subs = split_subpaths(c[0].get("d"))
        collar = expand_stroke(d_to_path(subs[0]), 1.75)
        pencil = fill_plus_stroke(d_to_path(subs[1]))
        return wrap_layers([(None, serialize_filled_d(path_to_d(op_diff(pencil, collar))))])

    if name == "share":
        return wrap_layers([
            (None, serialize_filled_el(c[0], stroke=True)),
            (None, serialize_filled_el(c[1], stroke=True)),
            (None, serialize_filled_el(c[2], stroke=True)),
            (None, serialize_stroked(c[3])),
        ])

    if name == "locate":
        return wrap_layers([
            (None, serialize_stroked(c[0])),
            (None, serialize_filled_el(c[1], stroke=True)),
            (None, serialize_stroked(c[2])),
        ])

    if name == "more":
        return wrap_layers([(None, serialize_filled_el(el, stroke=True)) for el in c])

    # ── 8. Pure line / open-stroke glyphs (preserve crisp uniform strokes) ──
    layer_list = layers_map.get(name, [None] * len(c))
    if len(layer_list) != len(c):
        raise SystemExit(f"{name}: element count ({len(c)}) != layers.json ({len(layer_list)})")
    return wrap_layers([(layer, serialize_stroked(el)) for layer, el in zip(layer_list, c)])


def main() -> None:
    layers_map: dict[str, list[str | None]] = json.loads(LAYERS_PATH.read_text())
    sources = sorted(p for p in SOURCE_DIR.glob("*.svg") if p.is_file())
    if not sources:
        raise SystemExit(f"No source SVGs found in {SOURCE_DIR}")
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    existing = {p.stem for p in TARGET_DIR.glob("*.svg")}
    source_stems = {p.stem for p in sources}

    prepared: list[tuple[Path, str]] = []
    for src in sources:
        stem = src.stem
        out_svg = build_one(stem, layers_map)
        # Parse check + forbid masks/defs/waivers
        ET.fromstring(out_svg)
        for bad in ("<mask", "<defs", "<style", "transform=", "data-waive-"):
            if bad in out_svg:
                raise SystemExit(f"{stem}: forbidden construct {bad} in filled SVG")
        prepared.append((TARGET_DIR / f"{stem}.svg", out_svg))

    for stale in sorted(existing - source_stems):
        (TARGET_DIR / f"{stale}.svg").unlink()

    for target, out_svg in prepared:
        target.write_text(out_svg)

    sizes = [len(s) for _, s in prepared]
    print(
        f"Synced {len(prepared)} filled icons into {TARGET_DIR.relative_to(ROOT)} "
        f"(median {sorted(sizes)[len(sizes)//2]} B, max {max(sizes)} B)"
    )


if __name__ == "__main__":
    main()
