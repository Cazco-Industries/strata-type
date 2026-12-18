"""Strata Sans: identity, weather numerals and optical spacing.

Masters: m00 (opsz 14, Thin), m01 (32, Thin), m02 (14, Regular, default),
m03 (32, Regular), m04 (14, Black), m05 (32, Black); caption() adds
m06 (8, Thin), m07 (8, Regular) and m08 (8, Black) after run().
"""
import copy
import math
import re
from pathlib import Path
import ufoLib2
from fontTools.designspaceLib import DesignSpaceDocument, SourceDescriptor
from fontTools.misc.transform import Transform
from ufoLib2.objects import Component, Anchor
import lib
import identity
import keys
import optical
from fontTools.pens.statisticsPen import StatisticsPen

TEXT = ['m00', 'm02', 'm04']
DISPLAY = ['m01', 'm03', 'm05']
PARTNER = {'m00': 'm02', 'm01': 'm03', 'm02': 'm00', 'm03': 'm01', 'm04': 'm02', 'm05': 'm03'}
FIGS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
MATH = ['plus', 'minus', 'equal', 'multiply', 'divide', 'plusminus', 'less', 'greater',
        'lessequal', 'greaterequal', 'notequal', 'approxequal', 'logicalnot']
TF_GAIN = 0
# Tabular 1: flag lengthened along its outer edge by this fraction, and
# its foot widened by this factor, so it fills the figure cell.
ONE_TF_FLAG = 0.12
FOOT_GROW = 1.10
# Width factors for the figures that read narrow next to the round zero.
WIDEN = {'zero': 1.04, 'six': 1.035, 'nine': 1.035, 'eight': 1.03, 'three': 1.025,
         'five': 1.03, 'two': 1.03, 'seven': 1.05}
# Second squaring pass on every round (kink-checked): taut, slightly
# superelliptic bowls and figures, the trait the mono carries harder.
TAUT = 0.15
# Spacing per side: open at text size, slightly tight at display size.
TRACK = {'m00': 6, 'm02': 6, 'm04': 6, 'm01': -6, 'm03': -6, 'm05': -6}
# Figures, and the punctuation that separates them, keep their text-size room
# when display tightens: 72 px readings (0123, 30.16) stay open.
NO_TIGHTEN = {'period', 'comma', 'colon', 'semicolon', 'period.tf', 'comma.tf', 'colon.tf', 'semicolon.tf'}


def keeps_room(name):
    return name in NO_TIGHTEN or name.split('.')[0] in FIGS
SEQUENTIAL = {'DZ', 'Dz', 'Dzcaron_', 'dz', 'dzcaron', 'IJ', 'ij', 'LJ', 'Lj', 'lj', 'NJ', 'Nj', 'nj',
              'I.double', 'idotless.double', 'feng', 'feng.1', 'degreecentigrade', 'degreefarenheit',
              'afii10045', 'afii10048', 'Ukcyrillic', 'ljecyrillic', 'njecyrillic', 'exclamdbl'}
FIXED_SPACES = {0x2000, 0x2001, 0x2002, 0x2003, 0x2004, 0x2005, 0x2006, 0x2008, 0x2009, 0x200A,
                0x200B, 0x202F, 0x205F, 0x2007}


def stem(font):
    """Vertical stem of H (left stem width at mid height)."""
    g = font['H']
    xs = sorted(p.x for c in g.contours for p in c.points)
    # H is drawn as one contour: the two smallest distinct x values are the left stem
    ux = sorted(set(round(x) for x in xs))
    return ux[1] - ux[0]


def ink(font, g):
    return lib.bounds(g, font)


# ------------------------------------------------------------------ G

SOURCE_KEY = 'com.strata.source'


def source(g):
    """The upstream glyph that holds this glyph's drawing (outline checks)."""
    return g.lib.get(SOURCE_KEY, g.name)


def swap_alternates(masters, pairs):
    """Exchange the drawings of each (default, alternate) pair in every master;
    components, kerning and groups follow the drawing. Each glyph records the
    upstream glyph its drawing came from (lib key SOURCE_KEY)."""
    swap = {}
    for a, b in pairs:
        swap[a] = b; swap[b] = a
    for f in masters.values():
        for a, b in pairs:
            ga, gb = f[a], f[b]
            sa, sb = source(ga), source(gb)
            ga.lib[SOURCE_KEY], gb.lib[SOURCE_KEY] = sb, sa
            da, db = ga.copy(), gb.copy()
            for dst, src in ((ga, db), (gb, da)):
                dst.clearContours(); dst.clearComponents(); dst.clearAnchors()
                for c in src.contours:
                    dst.contours.append(c)
                for c in src.components:
                    dst.components.append(Component(swap.get(c.baseGlyph, c.baseGlyph), c.transformation))
                for an in src.anchors:
                    dst.anchors.append(an)
                dst.width = src.width
        for gname, members in list(f.groups.items()):
            f.groups[gname] = [swap.get(m, m) for m in members]
        newk = {}
        for (l, r), v in f.kerning.items():
            newk[(swap.get(l, l), swap.get(r, r))] = v
        f.kerning.clear(); f.kerning.update(newk)


def swap_g(masters):
    first = masters['m02']
    pairs = []
    for n in sorted(first.keys()):
        if n.startswith('G') and not n.endswith('.1') and (n + '.1') in first and '.' not in n:
            pairs.append((n, n + '.1'))
    swap_alternates(masters, pairs)
    for f in masters.values():
        if f.features.text:
            f.features.text = f.features.text.replace('name "Capital G with spur";', 'name "Capital G without spur";')
    return [a for a, _ in pairs]


def open_four(masters):
    """The open-top 4 becomes the default four (every size and style of it);
    the closed 4 moves to the alternate."""
    first = masters['m02']
    pairs = []
    for n in sorted(first.keys()):
        if not n.startswith('four') or 'ss01' in n or n.startswith(('fourdots', 'fourth', 'fourfifths', 'fourroman')):
            continue
        for alt in (n + '.ss01', n.replace('four', 'four.ss01', 1)):
            if alt != n and alt in first:
                pairs.append((n, alt))
                break
    swap_alternates(masters, pairs)
    return [a for a, _ in pairs]


def tailed_l(masters):
    """The tailed l becomes the default l (and every accented or styled l
    that has a tailed twin), so l, I and 1 differ in the default cmap. The
    plain l moves to the alternate: cv05 (relabelled "without tail") and
    salt give it. ss02 and ss04 ("Disambiguation") no longer swap the l,
    which would undo the tail; they keep the serifed I and slashed zero."""
    first = masters['m02']
    body = re.search(r'feature cv05 \{(.*?)\} cv05;', first.features.text, re.S).group(1)
    pairs = re.findall(r'sub (\S+) by (\S+);', body)
    assert ('l', 'l.ss02') in pairs, 'cv05 changed'
    names = set(first.keys())
    for a, b in list(pairs):
        if '.' in a:
            continue
        for n in sorted(names):
            if n.startswith(a + '.') and not n.startswith(b):
                alt = b + n[len(a):]
                if alt in names and (n, alt) not in pairs:
                    pairs.append((n, alt))
    swap_alternates(masters, pairs)
    drop = {f'sub {a} by {b};' for a, b in pairs}
    for f in masters.values():
        t = f.features.text.replace('name "Lower-case L with tail";', 'name "Lower-case L without tail";')
        for tag in ('ss02', 'ss04'):
            m = re.search(r'\nfeature %s \{.*?\n\} %s;' % (tag, tag), t, re.S)
            body = '\n'.join(line for line in m.group(0).split('\n') if line.strip() not in drop)
            t = t[:m.start()] + body + t[m.end():]
        f.features.text = t
    return pairs


def six_notch(masters):
    """The straight-stem 6 (and the 9 drawn from it) meets its diagonal
    through a short flat step (two corners about a tenth of a stem apart,
    upstream): a notch in outline views. The step's two points merge into
    one corner at their midpoint, in every master."""
    done = []
    ref = masters['m02']
    for name in ('six',):
        g = ref[name]
        if not g.contours:
            continue
        hits = []
        for ci, c in enumerate(g.contours):
            P = c.points
            n = len(P)
            for i in range(n):
                p, q = P[i], P[(i + 1) % n]
                if p.type in ('curve', 'line') and q.type == 'line' and abs(p.y - q.y) < 1 and 0 < q.x - p.x < 0.2 * stem(ref) \
                        and P[(i - 1) % n].type is None and P[(i + 2) % n].type == 'line':
                    hits.append((ci, i))
        assert len(hits) == 1, f'{name} outline changed'
        ci, i = hits[0]
        for f in masters.values():
            P = f[name].contours[ci].points
            n = len(P)
            p, q = P[i], P[(i + 1) % n]
            p.x = (p.x + q.x) / 2
            p.y = (p.y + q.y) / 2
            del P[(i + 1) % n]
        done.append(name)
    return done


# ------------------------------------------------------------------ t

def slant_t(masters, left=0.35, right=0.08):
    for f in masters.values():
        g = f['_part.t_base']
        c = g.contours[0]
        tops = sorted([p for p in c.points if p.type is not None], key=lambda p: -p.y)[:2]
        tl, tr = sorted(tops, key=lambda p: p.x)
        w = tr.x - tl.x
        tl.y -= left * w
        tr.y += right * w


# ------------------------------------------------------------------ figures

def widen(masters, name, s):
    new = {}
    for m, f in masters.items():
        g, p = f[name], masters[PARTNER[m]][name]
        if not g.contours:
            continue
        b0 = lib.bounds(g)
        vm, vp = stem(f), stem(masters[PARTNER[m]])
        if lib.same_structure(g, p):
            ng = lib.scale_compensated(g, p, s, 1.0, vm, vp)
        else:
            ng = g.copy()
            for c in ng.contours:
                for q in c.points:
                    q.x *= s
        b1 = lib.bounds(ng)
        # keep the left side bearing; grow the advance by the ink growth
        dx = b0[0] - b1[0]
        for c in ng.contours:
            for q in c.points:
                q.x += dx
        new[m] = (ng, (b1[2] - b1[0]) - (b0[2] - b0[0]))
    for m, (ng, grow) in new.items():
        g = masters[m][name]
        g.clearContours()
        for c in ng.contours:
            g.contours.append(c)
        g.width = g.width + grow
    return {m: grow for m, (ng, grow) in new.items()}


def long_flag(g, t):
    """Extend the flag of a one along its own outer edge by fraction t."""
    c = g.contours[0]
    pts = c.points
    xmin = min(p.x for p in pts)
    tips = [i for i, p in enumerate(pts) if p.x == xmin]
    assert len(tips) == 2, 'one outline changed'
    upper = max(tips, key=lambda i: pts[i].y)
    n = len(pts)
    prev = (upper - 1) % n if (upper - 1) % n not in tips else (upper + 1) % n
    dx, dy = pts[upper].x - pts[prev].x, pts[upper].y - pts[prev].y
    for i in tips:
        pts[i].x += t * dx
        pts[i].y += t * dy


def footed_one(f, gt, tf):
    """Tabular 1: flag, stem and a wide foot, so the figure fills its cell.
    The upstream foot is kept (its weight follows the master) and widened;
    the flag is lengthened a little; the whole figure is centred."""
    foot = gt.contours[0]
    off = gt.components[0].transformation[4]
    flat = f['one'].copy(); lib.decompose(f, flat)
    long_flag(flat, ONE_TF_FLAG)
    xs = [p.x for p in foot.points]
    cx = (min(xs) + max(xs)) / 2
    for p in foot.points:
        p.x = cx + (p.x - cx) * FOOT_GROW
    gt.clearComponents()
    lib.copy_contours(flat, gt, Transform(1, 0, 0, 1, off, 0))
    b = lib.bounds(gt)
    lib.shift_glyph(gt, round(tf / 2 - (b[0] + b[2]) / 2))
    gt.width = tf


# Proportional 1: footed like the default (tabular) 1, its foot narrowed to
# this share of the tabular foot, with the sidebearings of the 2 (the other
# figure that stands on a flat foot).
PNUM_FOOT = 0.80


def footed_pnum_one(masters):
    """The proportional 1 takes the default 1's flag, stem and foot (foot
    narrower), so 1 has one shape in both spacings."""
    for f in masters.values():
        src = f['one']
        assert src.contours and not src.components, 'tabular 1 changed'
        g = f[pnum_name('one')]
        foot = src.contours[0]
        xs = [p.x for p in foot.points]
        cx = (min(xs) + max(xs)) / 2
        g.clearContours(); g.clearComponents()
        for k, c in enumerate(src.contours):
            g.contours.append(copy.deepcopy(c))
            if k == 0:
                for p in g.contours[-1].points:
                    p.x = cx + (p.x - cx) * PNUM_FOOT
        two = f[pnum_name('two')]
        bt = lib.bounds(two, f)
        sb = (bt[0] + (two.width - bt[2])) / 2
        b = lib.bounds(g)
        lib.shift_glyph(g, sb - b[0])
        g.width = round(b[2] - b[0] + 2 * sb)
        g.lib[SOURCE_KEY] = source(src)


def numerals(masters):
    growth = {}
    for n, s in WIDEN.items():
        growth[n] = widen(masters, n, s)
    # zero.tf has its own contour; widen and recentre within the new cell.
    tf_old = {m: f['zero.tf'].width for m, f in masters.items()}
    gz = widen(masters, 'zero.tf', WIDEN['zero'])
    for m, f in masters.items():
        tf = tf_old[m] + TF_GAIN
        # zero.tf: widen() kept the lsb and grew the width; recentre in tf
        g = f['zero.tf']
        b = lib.bounds(g)
        cx_old = (b[0] + b[2]) / 2 - gz[m] / 2  # centre before widening
        target = cx_old + TF_GAIN / 2
        lib.shift_glyph(g, target - (b[0] + b[2]) / 2)
        g.width = tf
        for n in FIGS:
            gt = f[n + '.tf']
            if n == 'one':
                footed_one(f, gt, tf)
                continue
            if n not in ('zero',) and gt.components:
                c = gt.components[0]
                if c.baseGlyph == n:
                    grow = growth.get(n, {}).get(m, 0)
                    t = c.transformation
                    off = t[4] + TF_GAIN / 2 - grow / 2
                    if n == 'one':
                        # no foot: centre the 1 on its area centroid
                        pen = StatisticsPen(glyphset=f)
                        f['one'].draw(pen)
                        off = tf / 2 - pen.meanX
                    c.transformation = Transform(1, 0, 0, 1, off, t[5])
            gt.width = tf
        # slashed zeros follow the widened zero
        for zs, base in (('zero.slash', 'zero'), ('zero.tf.slash', 'zero.tf')):
            g = f[zs]
            g.width = f[base].width
            for c in g.components:
                if c.baseGlyph == '_part.zeroslash':
                    bz = lib.bounds(f[base])
                    bs = lib.bounds(f['_part.zeroslash'])
                    t = c.transformation
                    c.transformation = Transform(1, 0, 0, 1, (bz[0] + bz[2]) / 2 - (bs[0] + bs[2]) / 2, t[5])
        # other tabular glyphs keep their offsets and gain the cell growth
        for g in f:
            if g.name.endswith('.tf') and g.width == tf_old[m]:
                for c in g.components:
                    t = c.transformation
                    c.transformation = Transform(t[0], t[1], t[2], t[3], t[4] + TF_GAIN / 2, t[5])
                if g.contours:
                    for cc in g.contours:
                        for q in cc.points:
                            q.x += TF_GAIN / 2
                g.width = tf
        f['figurespace'].width = tf


def math_on_figures(masters):
    for f in masters.values():
        tf = f['zero.tf'].width
        names = [n for n in MATH if n in f]
        moves = {}
        for n in names:
            g = f[n]
            case = f[n + '.case'] if (n + '.case') in f else None
            dy = 0
            if case is not None and case.components and case.components[0].baseGlyph == n:
                dy = case.components[0].transformation[5]
            b = lib.bounds(g, f)
            moves[n] = ((tf - (b[0] + b[2])) / 2, dy)
        for n in names:
            g = f[n]
            dx, dy = moves[n]
            for c in g.contours:
                for q in c.points:
                    q.x += dx; q.y += dy
            for a in g.anchors:
                a.x += dx; a.y += dy
            for c in g.components:
                if c.baseGlyph in moves:
                    bdx, bdy = moves[c.baseGlyph]
                    t = c.transformation
                    c.transformation = Transform(t[0], t[1], t[2], t[3], t[4] + dx - bdx, t[5] + dy - bdy)
                else:
                    t = c.transformation
                    c.transformation = Transform(t[0], t[1], t[2], t[3], t[4] + dx, t[5] + dy)
            g.width = tf
            case = f[n + '.case'] if (n + '.case') in f else None
            if case is not None and case.components and case.components[0].baseGlyph == n:
                case.components[0].transformation = Transform(1, 0, 0, 1, 0, 0)
                case.width = tf
            for alt in (n + '.tf', n + '.case.tf'):
                if alt in f:
                    a = f[alt]
                    for c in a.components:
                        c.transformation = Transform(1, 0, 0, 1, 0, 0)
                    a.width = tf


# ------------------------------------------------------------------ degree

# Degree ring diameter before the weight term (units of 2048). 520 read small
# beside the figures in tables; at 596 the built ring at 400, 16 px is 0.44
# of the figure height, its top 14 units over the figures' top, still clear
# of the figure's shoulder in "72°".
DEG_D = 596
DEG_HEAVY = 150


def degree(masters):
    for m, f in masters.items():
        s = stem(f)
        heavy = (s - 46) / (404 - 46)
        disp = m in DISPLAY
        D = DEG_D + DEG_HEAVY * heavy - (14 if disp else 0)
        tv = max(44, (0.80 - 0.14 * heavy) * s)
        th = tv * 0.92
        top = 1504
        lsb = 72 + 0.12 * s
        rsb = 116 + 0.14 * s
        cx, cy = lsb + D / 2, top - D / 2
        g = f['degree']
        g.clearContours()
        g.contours.append(lib.ellipse(cx, cy, D / 2, D / 2, ccw=True))
        g.contours.append(lib.ellipse(cx, cy, D / 2 - tv, D / 2 - th, ccw=False))
        g.width = lsb + D + rsb
        # composed units: the letter starts close to the ring
        for name, base, gap in (('degreecentigrade', 'C', -40), ('degreefarenheit', 'F', -40)):
            u = f[name]
            u.clearComponents()
            u.components.append(Component('degree', Transform()))
            u.components.append(Component(base, Transform(1, 0, 0, 1, g.width + gap, 0)))
            u.width = g.width + gap + f[base].width


# ------------------------------------------------------------------ optical spacing

def spacing(masters):
    for m, f in masters.items():
        cats = f.lib.get('public.openTypeCategories', {})
        zero_w = {g.name for g in f if g.width < 100 or cats.get(g.name) == 'mark'}
        # how far each glyph's own drawing moves (marks and fixed spaces stay)
        moved = {}
        for g in f:
            if g.name in zero_w or set(g.unicodes) & FIXED_SPACES:
                moved[g.name] = 0
            else:
                moved[g.name] = 0 if (TRACK[m] < 0 and keeps_room(g.name)) else TRACK[m]
        for g in f:
            d = moved[g.name]
            if g.name in zero_w:
                # marks built from spacing parts: undo the parts' own shift
                for c in g.components:
                    t = c.transformation
                    bd = moved[c.baseGlyph]
                    c.transformation = Transform(t[0], t[1], t[2], t[3], t[4] - t[0] * bd, t[5] - t[1] * bd)
                continue
            if set(g.unicodes) & FIXED_SPACES:
                continue
            if not g.contours and not g.components:
                # word spaces open by half the letter step; tabular spaces keep the cell
                g.width += 2 * d if g.name.endswith('.tf') else d
                continue
            for c in g.contours:
                for q in c.points:
                    q.x += d
            for a in g.anchors:
                a.x += d
            seq = g.name in SEQUENTIAL or re.fullmatch(r'[a-z]+roman', g.name or '')
            spacing_comps = sorted([c for c in g.components if c.baseGlyph not in zero_w],
                                   key=lambda c: c.transformation[4])
            for c in g.components:
                t = c.transformation
                bd = moved[c.baseGlyph]
                # the base already moved by bd in its own space
                ax, ay = d - t[0] * bd, -t[1] * bd
                if seq and c in spacing_comps:
                    ax += 2 * d * spacing_comps.index(c)
                c.transformation = Transform(t[0], t[1], t[2], t[3], t[4] + ax, t[5] + ay)
            n_seq = len(spacing_comps) if seq else 1
            g.width += 2 * d * n_seq
        tfw = f['zero.tf'].width
        for n in ('figurespace',):
            f[n].width = tfw
        for n in ('punctuationspace', 'punctuationspace.tf'):
            if n in f:
                f[n].width = f['period.tf'].width


def kern_value(f, a, b):
    """Kerning the font applies to a pair (glyph pairs before group pairs)."""
    ga = [g for g, m in f.groups.items() if g.startswith('public.kern1.') and a in m]
    gb = [g for g, m in f.groups.items() if g.startswith('public.kern2.') and b in m]
    for l, r in [(a, b)] + [(a, y) for y in gb] + [(x, b) for x in ga] + [(x, y) for x in ga for y in gb]:
        if (l, r) in f.kerning:
            return f.kerning[(l, r)]
    return 0


ONE_FLOOR = 1.2
# The default l's that carry the tail (set by tailed_l in run()).
TAILED_L = []


def figure_kerning(masters):
    """Optical kerning around figures, measured per master:
    - figure + degree: the ring sits as far from every figure as from 0
      (the 4's arm no longer runs under the ring), for the default
      (tabular) and the proportional figures;
    - proportional 1 against figures: same white as 0 0, but its stem never
      sits closer to a neighbour than ONE_FLOOR of the 0 0 gap (a lone
      stem matched by area alone jams 012 at display sizes);
    - period and comma between proportional figures never tighten (30.16
      reads as three parts), except after 7 whose arm overhangs. Tabular
      figures do not kern with them at all."""
    for f in masters.values():
        pairs = {}
        prop = [pnum_name(n) for n in FIGS]
        figs = FIGS + [n + '.tf' for n in FIGS]
        pairs.update(optical.degree_kerns(f, figs))
        pairs.update(optical.degree_kerns(f, prop, ref='zero.pnum'))
        one = pnum_name('one')
        ones = [(one, x) for x in prop] + [(x, one) for x in prop if x != one]
        pairs.update(optical.pair_kerns(f, ones, ref=('zero.pnum', 'zero.pnum'), floor=ONE_FLOOR))
        for x in prop:
            for p in ('period', 'comma'):
                if x != pnum_name('seven'):
                    pairs[(x, p)] = max(0, kern_value(f, x, p))
                pairs[(p, x)] = max(0, kern_value(f, p, x))
        for x in FIGS:
            for p in ('period', 'comma'):
                pairs[(x, p)] = 0
                pairs[(p, x)] = 0
        pairs.update(minus_kerns(f))
        pairs.update(l_slash_kerns(f, TAILED_L))
        for k, v in pairs.items():
            f.kerning[k] = v


# ------------------------------------------------------------------ tabular default

# Default glyph -> its tabular twin. After tabular_default() the default
# (cmap) glyph holds the tabular drawing, the twin becomes a reference to it,
# and the proportional drawing moves to pnum_name(default).
TAB_PAIRS = [(n, n + '.tf') for n in FIGS] + [
    ('three.1', 'three.1.tf'), ('one.ss01', 'one.tf.ss01'), ('four.ss01', 'four.tf.ss01'),
    ('six.ss01', 'six.tf.ss01'), ('nine.ss01', 'nine.tf.ss01'), ('zero.slash', 'zero.tf.slash')]


def pnum_name(name):
    if name.endswith('.ss01'):
        return name[:-5] + '.pnum.ss01'
    if name == 'zero.slash':
        return 'zero.pnum.slash'
    return name + '.pnum'


def _fill(dst, src, remap):
    dst.clearContours(); dst.clearComponents(); dst.clearAnchors()
    for c in src.contours:
        dst.contours.append(c)
    for c in src.components:
        dst.components.append(Component(remap(c.baseGlyph), c.transformation))
    for a in src.anchors:
        dst.anchors.append(Anchor(a.x, a.y, a.name))
    dst.width = src.width


# 27.2: the default 3 is the round-top 3 (keys.py). It keeps the advances the
# flat-top 3 had in 27.1 in the text and display masters (the caption masters
# add their own spacing to them), so no proportional, numerator, denominator,
# superior or inferior setting of a 3 moves; the tabular 3 keeps the cell.
# Each drawing is centred in its advance (the difference split between its
# two sides, the shift a whole number of units: the outlines are rounded to
# whole units later, and a fractional shift changes that rounding, which put
# an interpolation kink into Rounded's thin 3); its numerator or inferior
# twin moves with it, and every other composite of it keeps its place.
THREE_ADVANCE = {
    'three.pnum': {'m00': 1227, 'm01': 1103, 'm02': 1303, 'm03': 1224, 'm04': 1402, 'm05': 1298},
    'three.dnom': {'m00': 728, 'm01': 698, 'm02': 802, 'm03': 746, 'm04': 821, 'm05': 764},
    'three.numr': {'m00': 728, 'm01': 698, 'm02': 802, 'm03': 746, 'm04': 821, 'm05': 764},
    'three.sups': {'m00': 848, 'm01': 748, 'm02': 929, 'm03': 810, 'm04': 1029, 'm05': 833},
    'three.subs': {'m00': 848, 'm01': 748, 'm02': 929, 'm03': 810, 'm04': 1029, 'm05': 833},
}
THREE_TWIN = {'three.numr': 'three.dnom', 'three.subs': 'three.sups'}


def keep_three_advances(masters):
    """Set THREE_ADVANCE after tabular_default. Returns each drawing's
    shift per master."""
    out = {}
    for m, f in masters.items():
        dx = {}
        for name, widths in THREE_ADVANCE.items():
            g = f[name]
            twin = THREE_TWIN.get(name)
            if twin is None:
                assert g.contours and not g.components, f'{name} changed'
                d = round((widths[m] - g.width) / 2)
                lib.shift_glyph(g, d)
                dx[name] = d
            else:
                assert not g.contours and [c.baseGlyph for c in g.components] == [twin], f'{name} changed'
                for a in g.anchors:
                    a.x += dx[twin]
            g.width = widths[m]
        for g in f:
            if g.name in THREE_ADVANCE:
                continue
            for c in g.components:
                if c.baseGlyph in dx:
                    t = c.transformation
                    d = dx[c.baseGlyph]
                    c.transformation = Transform(t[0], t[1], t[2], t[3], t[4] - t[0] * d, t[5] - t[1] * d)
        out[m] = {n: round(d, 1) for n, d in dx.items()}
    return out


def tabular_default(masters):
    """Tabular figures become the default (cmap) figures; proportional
    figures move to new `.pnum` glyphs selected by `pnum`.

    Every feature rule that runs after `pnum` in the lookup order and takes a
    default figure gets the same rule for its `.pnum` glyph, so slashed zero,
    the stylistic sets and the character variants work in both spacings.
    Composites elsewhere (circled, squared, letters drawn from figures) keep
    the proportional drawing; kerning and kerning groups of the proportional
    figures move with them; the default figures take the tabular kerning."""
    defaults = {d for d, _ in TAB_PAIRS}
    tabs = {t: d for d, t in TAB_PAIRS}
    pmap = {d: pnum_name(d) for d in defaults}
    for f in masters.values():
        assert all(d in f and t in f for d, t in TAB_PAIRS), 'figure set changed'
        assert not any(p in f for p in pmap.values()), 'pnum glyphs already present'
        old = {n: f[n].copy() for n in list(defaults) + list(tabs)}
        # 1. proportional drawings into the new glyphs
        for d, p in sorted(pmap.items()):
            g = f.newGlyph(p)
            _fill(g, old[d], lambda b: pmap.get(b, b))
            g.lib[SOURCE_KEY] = source(old[d])
        # 2. defaults take the tabular drawings
        for d, t in TAB_PAIRS:
            _fill(f[d], old[t], lambda b: pmap[b] if b in defaults else tabs.get(b, b))
            f[d].lib[SOURCE_KEY] = source(old[t]) if old[t].contours else source(old[d])
        # 3. tabular twins are references to the defaults
        for d, t in TAB_PAIRS:
            g = f[t]
            g.clearContours(); g.clearComponents(); g.clearAnchors()
            g.components.append(Component(d, Transform()))
            for a in f[d].anchors:
                g.anchors.append(Anchor(a.x, a.y, a.name))
            g.width = f[d].width
        # 4. composites elsewhere keep the proportional figures
        own = defaults | set(tabs) | set(pmap.values())
        for g in f:
            if g.name in own:
                continue
            for c in g.components:
                if c.baseGlyph in defaults:
                    c.baseGlyph = pmap[c.baseGlyph]
        # 5. kerning: proportional pairs move; defaults take the tabular pairs
        for gname, members in list(f.groups.items()):
            f.groups[gname] = [pmap.get(m, m) for m in members]
        newk = {}
        for (l, r), v in f.kerning.items():
            newk[(pmap.get(l, l), pmap.get(r, r))] = v
        for (l, r), v in list(newk.items()):
            if l in tabs or r in tabs:
                newk[(tabs.get(l, l), tabs.get(r, r))] = v
        f.kerning.clear(); f.kerning.update(newk)
        # 6. glyph order, categories, production names
        order = f.lib.get('public.glyphOrder')
        if order is not None:
            for d in sorted(defaults, key=order.index):
                order.insert(order.index(d) + 1, pmap[d])
        cats = f.lib.get('public.openTypeCategories')
        if cats is not None:
            for d, p in pmap.items():
                if d in cats:
                    cats[p] = cats[d]
        ps = f.lib.get('public.postscriptNames')
        if ps is not None:
            for p in pmap.values():
                ps[p] = p
        f.features.text = tabular_features(f.features.text, pmap)


def tabular_features(text, pmap):
    start = text.index('\nfeature pnum {')
    end = text.index('} pnum;', start)
    head, pnum, tail = text[:start], text[start:end], text[end:]
    # pnum: tabular twins and defaults both go to the proportional glyphs
    def prop(mt):
        a, b = mt.group(2), mt.group(3)
        if b in pmap:
            return f'{mt.group(1)}sub {a} by {pmap[b]};\n{mt.group(1)}sub {b} by {pmap[b]};'
        return mt.group(0)
    pnum = re.sub(r'^(\s*)sub (\S+) by (\S+);$', prop, pnum, flags=re.M)
    missing = [b for b in pmap if f'sub {b} by {pmap[b]};' not in pnum]
    # a default with no tabular rule in pnum (none expected) still gets one
    if missing:
        pnum = pnum.rstrip() + '\n' + ''.join(f'    sub {b} by {pmap[b]};\n' for b in sorted(missing))
    # later features: the same rule for the proportional figure
    def later(mt):
        a, b = mt.group(2), mt.group(3)
        if a not in pmap:
            return mt.group(0)
        return f'{mt.group(0)}\n{mt.group(1)}sub {pmap[a]} by {pmap.get(b, b)};'
    tail = re.sub(r'^(\s*)sub (\S+) by (\S+);$', later, tail, flags=re.M)
    figs = '[zero one two three four five six seven eight nine]'
    tail = tail.replace(figs, figs[:-1] + ' ' + ' '.join(pmap[n] for n in FIGS) + ']')
    # contextual classes that list figures also list the proportional ones
    numeral = re.search(r'^@Numeral = \[([^\]]*)\];', head, flags=re.M)
    assert numeral, '@Numeral class changed'
    extra = [pmap[m] for m in numeral.group(1).split() if m in pmap]
    head = head[:numeral.end(1)] + ' ' + ' '.join(extra) + head[numeral.end(1):]
    return head + pnum + tail


def display_finer(masters, t=0.08):
    """Display Regular a touch finer: move m03 toward m01."""
    a, b = masters['m03'], masters['m01']
    for g in list(a):
        if g.name in b and lib.same_structure(g, b[g.name]):
            ng = lib.lerp_glyph(g, b[g.name], t)
            g.clearContours()
            for c in ng.contours:
                g.contours.append(c)
            for ca, cn in zip(g.components, ng.components):
                ca.transformation = cn.transformation
            for aa, an in zip(g.anchors, ng.anchors):
                aa.x, aa.y = an.x, an.y
            g.width = ng.width


def display_black(masters):
    """Display Black re-mixed toward display Regular until Black carries the
    same ink relative to Regular as at text size, so a weight step darkens
    display and text alike (the finer display Regular otherwise made display
    steps about a quarter larger)."""
    upm = masters['m02'].info.unitsPerEm
    ink = {m: lib.ink(*lib.sample_glyphs(masters[m], lib.INK_SAMPLE), upm) for m in ('m02', 'm03', 'm04', 'm05')}
    target = ink['m03'] * ink['m04'] / ink['m02']
    a, b = masters['m05'], masters['m03']
    sample, counts = lib.sample_glyphs(a, lib.INK_SAMPLE)
    other, _ = lib.sample_glyphs(b, lib.INK_SAMPLE)

    def at(k):
        return lib.ink({n: lib.lerp_glyph(g, other[n], k) for n, g in sample.items()}, counts, upm)
    lo, hi = 0.0, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if at(mid) > target:
            lo = mid
        else:
            hi = mid
    k = (lo + hi) / 2
    for g in list(a):
        if g.name in b and lib.same_structure(g, b[g.name]):
            ng = lib.lerp_glyph(g, b[g.name], k)
            g.clearContours()
            for c in ng.contours:
                g.contours.append(c)
            for ca, cn in zip(g.components, ng.components):
                ca.transformation = cn.transformation
            for aa, an in zip(g.anchors, ng.anchors):
                aa.x, aa.y = an.x, an.y
            g.width = ng.width
    return round(k, 3)


def weight_map(folder):
    """Write lib.SANS_WGHT_MAP into the designspace weight axis; named
    instances keep their user weights."""
    path = Path(folder) / 'StrataSans.designspace'
    ds = DesignSpaceDocument.fromfile(path)
    ax = next(a for a in ds.axes if a.tag == 'wght')
    old = sorted((float(i), float(o)) for i, o in ax.map)
    ax.map = list(lib.SANS_WGHT_MAP)
    for inst in ds.instances:
        loc = inst.designLocation
        if 'Weight' in loc:
            user = lib.inverse_piecewise(loc['Weight'], old)
            loc['Weight'] = lib.piecewise(user, lib.SANS_WGHT_MAP)
    ds.write(path)


def soft_hyphen(masters):
    for f in masters.values():
        h = f['hyphen']
        if 0xAD not in h.unicodes:
            h.unicodes = list(h.unicodes) + [0xAD]


# ------------------------------------------------------------------ I with bars

# The serifed I (the upstream `I.1`, with bars) becomes the default I and
# every Latin I that has a serifed twin, so I, l and 1 differ at the top and
# bottom at 9-13 px. The bare I moves to the alternate: cv08 (relabelled),
# salt and the new ss09 give it; ss02/ss04 stop swapping the I (that would
# now remove the bars). Composites outside those pairs (IJ, roman numerals,
# circled and squared forms) keep the bare I. The bars are shortened to
# I_BAR of their upstream reach beyond the stem: short bars, so capitals
# strings ("NNW", "THU", "IN") stay compact.
I_BAR = 0.62
SS_BARE_I = 'ss09'


def _latin(f, name):
    """True when the glyph's base character is Latin."""
    base = name.split('.')[0]
    us = f[base].unicodes if base in f else []
    return bool(us) and all(u < 0x250 or 0x1E00 <= u < 0x1F00 for u in us)


def serifed_i(masters):
    first = masters['m02']
    text = first.features.text
    body = re.search(r'feature cv08 \{(.*?)\} cv08;', text, re.S).group(1)
    pairs = [(a, b) for a, b in re.findall(r'sub (\S+) by (\S+);', body)
             if a.startswith('I') and _latin(first, a) and b in first]
    assert ('I', 'I.1') in pairs, 'cv08 changed'
    swap_alternates(masters, pairs)
    defaults = {a for a, _ in pairs}
    alt = dict(pairs)
    drop = {f'sub {a} by {b};' for a, b in pairs}
    for f in masters.values():
        # composites outside the pairs keep the bare drawing
        for g in f:
            if g.name in defaults or g.name in alt.values():
                continue
            for c in g.components:
                if c.baseGlyph in alt:
                    c.baseGlyph = alt[c.baseGlyph]
        t = f.features.text.replace('name "Upper-case i with serif";', 'name "Upper-case i without serif";')
        for tag in ('ss02', 'ss04'):
            m = re.search(r'\nfeature %s \{.*?\n\} %s;' % (tag, tag), t, re.S)
            kept = '\n'.join(line for line in m.group(0).split('\n') if line.strip() not in drop)
            t = t[:m.start()] + kept + t[m.end():]
        assert f'feature {SS_BARE_I} ' not in t, f'{SS_BARE_I} already defined'
        end = t.index('} ss08;') + len('} ss08;')
        ss = (f'\n\nfeature {SS_BARE_I} {{\n    featureNames {{\n        name "Upper-case i without serifs";\n    }};\n'
              + ''.join(f'    sub {a} by {b};\n' for a, b in pairs) + f'}} {SS_BARE_I};\n')
        t = t[:end] + ss + t[end:]
        f.features.text = t
    return pairs


def short_i_bars(masters, pairs):
    """Shorten the I's bars to I_BAR of their reach beyond the stem, on both
    sides; the glyph keeps its sidebearings and the accented I's follow."""
    defaults = {a for a, _ in pairs}
    out = {}
    for m, f in masters.items():
        g = f['I']
        assert len(g.contours) == 1 and not g.components, 'I changed'
        P = g.contours[0].points
        assert len(P) == 12 and all(p.type == 'line' for p in P), 'I changed'
        xs = sorted(set(p.x for p in P))
        assert len(xs) == 4, 'I changed'
        x0, s0, s1, x1 = xs
        d = round((1 - I_BAR) * min(s0 - x0, x1 - s1))
        for p in P:
            if p.x == x0:
                p.x += d
            elif p.x == x1:
                p.x -= d
        lib.shift_glyph(g, -d)
        g.width -= 2 * d
        for h in f:
            if h.name == 'I' or h.name not in defaults:
                continue
            # the base is the I or another accented I (which moves itself)
            base = [c for c in h.components if c.baseGlyph == 'I' or c.baseGlyph in defaults]
            assert len(base) == 1 and not h.contours, h.name
            for c in h.components:
                t = c.transformation
                if c is not base[0]:
                    c.transformation = Transform(t[0], t[1], t[2], t[3], t[4] - d, t[5])
            for a in h.anchors:
                a.x -= d
            h.width -= 2 * d
        out[m] = d
    return out


# ------------------------------------------------------------------ numeral punctuation

# Colon between figures (3:45, 18:30): the case colon's dots grown by
# COLON_DOT about their centres, set COLON_SPREAD further apart about the
# figures' middle, with COLON_ROOM times the case colon's sidebearings.
# A calt lookup after the case rules picks it between two figures.
COLON_DOT = 1.20
COLON_SPREAD = 1.08
COLON_ROOM = 1.45
FIG_COLON = 'colon.fig'
FIG_HYPHEN = 'hyphen.fig'
FIG_PUNCT = """
    # figures: a larger colon with more room between two figures (3:45,
    # 18:30); between two figures a shorter, lower hyphen, so a range
    # (10-12) never reads as a minus
    lookup figure_punct {
        sub @Numeral [colon colon.case]' @Numeral by colon.fig;
        sub @Numeral [hyphen hyphen.case]' @Numeral by hyphen.fig;
    } figure_punct;
"""
# Hyphen between figures (10-12): the hyphen's bar shortened to HYPHEN_FIG
# of the minus's length (each end in by the same amount, the advance shorter
# by the cut, sidebearings kept) and centred on half the x-height. Beside a
# minus, which sits on the figures' middle, it differs by length and height.
HYPHEN_FIG = 0.58


def _new_fig_glyph(f, name, after, source):
    g = f.newGlyph(name) if name not in f else f[name]
    g.clearContours(); g.clearComponents(); g.clearAnchors()
    g.lib[SOURCE_KEY] = source
    order = f.lib.get('public.glyphOrder')
    if order is not None and name not in order:
        order.insert(order.index(after) + 1, name)
    cats = f.lib.get('public.openTypeCategories')
    if cats is not None:
        cats[name] = 'base'
    names = f.lib.get('public.postscriptNames')
    if names is not None:
        names[name] = name
    return g


def hyphen_fig(masters):
    out = {}
    for m, f in masters.items():
        src = f['hyphen'].copy()
        lib.decompose(f, src)
        b = lib.bounds(src)
        bm = lib.bounds(f['minus'], f)
        cut = max(0.0, ((b[2] - b[0]) - HYPHEN_FIG * (bm[2] - bm[0])) / 2)
        mx, dy = (b[0] + b[2]) / 2, f.info.xHeight / 2 - (b[1] + b[3]) / 2
        g = _new_fig_glyph(f, FIG_HYPHEN, 'hyphen', 'hyphen')
        for c in src.contours:
            for p in c.points:
                p.x += (cut if p.x < mx else -cut) - cut
                p.y += dy
            g.contours.append(c)
        g.width = round(f['hyphen'].width - 2 * cut)
        lib.round_glyph(g)
        out[m] = (round(cut), round(dy))
    return out


def colon_fig(masters):
    for f in masters.values():
        src = f['colon.case'].copy()
        lib.decompose(f, src)
        assert len(src.contours) == 2, 'colon changed'
        bh = lib.bounds(f['H'])
        mid = (bh[1] + bh[3]) / 2
        b0 = lib.bounds(src)
        g = _new_fig_glyph(f, FIG_COLON, 'colon.case', 'colon')
        for c in src.contours:
            xs = [p.x for p in c.points]; ys = [p.y for p in c.points]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            ny = mid + (cy - mid) * COLON_SPREAD
            for p in c.points:
                p.x = cx + (p.x - cx) * COLON_DOT
                p.y = ny + (p.y - cy) * COLON_DOT
            g.contours.append(c)
        b = lib.bounds(g)
        lsb = b0[0] * COLON_ROOM
        rsb = (f['colon.case'].width - b0[2]) * COLON_ROOM
        lib.shift_glyph(g, lsb - b[0])
        g.width = round(lsb + (b[2] - b[0]) + rsb)
        lib.round_glyph(g)
        t = f.features.text
        end = t.index('\n} calt;')
        f.features.text = t[:end] + FIG_PUNCT.rstrip('\n') + t[end:]


# Minus before a figure ("-3" with a true minus): the bar's end sits as far
# from the figure's ink as tabular figures sit from each other. The target
# is the median ink gap (bounding box to bounding box, kerning included) of
# the tabular pairs in MINUS_PAIRS, measured per master, so it holds at
# every size. A floor, not the target: the figure's nearest ink, in any
# direction over the figure's full height, never comes closer than
# MINUS_FLOOR of the 0 0 gap (the 5's top bar and the 1's flag reach over
# the bar's end). Advances are unchanged (tabular figures stay one width);
# Rounded copies the pairs.
MINUS_PAIRS = (('seven', 'two'), ('three', 'zero'), ('one', 'zero'), ('one', 'eight'), ('six', 'nine'))
MINUS_FLOOR = 0.60
MINUSES = ('minus', 'minus.case', 'minus.tf', 'minus.case.tf')


def figure_gap(f):
    """Median ink gap between the tabular figures of MINUS_PAIRS."""
    import optical
    gaps = sorted(optical.bbox_gap(f, a, b) + kern_value(f, a, b) for a, b in MINUS_PAIRS)
    return gaps[len(gaps) // 2]


def minus_kerns(f):
    import optical
    ref = optical.bbox_gap(f, 'zero', 'zero')
    target = figure_gap(f)
    figs = FIGS + [pnum_name(n) for n in FIGS]
    out = {}
    for mn in MINUSES:
        if mn not in f:
            continue
        bm = lib.bounds(f[mn], f)
        lo, hi = bm[1] - 0.6 * f.info.capHeight, bm[3] + 0.6 * f.info.capHeight
        for x in figs:
            k = target - optical.bbox_gap(f, mn, x)
            for _ in range(4):
                d = _nearest(f, mn, x, f[mn].width + k, (lo, hi))
                if d is None or d >= MINUS_FLOOR * ref - 0.5:
                    break
                k += MINUS_FLOOR * ref - d
            out[(mn, x)] = round(k)
    return out


# The tailed l's tail ran into a following slash at 13 px (1.0 px of
# white at Regular). Each tailed l is kerned against the slash until the
# nearest white between the two outlines (measured in any direction, not
# only across) reaches L_SLASH_EM of the em plus L_SLASH of the stem:
# about 1.65 px at 13 px in the Regular.
L_SLASH_EM = 0.085
L_SLASH = 0.45


def _nearest(f, a, b, dx, band=None):
    """Nearest distance between a's right profile and b's left profile
    (b moved right by dx), sampled over band (default: the lower of the two
    bottoms to the x-height)."""
    ga, gb = f[a], f[b]
    ba, bb = lib.bounds(ga, f), lib.bounds(gb, f)
    lo, hi = band or (min(ba[1], bb[1]), f.info.xHeight)
    ys = [lo + (hi - lo) * i / 120 for i in range(121)]
    ra = [(y, xs[-1]) for y in ys for xs in [lib.crossings(ga, y, f)] if xs]
    lb = [(y, xs[0] + dx) for y in ys for xs in [lib.crossings(gb, y, f)] if xs]
    if not ra or not lb:
        return None
    return min(math.hypot(xl - xr, yl - yr) for yr, xr in ra for yl, xl in lb)


def l_slash_kerns(f, tailed):
    out = {}
    target = L_SLASH_EM * f.info.unitsPerEm + L_SLASH * stem(f)
    for name in tailed:
        if name not in f:
            continue
        k = kern_value(f, name, 'slash')
        for _ in range(4):
            d = _nearest(f, name, 'slash', f[name].width + k)
            if d is None or d >= target - 0.5:
                break
            k += target - d
        if k != kern_value(f, name, 'slash'):
            out[(name, 'slash')] = round(k)
    return out


def run(masters):
    display_finer(masters)
    print('sans display Black re-mixed toward display Regular by', display_black(masters))
    swap_g(masters)
    open_four(masters)
    tl = tailed_l(masters)
    TAILED_L[:] = [a for a, _ in tl]
    print('sans tailed l pairs', len(tl), flush=True)
    ip = serifed_i(masters)
    print('sans serifed I pairs', len(ip), flush=True)
    print('sans I bars shortened by', short_i_bars(masters, ip), flush=True)
    keys.sans(masters, swap_alternates)
    print('sans 6 step merged', six_notch(masters), flush=True)
    slant_t(masters)
    identity.terminals(masters, identity.eligible(masters['m02']) + ['_part.t_base', '_part.f_base'])
    identity.y_tail(masters)
    identity.r_leg(masters)
    identity.rounds(masters)
    print('sans taut rounds', identity.rounds(masters, alpha=TAUT), flush=True)
    keys.sans_shapes(masters)
    numerals(masters)
    math_on_figures(masters)
    degree(masters)
    spacing(masters)
    tabular_default(masters)
    print('sans 3 advances kept (drawing shift per master)', keep_three_advances(masters), flush=True)
    footed_pnum_one(masters)
    figure_kerning(masters)
    colon_fig(masters)
    print('sans figure hyphen (cut, drop) per master', hyphen_fig(masters), flush=True)
    soft_hyphen(masters)
    for f in masters.values():
        for g in f:
            lib.round_glyph(g)
    lib.set_metrics(list(masters.values()), 2048)


# ------------------------------------------------------------------ caption masters

# Caption masters (opsz 8), for 8-13 px text: the finished text masters with
# heavier vertical stems and looser spacing, so small text keeps a dark core
# instead of turning into grey edges. The Regular stem gains CAPTION_STEM
# units; Thin and Black gain what keeps the text masters' ink progression
# (ink of the sample relative to Regular), so weights step evenly at every
# size. Every glyph opens by half its stem gain plus CAPTION_TRACK per side.
CAPTION = {'m06': ('m00', 100), 'm07': ('m02', 400), 'm08': ('m04', 900)}
CAPTION_STEM = 44
CAPTION_TRACK = 24
# Drawn boxes, not strokes: emboldening closes their small counters.
CAPTION_KEEP = {'.notdef'}
CAPTION_OPSZ = 8
CAPTION_STYLE = {100: 'Caption Thin', 400: 'Caption', 900: 'Caption Black'}
# Rounded reads each caption master's stem gain from this lib key.
STEM_KEY = 'com.strata.captionStemGain'


def caption(folder):
    folder = Path(folder)
    src = {t: ufoLib2.Font.open(folder / f'StrataSans-{t}.ufo', lazy=False) for t, _ in CAPTION.values()}
    upm = src['m02'].info.unitsPerEm
    samples = {t: lib.sample_glyphs(f, lib.INK_SAMPLE) for t, f in src.items()}
    ink_text = {t: lib.ink(*samples[t], upm) for t in src}
    reg = lib.ink(*samples['m02'], upm, CAPTION_STEM)
    bold = {}
    for c, (t, _) in CAPTION.items():
        bold[c] = CAPTION_STEM if t == 'm02' else lib.solve_bold(*samples[t], upm, reg * ink_text[t] / ink_text['m02'])
    for c, (t, w) in CAPTION.items():
        f = src[t]
        for g in f:
            if g.name not in CAPTION_KEEP:
                lib.embolden(g, bold[c])
        TRACK[c] = bold[c] / 2 + CAPTION_TRACK
        spacing({c: f})
        for g in f:
            lib.round_glyph(g)
        f.info.styleName = CAPTION_STYLE[w]
        f.info.postscriptFontName = 'StrataSans-' + CAPTION_STYLE[w].replace(' ', '')
        f.lib[STEM_KEY] = round(bold[c], 2)
        f.save(folder / f'StrataSans-{c}.ufo', overwrite=True)
    path = folder / 'StrataSans.designspace'
    ds = DesignSpaceDocument.fromfile(path)
    next(a for a in ds.axes if a.tag == 'opsz').minimum = CAPTION_OPSZ
    for c, (t, w) in CAPTION.items():
        sd = SourceDescriptor()
        sd.filename = f'StrataSans-{c}.ufo'
        sd.path = str(folder / sd.filename)
        sd.name = 'Strata Sans ' + CAPTION_STYLE[w]
        sd.familyName, sd.styleName = 'Strata Sans', CAPTION_STYLE[w]
        sd.location = {'Optical size': CAPTION_OPSZ, 'Weight': w}
        ds.addSource(sd)
    ds.write(path)
    return {c: round(b, 1) for c, b in bold.items()}
