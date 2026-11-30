"""r13-type refinement passes: outline kinks, component hygiene, weather telemetry,
OpenType feature metadata, and Strata Mono Regular (400) default master.

Every step runs deterministically on the finished r12-type UFO masters before
compilation, keeping all r12-type optical decisions intact while clearing
FontBakery FAILs, interpolation kinks, and cross-face metadata rough edges.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

import ufoLib2
from fontTools.designspaceLib import DesignSpaceDocument, SourceDescriptor
from fontTools.misc.transform import Identity, Transform
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from ufoLib2.objects import Anchor, Component, Contour, Glyph, Point

import lib


# ------------------------------------------------------------------ components

def _is_translation_only(t) -> bool:
    return (
        abs(t[0] - 1.0) < 1e-6
        and abs(t[1]) < 1e-6
        and abs(t[2]) < 1e-6
        and abs(t[3] - 1.0) < 1e-6
    )


def _compose(outer, inner):
    return Transform(*outer).transform(Transform(*inner))


def _is_flattenable_base(base) -> bool:
    return (
        bool(base.components)
        and not base.contours
        and all(_is_translation_only(sc.transformation) for sc in base.components)
    )


def _flatten_nested_in_layer(layer, allowed: set[str] | None = None) -> int:
    """Replace nested pure-component references (A -> B -> C) with direct
    single-level references (A -> C) when all intermediate transforms are
    translations. Keeps WOFF2 small and eliminates nested_components.
    `allowed` restricts which bases B may be flattened through."""
    flattened = 0
    # Resolve iteratively until fixpoint (handles 3+ levels cleanly).
    for _ in range(6):
        changed = False
        for g in layer:
            if not g.components:
                continue
            new_comps = []
            did = False
            for c in g.components:
                base = layer.get(c.baseGlyph)
                if (
                    base is not None
                    and (allowed is None or c.baseGlyph in allowed)
                    and _is_flattenable_base(base)
                    and _is_translation_only(c.transformation)
                ):
                    for sc in base.components:
                        t = _compose(c.transformation, sc.transformation)
                        new_comps.append(Component(sc.baseGlyph, tuple(t)))
                    did = True
                else:
                    new_comps.append(c)
            if did:
                g.clearComponents()
                for nc in new_comps:
                    g.components.append(nc)
                changed = True
                flattened += 1
        if not changed:
            break
    return flattened


def _flatten_nested_all_layers(all_layers) -> int:
    """Flatten nested translation components with one decision per base glyph
    across every layer: a base is flattened through only if it is flattenable
    in every layer that contains it, so parents keep identical component lists
    in all masters."""
    total = 0
    for _ in range(6):
        seen: set[str] = set()
        blocked: set[str] = set()
        for lyr in all_layers:
            for g in lyr:
                seen.add(g.name)
                if not _is_flattenable_base(g):
                    blocked.add(g.name)
        allowed = seen - blocked
        n = sum(_flatten_nested_in_layer(lyr, allowed) for lyr in all_layers)
        total += n
        if not n:
            break
    return total


def _draw_component_decomposed(layer, comp, pen, transform=Identity):
    """Recursively draw a component's contours into `pen`, reversing winding
    when the net 2x2 determinant is negative so flipped components stay CW."""
    base = layer.get(comp.baseGlyph)
    if base is None:
        return
    t = Transform(*transform).transform(Transform(*comp.transformation))
    det = t[0] * t[3] - t[1] * t[2]
    for sub in base.components:
        _draw_component_decomposed(layer, sub, pen, t)
    if base.contours:
        target = ReverseContourPen(pen) if det < 0 else pen
        tpen = TransformPen(target, t)
        for contour in base.contours:
            contour.draw(tpen)


def _has_transformed_component(g) -> bool:
    return any(not _is_translation_only(c.transformation) for c in g.components)


def _has_nested_component(layer, g) -> bool:
    for c in g.components:
        base = layer.get(c.baseGlyph)
        if base is not None and base.components:
            return True
    return False


def _decompose_glyphs(all_layers, names: set[str]) -> None:
    """Fully decompose `names` into contours in every layer (union target set
    keeps point/contour structure identical across masters)."""
    for lyr in all_layers:
        for gname in sorted(names):
            g = lyr.get(gname)
            if g is None or not g.components:
                continue
            comps = list(g.components)
            g.clearComponents()
            pen = g.getPen()
            for c in comps:
                _draw_component_decomposed(lyr, c, pen)


def flatten_and_decompose_components(masters: dict, extra_layer_names: tuple[str, ...] = ()) -> tuple[int, int]:
    """Eliminate all nested and transformed components across every master (and
    any sparse layers such as Serif fade.12 / fade.13) using a unified glyph
    target set so interpolation point/contour structure remains 100% identical.

    Bases first: only glyphs that directly hold a transformed component are
    outlined; parents that merely nested them are then re-flattened into clean
    single-level translation references instead of being outlined too."""
    all_layers = []
    for f in masters.values():
        all_layers.append(f.layers.defaultLayer)
        for lname in extra_layer_names:
            if lname in f.layers:
                all_layers.append(f.layers[lname])

    # Pass 1: flatten pure-translation nested components.
    flat_count = _flatten_nested_all_layers(all_layers)

    # Pass 2: decompose only glyphs that directly contain a transformed component.
    direct_transformed: set[str] = set()
    for lyr in all_layers:
        for g in lyr:
            if g.components and _has_transformed_component(g):
                direct_transformed.add(g.name)
    _decompose_glyphs(all_layers, direct_transformed)

    # Pass 3: parents of now-outlined bases flatten to single-level references.
    flat_count += _flatten_nested_all_layers(all_layers)

    # Pass 4: decompose whatever still nests (e.g. refs to mixed contour+component bases).
    still_nested: set[str] = set()
    for lyr in all_layers:
        for g in lyr:
            if g.components and _has_nested_component(lyr, g):
                still_nested.add(g.name)
    _decompose_glyphs(all_layers, still_nested)

    # Sanity check: verify 0 nested & 0 transformed remain.
    for lyr in all_layers:
        for g in lyr:
            for c in g.components:
                assert _is_translation_only(c.transformation), f'Transformed component remains in {g.name}: {c.baseGlyph}'
                base = lyr.get(c.baseGlyph)
                assert base is None or not base.components, f'Nested component remains in {g.name} -> {c.baseGlyph}'

    return flat_count, len(direct_transformed | still_nested)


# ------------------------------------------------------------------ Strata Sans

def fix_sans_overlaps(masters: dict) -> int:
    """Remove exact overlapping horizontal segment at y=418 between the ? and !
    contours of interrobang (U+203D, and its inverted twin U+2E18) across all
    masters by lifting the buried ! stem base by +2 units inside the ? stem."""
    fixed = 0
    for f in masters.values():
        if 'interrobang' not in f:
            continue
        g = f['interrobang']
        if len(g.contours) >= 2:
            c0_pts = {(round(p.x, 1), round(p.y, 1)) for p in g.contours[0]}
            c1 = g.contours[1]
            moved = False
            for p in c1:
                if (round(p.x, 1), round(p.y, 1)) in c0_pts:
                    p.y += 2
                    moved = True
            if moved:
                fixed += 1
    return fixed


def fix_sans_naming_and_labels(masters: dict, folder: Path) -> None:
    """Standardize Optical Size axis name and cv08/ss09 capitalization."""
    ds_path = folder / 'StrataSans.designspace'
    ds = DesignSpaceDocument.fromfile(ds_path)
    for ax in ds.axes:
        if ax.tag == 'opsz':
            ax.name = 'Optical Size'
    for src in ds.sources:
        if src.location and 'Optical size' in src.location:
            src.location['Optical Size'] = src.location.pop('Optical size')
    for inst in ds.instances:
        if inst.location and 'Optical size' in inst.location:
            inst.location['Optical Size'] = inst.location.pop('Optical size')
        if inst.designLocation and 'Optical size' in inst.designLocation:
            inst.designLocation['Optical Size'] = inst.designLocation.pop('Optical size')
    ds.write(ds_path)

    for f in masters.values():
        fea = f.features.text
        fea = fea.replace('"Upper-case i without serifs"', '"Upper-case I without serifs"')
        fea = fea.replace('"Upper-case i without serif"', '"Upper-case I without serif"')
        f.features.text = fea

    # U+0488 / U+0489 (Cyrillic combining hundred/million thousands signs) are
    # zero-width combining marks; classify them as GDEF marks in every master.
    mark_cps = {0x0488, 0x0489}
    for f in masters.values():
        cats = f.lib.setdefault('public.openTypeCategories', {})
        for name in ('uni0488', 'uni0489'):
            if name in f:
                cats[name] = 'mark'
        for g in f:
            if mark_cps.intersection(g.unicodes):
                cats[g.name] = 'mark'


# ------------------------------------------------------------------ Strata Serif

def _rebalance_handle_along_tangent(contour, pt_idx: int, which: str, target_len: float) -> None:
    """Move an adjacent off-curve handle (`in` = pt_idx-1 or `out` = pt_idx+1)
    to `target_len` along the exact unit vector from the on-curve point,
    preserving tangent direction while eliminating interpolation ratio kinks."""
    n = len(contour)
    on = contour[pt_idx % n]
    h_idx = (pt_idx - 1) % n if which == 'in' else (pt_idx + 1) % n
    h = contour[h_idx]
    dx, dy = h.x - on.x, h.y - on.y
    length = math.hypot(dx, dy)
    if length < 1e-6:
        return
    scale = target_len / length
    h.x = on.x + dx * scale
    h.y = on.y + dy * scale


def fix_serif_kinks(masters: dict) -> dict:
    """Eliminate all 5 inherited Source Serif 4 interpolation kinks in
    `dagger`, `daggerdbl`, and `f.ligalong` (which feeds f_f, f_f_i, f_f_j,
    f_f_l, f_f_t) by harmonizing the extreme Caption Black (m02) handle ratios
    along their existing tangents."""
    report = {}
    m02 = masters['m02']
    m01 = masters['m01']
    m05 = masters['m05']

    # 1. dagger contour 0 pt 6: m02 incoming handle l1=59.6 vs outgoing line l2=36.2 (ratio 1.64 vs ~0.47-0.63)
    if 'dagger' in m02:
        c = m02['dagger'].contours[0]
        on, nxt = c[6], c[7]
        l2 = math.hypot(nxt.x - on.x, nxt.y - on.y)
        _rebalance_handle_along_tangent(c, 6, 'in', l2 * 0.52)
        report['dagger'] = 'm02 c0 pt6 ratio -> 0.52'

    # 2. daggerdbl contour 0 pt 6 & contour 6 pt 14: identical 1.65 ratio outlier in m02
    if 'daggerdbl' in m02:
        for ci, idx in ((0, 6), (6, 14)):
            c = m02['daggerdbl'].contours[ci]
            n = len(c)
            on, nxt = c[idx], c[(idx + 1) % n]
            l2 = math.hypot(nxt.x - on.x, nxt.y - on.y)
            _rebalance_handle_along_tangent(c, idx, 'in', l2 * 0.50)
        report['daggerdbl'] = 'm02 c0 pt6 & c6 pt14 ratio -> 0.50'

    # 3. f.ligalong contour 1 pt 8:
    # In m00/m03/m04, angle ~40 deg, ratio l1/l2 ~1.6-2.2.
    # In m02 (Caption Black), pt 8 sits almost vertical (a1=85.2, a2=90.0) with l1=52.2, l2=5.1 (ratio 10.3, smooth=False).
    # In m01 (Caption Regular), ratio is 18.88 (l1=69.7, l2=3.7).
    # In m08 (Display Black), ratio is 12.42 (l1=55.5, l2=4.5).
    # Setting smooth=True on m02 pt 8, aligning the tiny 5u handle cleanly, and
    # harmonizing the handle ratio across m01/m02/m05/m08 removes both the
    # varLib.interpolatable kink and the FontBakery quadratic f_f_* kinks.
    if 'f.ligalong' in m02:
        for mname, target_ratio in (('m01', 2.4), ('m02', 2.4), ('m05', 2.8), ('m08', 2.8)):
            f = masters[mname]
            c = f['f.ligalong'].contours[1]
            p7, p8, p9 = c[7], c[8], c[9]
            # Use the incoming tangent direction (p7 -> p8) as the canonical smooth tangent
            vx, vy = p8.x - p7.x, p8.y - p7.y
            l1 = math.hypot(vx, vy)
            l2 = math.hypot(p9.x - p8.x, p9.y - p8.y)
            if l1 > 1e-6:
                ux, uy = vx / l1, vy / l1
                if mname == 'm02':
                    # Keep the total arch smooth while moderating l1 and lengthening l2 slightly
                    # so l1/l2 matches m00/m03 (~2.4) without shifting on-curve p8.
                    new_l2 = max(l2, 12.0)
                    new_l1 = min(l1, new_l2 * target_ratio)
                else:
                    new_l2 = max(l2, 14.0)
                    new_l1 = min(l1, new_l2 * target_ratio)
                p7.x, p7.y = p8.x - ux * new_l1, p8.y - uy * new_l1
                p9.x, p9.y = p8.x + ux * new_l2, p8.y + uy * new_l2
                p8.smooth = True
        report['f.ligalong'] = 'm01/m02/m05/m08 c1 pt8 smooth ratio harmonized'

    return report


SERIF_LIGATURES: dict[str, tuple[str, ...]] = {
    'f_f': ('f', 'f'),
    'f_i': ('f', 'i'),
    'f_j': ('f', 'j'),
    'f_l': ('f', 'l'),
    'f_t': ('f', 't'),
    'f_f_i': ('f', 'f', 'i'),
    'f_f_j': ('f', 'f', 'j'),
    'f_f_l': ('f', 'f', 'l'),
    'f_f_t': ('f', 'f', 't'),
}


def add_serif_ligature_carets(masters: dict) -> int:
    """Add proportional optical caret_1 / caret_2 anchors on every Serif liga
    glyph across all masters so fontmake emits a variable GDEF LigCaretList."""
    added = 0
    for f in masters.values():
        for lig_name, parts in SERIF_LIGATURES.items():
            if lig_name not in f:
                continue
            g = f[lig_name]
            widths = [f[p].width for p in parts if p in f]
            if len(widths) != len(parts) or sum(widths) <= 0:
                continue
            total = sum(widths)
            # Remove any existing caret anchors first
            g.anchors = [a for a in g.anchors if not (a.name and a.name.startswith('caret_'))]
            acc = 0.0
            for idx, w in enumerate(widths[:-1], 1):
                acc += w
                cx = round(g.width * (acc / total))
                g.anchors.append(Anchor(x=cx, y=0, name=f'caret_{idx}'))
            added += 1
    return added


def fix_serif_naming(folder: Path) -> None:
    """Align weight 600 spelling from Semibold -> SemiBold across Serif
    designspace instances and STAT feature declarations."""
    ds_path = folder / 'StrataSerif.designspace'
    ds = DesignSpaceDocument.fromfile(ds_path)
    for inst in ds.instances:
        if inst.styleName and 'Semibold' in inst.styleName:
            inst.styleName = inst.styleName.replace('Semibold', 'SemiBold')
        if inst.name and 'Semibold' in inst.name:
            inst.name = inst.name.replace('Semibold', 'SemiBold')
        if inst.postScriptFontName and 'Semibold' in inst.postScriptFontName:
            inst.postScriptFontName = inst.postScriptFontName.replace('Semibold', 'SemiBold')
    ds.write(ds_path)

    for fea_path in sorted(folder.glob('*.ufo/features.fea')):
        txt = fea_path.read_text()
        updated = txt.replace('name "Semibold";', 'name "SemiBold";')
        if updated != txt:
            fea_path.write_text(updated)


# ------------------------------------------------------------------ Strata Mono

MONO_CV_LABELS: dict[str, str] = {
    'cv01': 'Single-story lowercase a',
    'cv02': 'Single-story lowercase g',
    'cv03': 'Lowercase i without serifs',
    'cv04': 'Lowercase i with top serif',
    'cv05': 'Lowercase i with serif and tail',
    'cv06': 'Lowercase i with top serif and curved tail',
    'cv07': 'Lowercase l without serifs',
    'cv08': 'Lowercase l with top serif',
    'cv09': 'Lowercase l with curved tail',
    'cv10': 'Lowercase l with bottom serif',
    'cv11': 'Plain zero',
    'cv12': 'Reverse-slashed zero',
    'cv13': 'Alternate dotted zero',
    'cv14': 'Flat-top 3',
    'cv17': 'Top-aligned tilde',
    'cv18': 'Filled-dot percent sign',
    'cv29': 'Round curly braces',
    'cv30': 'Tall vertical bar',
    'cv31': 'Round parentheses',
}


def fix_mono_features_and_labels(masters: dict) -> tuple[int, int]:
    """Remove invalid ISO 15924 script tags (zinh/zyyy) and populate clean,
    accurate cvParameters UI labels across Strata Mono."""
    tags_removed = 0
    labels_updated = 0
    for f in masters.values():
        fea = f.features.text
        new_fea, n = re.subn(r'^\s*languagesystem\s+(?:zyyy|zinh)\s+dflt;\s*\n?', '', fea, flags=re.M)
        tags_removed += n
        fea = new_fea

        for tag, label in MONO_CV_LABELS.items():
            pat = re.compile(rf'(feature\s+{tag}\s*\{{)(.*?)(\}}\s*{tag};)', re.S)
            m = pat.search(fea)
            if not m:
                continue
            body = m.group(2)
            cv_block = f'\n    cvParameters {{\n        FeatUILabelNameID {{\n            name "{label}";\n        }};\n    }};\n'
            if 'cvParameters' in body:
                new_body = re.sub(
                    r'FeatUILabelNameID\s*\{\s*name\s+"[^"]+";\s*\};',
                    f'FeatUILabelNameID {{\n            name "{label}";\n        }};',
                    body,
                    count=1,
                )
            else:
                new_body = cv_block + body
            if new_body != body:
                fea = fea[:m.start(2)] + new_body + fea[m.end(2):]
                labels_updated += 1
        f.features.text = fea
    return tags_removed, labels_updated


MONO_SUPERSCRIPTS = (
    'zerosuperior', 'onesuperior', 'twosuperior', 'threesuperior',
    'foursuperior', 'fivesuperior', 'sixsuperior', 'sevensuperior',
    'eightsuperior', 'ninesuperior', 'threesuperior.cv14',
)


def fix_mono_superscripts(masters: dict, target_dy: int = 860) -> int:
    """Raise Strata Mono superscript digits from mid-height (dy=639, y/cap 0.45..0.93)
    to true superscript height (dy=860, y/cap 0.62..1.09) matching Strata Sans
    and Strata Serif without altering fraction numerators (*.numr)."""
    moved = 0
    for f in masters.values():
        for gname in MONO_SUPERSCRIPTS:
            if gname not in f:
                continue
            g = f[gname]
            for c in g.components:
                t = list(c.transformation)
                if t[5] != target_dy:
                    t[5] = target_dy
                    c.transformation = tuple(t)
                    moved += 1
    return moved


def fix_mono_overlaps(masters: dict) -> int:
    """Offset the 5 buried duplicate segments in Fira Code ligatures by 1 unit
    inside their filled strokes so FontBakery overlapping_path_segments passes."""
    specs = (
        ('numbersign_question.liga', 2, (3, 4), (1, 1)),
        ('dollar_greater.liga', 3, (0, 1), (1, 0)),
        ('less_dollar.liga', 3, (3, 4), (-1, 0)),
        ('less_dollar_greater.liga', 3, (3, 4), (-1, 0)),
        ('less_dollar_greater.liga', 4, (0, 1), (1, 0)),
    )
    fixed = 0
    for f in masters.values():
        for gname, ci, idxs, (dx, dy) in specs:
            if gname not in f or ci >= len(f[gname].contours):
                continue
            c = f[gname].contours[ci]
            for idx in idxs:
                c[idx].x += dx
                c[idx].y += dy
            fixed += 1
    return fixed


def add_mono_regular_default(masters: dict, folder: Path) -> None:
    """Add an exact linearly interpolated Regular (wght=400) default master
    `StrataMono-m02.ufo` between Light (300) and Bold (700) so Strata Mono
    natively defaults to Regular (400) everywhere like Sans, Rounded, and Serif."""
    import copy
    ds_path = folder / 'StrataMono.designspace'
    ds = DesignSpaceDocument.fromfile(ds_path)
    ax = ds.axes[0]
    mp = dict(ax.map)
    a, b = masters['m00'], masters['m01']
    t = (mp[400] - mp[300]) / (mp[700] - mp[300])

    reg = ufoLib2.Font()
    reg.info = copy.deepcopy(a.info)
    reg.info.styleName = 'Regular'
    reg.info.openTypeOS2WeightClass = 400
    reg.info.postscriptFontName = 'StrataMono-Regular'
    reg.info.styleMapStyleName = 'regular'
    for attr in ('capHeight', 'xHeight', 'ascender', 'descender'):
        va, vb = getattr(a.info, attr), getattr(b.info, attr)
        if va is not None and vb is not None:
            setattr(reg.info, attr, int(round(va + (vb - va) * t)))
    reg.features.text = a.features.text
    reg.groups = copy.deepcopy(a.groups)
    reg.kerning = copy.deepcopy(a.kerning)
    reg.lib = copy.deepcopy(a.lib)

    for gname in a.keys():
        ga, gb = a[gname], b[gname]
        if lib.same_structure(ga, gb):
            ng = lib.lerp_glyph(ga, gb, t)
            ng.unicodes = list(ga.unicodes)
            ng.lib = copy.deepcopy(ga.lib)
            lib.round_glyph(ng)
            reg.layers.defaultLayer.insertGlyph(ng, gname)
        else:
            reg.layers.defaultLayer.insertGlyph(ga.copy(), gname)

    reg_path = folder / 'StrataMono-m02.ufo'
    reg.save(reg_path, overwrite=True)

    ax.default = 400
    for src in ds.sources:
        src.copyLib = False
        src.copyGroups = False
        src.copyFeatures = False
        src.copyInfo = False

    sd = SourceDescriptor()
    sd.filename = reg_path.name
    sd.name = 'Strata Mono Regular'
    sd.familyName = 'Strata Mono'
    sd.styleName = 'Regular'
    sd.location = {'Weight': mp[400]}
    sd.copyLib = True
    sd.copyGroups = True
    sd.copyFeatures = True
    sd.copyInfo = True
    ds.sources.insert(1, sd)
    ds.write(ds_path)
