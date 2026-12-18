"""Strata Sans Rounded: the Regular sans skeleton, only rounded.

Rounded is the finished sans, glyph for glyph, with round ends, corners and
joins and nothing else changed: the same construction, figure shapes,
key-letter transforms (tailed l, round-top 3, upright 5, open 4,
straight-stem 6 and 9, footed 1, axis-cut terminals), advances and kerning. It covers Basic Latin
(U+0020-U+007E) and the weather and air-quality telemetry set: degrees,
degF and degC, % and per mille, minus, plus-minus, times and divide, micro
(ug/m3), primes for coordinates, the superscripts 0-9 (for m2, m3 and
exponents), the figure, en and em dashes, bullet, middle dot and ellipsis,
the precomposed thirds, quarters, halves and eighths, the fraction slash,
the ten wind and trend arrows, and the figure, punctuation, thin and
no-break spaces. With them come the sans's proportional figures (`pnum`),
its numerator and denominator figures (`numr`, `dnom`, and `frac`, so
"1/2", "5/16" and "7/8" with U+2044 compose as in the sans), its case forms
(`case`, and the `calt` rules that pick them between figures and capitals,
so "18:30" takes the raised colon in both faces), and the sans's kerning
groups and pairs for these glyphs. Any string in this set sets the same
width in both faces.

The rounding is a round pen: on the Regular master, every corner that
turns by 28 degrees or more is found once, and every master fillets the
same corners with radii in its own stems: R_CONVEX on outer corners,
R_TURN on the inside of a stroke's turn, R_CONCAVE on joins, and a stroke
end shorter than TERMINAL stems becomes a full semicircle. A fillet never reaches more than MAX_CUT
stems along either side, so acute points (A, V, W, the 4's apex) keep their
place, and a corner that turns back by more than CUSP degrees (the crotch
where the 6's and 9's straight stems leave the bowl) keeps its point. The
arrows keep the points of their shaft-to-head joins and round their tips
with a small pen (ARROWS, ARROW_TIP). Curves are not touched: a round figure such as 0 is the sans's 0.

Every master (text, display and caption) is rounded from the sans master
of the same name (the caption masters from the sans's emboldened caption
outlines, so a small figure's short strokes keep their direction), so
Rounded's ink and spacing follow the sans display drawings at 40-96 px.
The pen's radii are set per optical size class and weight (SIZE, WEIGHT,
R_CONVEX, R_TURN, R_CONCAVE, MAX_CUT) in each master's own stems; a glyph
whose fillets would kink at the full pen takes the first smaller pen in
PEN_STEPS that clears.
Where a glyph's fillets would kink between masters (on the cubic outlines
or on their quadratic conversion in the built font), or would leave a kink
in one master's outline that its sans master lacks, the curve cuts move
part of the way toward the curve points the Regular uses (the smallest
shares, text masters first, that clear both). Each master takes the
sans's glyph categories, so spacing accents with attaching anchors stay
base glyphs.
"""
import math
import re
import shutil
from pathlib import Path
import pathops
import ufoLib2
from ufoLib2.objects import Font
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
import lib
import sans

MASTERS = {'m00': (14, 100), 'm01': (32, 100), 'm02': (14, 400),
           'm03': (32, 400), 'm04': (14, 900), 'm05': (32, 900),
           'm06': (8, 100), 'm07': (8, 400), 'm08': (8, 900)}
REF = 'm02'
TEXT = ('m00', 'm02', 'm04')
# display masters -> the text master of the same weight
DISPLAY = {'m01': 'm00', 'm03': 'm02', 'm05': 'm04'}
# Caption masters are rounded from the sans caption masters (Thin, Regular, Black).
CAPTION = ('m06', 'm07', 'm08')
FIGS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
# Round pen, in stems of each master, per size class and weight: outer
# corners (R_CONVEX), the inside of a stroke's turn (R_TURN), joins where a
# bar meets a stem (R_CONCAVE), the longest reach of a fillet along either
# side (MAX_CUT); a stroke end under TERMINAL stems becomes a semicircle.
# Thin and Regular take a concentric pen: the turn's inside radius is the
# outer radius less one stem, so a stroke keeps its width round a corner.
#
# r9 (Rounded distinct at 24 px): r6-r8 used one pen for every optical size
# (Regular 1.70 outside, Black 0.60), and at 24 px Rounded read as the
# sans: its stroke ends were already full semicircles (every end in the
# strip is 1.43 stems or less, under TERMINAL), so only the outer corners
# can grow. The text masters (opsz 14) carry the skeleton gate, which allows
# only a little more: Regular 1.73 and Black 0.80 put the largest displaced
# region at 3.80 (400, the G) and 3.63 (900, the G), under 4.0; Regular 1.76
# reaches 4.00 and Black 0.95 reaches 5.45. The display masters (opsz 32)
# take a much larger pen: 24 px text sits at opsz 24, 0.56 of the way to
# them, and at 48 px it is the display pen alone. The F's and P's outer
# corners go from 3.5 to 4.8 and 4.1 px at 24 px Regular, and from 2.9 to
# 4.8 and 4.2 px at Bold. Display Black stays at 1.4 with a reach of 1.8: a
# longer reach (2.2) used up the P's, B's and R's top lines in the Black
# display master, and since line ends are planned once for every master,
# the text masters then lost those lines too (displaced region 5.5). Caption
# masters follow the text pen. Joins keep r8's radii: a concentric pen at
# joins (2.0 stems in the display masters) webbed the H's bar and the F's
# middle arm at 48 px.
WEIGHT = {'m00': 'thin', 'm01': 'thin', 'm06': 'thin', 'm02': 'regular', 'm03': 'regular', 'm07': 'regular',
          'm04': 'black', 'm05': 'black', 'm08': 'black'}
SIZE = {**{m: 'text' for m in TEXT}, **{m: 'display' for m in DISPLAY}, **{m: 'caption' for m in CAPTION}}
_TEXT_PEN = {'thin': 2.00, 'regular': 1.73, 'black': 0.80}
_TEXT_TURN = {'thin': 1.00, 'regular': 0.73, 'black': 0.20}
_TEXT_CUT = {'thin': 2.10, 'regular': 1.83, 'black': 1.10}
R_CONVEX = {'text': dict(_TEXT_PEN), 'caption': dict(_TEXT_PEN),
            'display': {'thin': 3.00, 'regular': 3.00, 'black': 1.40}}
# r10 (no filled corners): the display turn was 2.00 stems (concentric with
# the 3.00 outer corner), which filled the inside of the F's, P's, E's, L's,
# B's, R's and 5's turns at 48 and 96 px: up to 47% of the open area within
# 1.5 stems of the corner, against r6. Display turns are now 0.85 stems
# (Black 0.40), which keeps every concave corner within 10% of r6's open
# area (worst R and P, 0.94); see R_OUTER for the outside of these turns.
R_TURN = {'text': dict(_TEXT_TURN), 'caption': dict(_TEXT_TURN),
          'display': {'thin': 0.85, 'regular': 0.85, 'black': 0.40}}
MAX_CUT = {'text': dict(_TEXT_CUT), 'caption': dict(_TEXT_CUT),
           'display': {'thin': 3.40, 'regular': 3.40, 'black': 1.80}}
R_CONCAVE = {s: {'thin': 0.80, 'regular': 0.70, 'black': 0.20} for s in ('text', 'display', 'caption')}
# r10: an outer corner on the outside of a turn (the F's, P's, E's top left;
# found by the same test as the turn, from the other side) takes R_OUTER
# instead of R_CONVEX. With the display turn at 0.85 stems, the r9 outer
# radius (3.00) would neck the stroke to 0.6 of a stem across the corner's
# diagonal; 2.20 keeps it at 0.85 (sqrt 2 x (1 - (R - r)(1 - 1/sqrt 2))).
# Every other outer corner keeps R_CONVEX (3.00 in display).
R_OUTER = {'text': dict(_TEXT_PEN), 'caption': dict(_TEXT_PEN),
           'display': {'thin': 2.20, 'regular': 2.20, 'black': 1.40}}
# A concave corner is a turn's inside (R_TURN) when an outer corner that is
# not a stroke end lies within TURN_REACH stems of it, within TURN_ANGLE
# degrees of that corner's bisector (the F's, P's, E's, L's top and bottom
# corners); any other concave corner is a join (R_CONCAVE: H, the F's and
# E's middle arms). With R_TURN equal to R_CONCAVE this is r8's pen exactly.
TURN_REACH = 2.5
TURN_ANGLE = 25.0
TERMINAL = 1.60
# Glyphs whose inner turns (the 7's elbow) take a softer join: R_CONCAVE
# (and R_TURN) times this. Through 27.1 the flat-top 3's joins took it too;
# since 27.2 the default 3 is the sans's round-top 3, whose only concave
# corners are the micro-notch where its bowls meet (kept sharp).
SOFT_TURNS = {'seven', 'seven.pnum'}
SOFT_JOIN = 2.0
# SOFT_NOTCH held 'three' and 'three.pnum' through 27.1, when the default 3
# was flat-topped. Since 27.2 no Rounded glyph has this notch (Rounded does
# not carry the sans's flat-top 3 alternate), so the set is empty and the
# notch steps below are kept for a glyph that has one.
# The flat-top 3's upper turn: the sans ends the bar's underside in a step
# a few units long before the diagonal leaves it, so the notch under the
# bar fell under the MICRO rule and kept its point (a sharp V of white under
# the bar at hero sizes); filleting the step's two corners separately folds
# the curve into the bar. In these glyphs the step is first closed to the
# one corner where the underside and the diagonal meet (`merge_notch`, the
# same point in every master), which then takes the soft join like any
# other join.
SOFT_NOTCH = set()
# The notch is acute (about 44 degrees of white), so its fillet is set by
# how far it may reach along the underside and the diagonal: NOTCH_CUT
# stems (every other corner of these glyphs is a stroke end, which reaches
# less). At the full MAX_CUT the filled notch read as a dark spot under the
# bar at 96 px. 27.1.1: at 1.0 stems the fillet still rounded the notch into
# a small round counter under the bar, so at 60 px the flat top read as a
# tight upper bowl over the wide lower one; at 0.5 the notch stays a softened
# V, like the sans's and like the 7's elbow.
NOTCH_CUT = 0.5

# Hero figures. The sans draws its bowls as squarish curves (handle
# tension 0.70-0.80 of the way to the corner of the tangents; a circle is
# 0.552), and a round pen does not touch curves, so at 32 px Rounded read as
# the sans. In the display masters only (opsz 32, the size Rounded is for),
# every quarter turn of a hero glyph (turning BOWL_TURN degrees, legs of at
# least BOWL_LEG stems) moves BOWL_SHARE of the way to circular tension:
# bowls, counters, the dots of . : and the rings of % become round. On-curve
# points and handle directions stay, so extremes, advances, stems at the
# extremes and interpolation structure are the sans's; only the shoulders
# move in. The text and caption masters keep the sans skeleton (the skeleton
# check runs at opsz 14), and the change fades in from opsz 14 to 32.
HERO = (set(FIGS) | {sans.pnum_name(f) for f in FIGS}
        | {'zero.slash', 'zero.pnum.slash', 'degree', 'percent', 'period', 'colon', 'colon.case', sans.FIG_COLON})
BOWL_K = 0.5523
BOWL_SHARE = 1.0
BOWL_SHARES = (1.0, 0.75, 0.5, 0.25)
BOWL_TURN = (80.0, 100.0)
# r10: the text and caption masters take a smaller share of the same change
# (0 turns it off), the largest of TEXT_BOWL_SHARES up to TEXT_BOWL_SHARE
# that adds no kink.
# Smaller display turns and the opened 3 notch took about 13 px (400) and
# 6 px (700) out of the 24 px Rounded-vs-sans difference; the text bowls
# (0.4) give back more than that while the skeleton gate's largest region
# stays the G's 3.80 (the figures stay under 2.5).
TEXT_BOWL_SHARE = 0.4
TEXT_BOWL_SHARES = (0.4, 0.3, 0.2, 0.1)
BOWL_LEG = 0.5
# 27.1.1 (open bowls): the 2's, 3's and 5's bowls end in a terminal, and the
# quarter that runs into it turns less than BOWL_TURN's 80 degrees (the 2's
# and 3's inner curve 75 and 63, the 5's outer and inner 77 and 61). Those
# quarters kept the sans's squarish tension while the rest of the bowl went
# circular, so the bowl was lopsided: at 60 px, weight 380 the 3's stroke
# thinned to 0.84 of a stem beside its terminal and the 2's to 0.78, the 5's
# swelled to 1.07 (0, 6, 8 and 9: 0.96 to 1.02), and the 5's terminal side
# stayed square (0.27, 0 a circle, 1 a box) beside a circular closed side.
# In OPEN_BOWLS every curve that turns OPEN_TURN degrees takes the same share
# of the way to the circular tension of its own turn (`circle_k`, 0.5523 at
# 90 degrees), so the whole bowl, terminal quarter included, has one
# tension. A curve already at or under circular tension does not move.
# After: 0.97 (2), 0.97 (3) and 1.03 (5) beside the terminal at 60 px, 380.
OPEN_BOWLS = {'two', 'three', 'five'} | {sans.pnum_name(f) for f in ('two', 'three', 'five')}
OPEN_TURN = (55.0, 100.0)
# 27.2 (round-top 3): a bowl's quarter turn keeps its handles inside its
# tangent legs (tension at most 1, a square corner). A curve whose handle
# runs past its leg is a terminal's end, not a bowl: the round-top 3's Thin
# terminal turns 98 degrees with a handle 1.51 of its leg, and moving it to
# circular in the display Thin alone kinked the terminal between the opsz
# masters, so every share above 0.5 failed and the 3's bowls stayed squarer
# (0.14, 0 a circle) than the 0, 6, 8 and 9 (0.00) at 60 px, weight 380.
# In BOWL_ENDS_KEPT such curves keep their shape. The 2 (display share 0.75)
# and the 5's Thin terminal would change too; they are kept as shipped.
BOWL_MAX_K = 1.0
BOWL_ENDS_KEPT = {'three', sans.pnum_name('three')}


def circle_k(turn):
    """Handle length over tangent-leg length of a circular arc turning `turn` degrees."""
    q = math.radians(turn)
    return 4.0 / 3.0 * math.tan(q / 4) / math.tan(q / 2)


# 27.1.1 (the 5's flag): the 5's bar meets its upright in a turn, so its outer
# corner took R_OUTER (display 2.20 stems, text 1.73). That cut away half of
# the corner (ink in a one-stem box at the corner: 0.49 at 60 px, weight 380,
# against 0.97 in the sans and 0.78 at the 7's elbow), so the bar read short
# beside a round bowl. In FLAG glyphs the outer corner is at most FLAG_OUTER
# stems (with the 0.85-stem inner turn the stroke is 1.35 stems across the
# corner's diagonal, against 1.41 for the sans's square corner). After: 0.77
# at 60 px, 380, and 0.78 at 14 px, 400 (was 0.57).
FLAG = {'five', sans.pnum_name('five')}
FLAG_OUTER = 1.0


# A glyph whose fillets kink at every share with the full pen takes the
# first smaller pen in PEN_STEPS (a share of every radius) that clears.
PEN_STEPS = (1.0, 0.85, 0.7, 0.55)
_pen = [1.0]


def outer_radius(m, sm, name=None):
    w, z = WEIGHT[m], SIZE[m]
    r = R_OUTER[z][w]
    if name in FLAG:
        r = min(r, FLAG_OUTER)
    return r * sm * _pen[0]


def radii(m, sm, name=None):
    """(convex, concave, max cut, turn) in units for master m with stem sm."""
    w, z = WEIGHT[m], SIZE[m]
    k = _pen[0]
    soft = SOFT_JOIN if name in SOFT_TURNS else 1.0
    cut = min(MAX_CUT[z][w], NOTCH_CUT) if name in SOFT_NOTCH else MAX_CUT[z][w]
    rv = R_CONVEX[z][w] * sm * k
    if is_arrow(name):
        rv *= ARROW_TIP
        cut *= ARROW_TIP
    return rv, R_CONCAVE[z][w] * soft * sm * k, cut * sm * k, R_TURN[z][w] * soft * sm * k


# Wind and trend arrows (and their .case forms). Their shaft meets the head
# in a 135-degree crotch on each side; a fillet there folds the outline over
# itself, so those joins, and the corners of the small loop the sans draws
# under the head (buried in the ink, `_buried`), keep their point (as
# cusps), and the tips take a
# small pen (ARROW_TIP of the outer radius and reach, about 0.6 stem), so
# the apex keeps its height and the up and down arrows sit at one height.
ARROWS = {'leftArrow', 'upArrow', 'rightArrow', 'downArrow', 'leftRightArrow', 'upDownArrow',
          'northWestArrow', 'northEastArrow', 'southEastArrow', 'southWestArrow'}
ARROW_TIP = 0.35


def is_arrow(name):
    return name is not None and name.split('.')[0] in ARROWS


# Characters Rounded covers: Basic Latin and complete weather-telemetry extras
# (separators, dashes, math, coordinates, superscripts, fractions, wind arrows).
CODEPOINTS = list(range(0x20, 0x7F)) + [
    0xA0, 0xB0, 0xB1, 0xB2, 0xB3, 0xB5, 0xB7, 0xB9, 0xBC, 0xBD, 0xBE, 0xD7, 0xF7,
    0x2007, 0x2008, 0x2009, 0x2012, 0x2013, 0x2014, 0x2022, 0x2026, 0x202F,
    0x2030, 0x2032, 0x2033, 0x2044, 0x2070, 0x2074, 0x2075, 0x2076, 0x2077, 0x2078, 0x2079,
    0x2103, 0x2109,
    0x2153, 0x2154, 0x215B, 0x215C, 0x215D, 0x215E,
    0x2190, 0x2191, 0x2192, 0x2193, 0x2194, 0x2195, 0x2196, 0x2197, 0x2198, 0x2199,
    0x2212,
]
SPACES = {0x20, 0xA0, 0x2007, 0x2008, 0x2009, 0x202F}


def classes(text):
    """Every glyph class the sans features define, expanded."""
    raw = {m.group(1): m.group(2).split() for m in re.finditer(r'(@\w+) = \[([^\]]*)\];', text)}
    out = {}

    def expand(name, seen=()):
        if name in out:
            return out[name]
        items = []
        for t in raw.get(name, []):
            if t.startswith('@'):
                if t not in seen:
                    items += expand(t, seen + (name,))
            else:
                items.append(t)
        out[name] = items
        return items
    for n in raw:
        expand(n)
    return out


def glyph_set(sans_ref):
    """name -> unicodes for the glyphs Rounded draws (sans names)."""
    cmap = {}
    for g in sans_ref:
        for u in g.unicodes:
            cmap[u] = g.name
    want = set(CODEPOINTS)
    names = {}
    for u in CODEPOINTS:
        n = cmap[u]
        names.setdefault(n, [])
        names[n].append(u)
    for n in list(names):
        names[n] = sorted(u for u in sans_ref[n].unicodes if u in want)
    cl = classes(sans_ref.features.text)
    for a, b in zip(cl['@CASE_L'], cl['@CASE_R']):
        if a in names and b in sans_ref:
            names[b] = []
    for n in FIGS:
        names[sans.pnum_name(n)] = []
        # the sans's numerator and denominator figures, for `frac`, `numr`, `dnom`
        for s in ('.numr', '.dnom'):
            names[n + s] = []
    # the sans's marked (slashed) zero, under `zero`; the plain 0 stays default
    for n in ZERO:
        names[n] = []
    # the bare I (ss09, cv08, salt) and the colon between figures
    for n in EXTRA:
        names[n] = []
    return names


ZERO = ('zero.slash', 'zero.pnum.slash')
EXTRA = ('I.1', sans.FIG_COLON, sans.FIG_HYPHEN)


def flat(font, name):
    g = font[name].copy()
    lib.decompose(font, g)
    return g


def stem(font):
    g = font['H']
    ux = sorted(set(round(p.x) for c in g.contours for p in c.points))
    return ux[1] - ux[0]


def round_masters(src, glyphs):
    ref = src[REF]
    out = {m: {} for m in src}
    st = stem(ref)
    report, bowls, notches, text_bowls, squared = [], [], [], [], []
    for name, unis in glyphs.items():
        gs = {m: flat(f, name) for m, f in src.items()}
        if name in SOFT_NOTCH:
            merged = merge_notch(src, gs)
            notches.append(f'{name} {merged}')
        base = {m: rough(g) for m, g in gs.items()}
        if name in OPEN_BOWLS:
            trim = square_ends(src, gs)
            squared.append(f'{name} {trim:.0f}')
        first = None
        for pen in PEN_STEPS:
            _pen[0] = pen
            plans = plan(src, gs, name)
            best = None
            for alpha, alpha_cap in ((a, b) for a in TRANSFER for b in TRANSFER):
                done = fillet(src, gs, plans, alpha, alpha_cap, name)
                n = kinks(done, name) + sum(max(0, rough(g) - base[m]) for m, g in done.items())
                if best is None or n < best[0]:
                    best = (n, alpha, alpha_cap, done)
                if n == 0:
                    break
            n, alpha, alpha_cap, done = best
            gain = None
            if n:
                for k in GAIN:
                    trial = caption_gain(done, k)
                    if kinks(trial, name) + sum(max(0, rough(g) - base[m]) for m, g in trial.items()) == 0:
                        done, n, gain = trial, 0, k
                        break
            if first is None:
                first = (n, alpha, alpha_cap, done, gain, pen)
            if n == 0:
                break
        if n:
            n, alpha, alpha_cap, done, gain, pen = first
        _pen[0] = 1.0
        if name in HERO:
            done, bowl = hero_bowls(src, done, name)
            if bowl is not None:
                bowls.append(f'{name} {bowl:.2f}')
            if TEXT_BOWL_SHARE:
                done, tb = hero_bowls(src, done, name, TEXT + CAPTION, TEXT_BOWL_SHARE)
                if tb is not None:
                    text_bowls.append(f'{name} {tb:.2f}')
        if alpha or alpha_cap or n or gain is not None or pen != 1.0:
            share = f'share {alpha:.2f}' + (f', caption {alpha_cap:.2f}' if alpha_cap != alpha else '')
            if gain is not None:
                share += f', caption outlines {gain:.2f} of the way from the text masters'
            if pen != 1.0:
                share += f', pen {pen:.2f}'
            report.append(f'{name} ({share}, kinks left {n})')
        for m, g in done.items():
            g.unicodes = unis
            g.lib[sans.SOURCE_KEY] = name
            out[m][name] = g
    if report:
        print('  rounded fillet joins moved toward the Regular\'s curve points:', ', '.join(report))
    print('  rounded hero bowls (display masters, share of the way to circular):', ', '.join(bowls) or 'none')
    print('  rounded notch steps closed to one join (glyph, steps):', ', '.join(notches) or 'none')
    print('  rounded open-bowl ends squared to the stroke (glyph, longest trim in units):', ', '.join(squared) or 'none')
    print('  rounded hero bowls (text and caption masters, share of the way to circular):', ', '.join(text_bowls) or 'none')
    return out


def merge_notch(src, gs):
    """Close each short step between two lines that together turn a concave
    corner of more than 90 degrees (the step a few units long where the
    flat-top 3's bar underside meets its diagonal): its two points become the
    one point where the two lines meet, in every master. Returns the number
    of steps closed."""
    ref = gs[REF]
    found = []
    for ci, c in enumerate(ref.contours):
        P = c.points
        n = len(P)
        area = sum(P[i - 1].x * p.y - p.x * P[i - 1].y for i, p in enumerate(P))
        for i in range(n):
            a, b, q, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
            if not all(p.type == 'line' for p in (b, q, d)) or a.type is None:
                continue
            if not all(math.hypot(g.contours[ci].points[(i + 1) % n].x - g.contours[ci].points[i].x,
                                  g.contours[ci].points[(i + 1) % n].y - g.contours[ci].points[i].y)
                       < MICRO * stem(src[m]) for m, g in gs.items()):
                continue
            u, v = lib.unit((b.x - a.x, b.y - a.y)), lib.unit((d.x - q.x, d.y - q.y))
            turn = math.degrees(math.acos(max(-1.0, min(1.0, lib.dot(u, v)))))
            if turn > 90 and lib.cross(u, v) * area < 0:
                found.append((ci, i))
    for ci, i in sorted(found, reverse=True):
        for g in gs.values():
            P = g.contours[ci].points
            n = len(P)
            a, b, q, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
            u, v = (b.x - a.x, b.y - a.y), (d.x - q.x, d.y - q.y)
            s = lib.cross((q.x - a.x, q.y - a.y), v) / lib.cross(u, v)
            b.x, b.y = a.x + u[0] * s, a.y + u[1] * s
            del P[(i + 1) % n]
    return len(found)


# 27.1.1 (open-bowl ends): the sans cuts the 2's, 3's and 5's bowl terminals
# level (axis-cut). In the display masters the stroke arrives upright, so the
# level cut is square to it; in the text and caption masters the aperture is
# opened and the stroke arrives 17 to 28 degrees off upright, while the cut
# stays level. A round cap set on that cut was wider than the stroke and
# pointed off its axis: a bulb that turned back up at 15 to 20 px. In
# OPEN_BOWLS each terminal whose two sides are curves is first cut square to
# the stroke: the side that runs further along the stroke is cut back along
# its own curve (a de Casteljau split, so no point is added and the handle at
# the bowl end keeps its direction) until the end line is square to the mean
# of the two sides' directions. Like every other edit here the cut is planned
# once and carried: on the Regular of each optical size (SQUARE_PLAN), as a
# curve parameter that every master of that size takes, so the Thin and
# Black ends move by the same share of their curve as the Regular's. Only
# ink is removed; the cap is then the usual semicircle on the new end line.
# The cut removes a triangle about half a stem squared times the tangent of
# the skew, so a Black master takes SQUARE_SHARE of the Regular's cut (its
# end stays a little skewed): at the full cut the 3's and 5's Black text ends
# left 6.2 and 5.3 thousandths of an em of displaced ink in the skeleton
# check (checks/skeleton.py, limit 4.0; 0.8 and 2.7 before).
SQUARE_PLAN = ((REF, TEXT + CAPTION), ('m03', tuple(DISPLAY)))
SQUARE_SHARE = {'thin': 1.0, 'regular': 1.0, 'black': 0.5}
SQUARE_ITER = 6


def _square_param(S, j, n):
    """On one master's segments: which side of terminal j to cut back ('a',
    the curve ending at the cut, or 'b', the curve leaving it) and the
    parameter of that curve to keep up to (side a) or from (side b), so the
    end line is square to the stroke. None when it is square already."""
    a, b = (j - 1) % n, (j + 1) % n
    A = lib.seg_points(S[a - 1]['end'], S[a])
    B = lib.seg_points(S[j]['end'], S[b])
    side, total = None, None
    for _ in range(SQUARE_ITER):
        p, q = A[3], B[0]
        d = lib.unit(lib.sub(lib.bez_tangent(*A, 1.0), lib.bez_tangent(*B, 0.0)))  # toward the tip
        gap = lib.dot(lib.sub(p, q), d)
        if abs(gap) < 0.5:
            break
        cut_a = gap > 0
        if side is not None and cut_a != (side == 'a'):
            break
        curve, anchor = (A, q) if cut_a else (B, p)
        # f > 0 at the end being cut back, 0 where the end line is square to d
        f = lambda t: lib.dot(lib.sub(lib.bez(*curve, t), anchor), d)
        lo, step = (1.0, -0.05) if cut_a else (0.0, 0.05)
        while 0.0 <= lo + step <= 1.0 and f(lo) > 0:
            lo += step
        if f(lo) > 0:
            break
        hi = lo - step
        for _ in range(40):
            mid = (lo + hi) / 2
            if f(mid) > 0:
                hi = mid
            else:
                lo = mid
        t = (lo + hi) / 2
        left, right = lib.split(*curve, t)
        if cut_a:
            A = left
            total = t if total is None else total * t
            side = 'a'
        else:
            B = right
            total = t if total is None else total + (1 - total) * t
            side = 'b'
    return None if side is None else (side, total)


def square_ends(src, gs):
    """Cut each curve-sided terminal of the glyph square to its stroke, in
    every master, by the curve parameter planned on its size's Regular.
    Terminals are found on the Regular. Returns the longest trim (units,
    chord) over all masters."""
    longest = 0.0
    st = stem(src[REF])
    for ci, c in enumerate(gs[REF].contours):
        _, terms = lib.classify_corners(c, st, terminal_ratio=TERMINAL)
        segs = lib.to_segments(c)
        n = len(segs)
        ends = [j for j in terms if segs[j - 1]['type'] == 'curve' and segs[(j + 1) % n]['type'] == 'curve']
        for j in ends:
            a, b = (j - 1) % n, (j + 1) % n
            for ref, group in SQUARE_PLAN:
                cut = _square_param(lib.to_segments(gs[ref].contours[ci]), j, n)
                if cut is None:
                    continue
                side, t_ref = cut
                for m in group:
                    k = SQUARE_SHARE[WEIGHT[m]]
                    t = 1.0 - k * (1.0 - t_ref) if side == 'a' else k * t_ref
                    contour = gs[m].contours[ci]
                    S = lib.to_segments(contour)
                    if side == 'a':
                        A = lib.seg_points(S[a - 1]['end'], S[a])
                        left, _ = lib.split(*A, t)
                        longest = max(longest, lib.norm(lib.sub(A[3], left[3])))
                        S[a] = dict(S[a], ctrl=[left[1], left[2]], end=left[3])
                    else:
                        B = lib.seg_points(S[j]['end'], S[b])
                        _, right = lib.split(*B, t)
                        longest = max(longest, lib.norm(lib.sub(B[0], right[0])))
                        S[j] = dict(S[j], end=right[0])
                        S[b] = dict(S[b], ctrl=[right[1], right[2]])
                    lib.from_segments(contour, S)
    return longest


def round_bowls(g, share, min_leg, open_bowl=False, keep_ends=False):
    """Quarter-turn curves of one outline move `share` of the way from their
    handle tension to circular tension (BOWL_K); points and handle
    directions stay. With open_bowl, every curve turning OPEN_TURN degrees
    moves toward the circular tension of its own turn (`circle_k`). With
    keep_ends, a curve with a handle past its tangent leg stays.
    Returns the number of curves changed."""
    span = OPEN_TURN if open_bowl else BOWL_TURN
    k = 0
    for c in g.contours:
        P = c.points
        for i, p in enumerate(P):
            if p.type != 'curve':
                continue
            h2, h1, p0 = P[i - 1], P[i - 2], P[i - 3]
            if h1.type is not None or h2.type is not None or p0.type is None:
                continue
            d1, d2 = (h1.x - p0.x, h1.y - p0.y), (p.x - h2.x, p.y - h2.y)
            n1, n2 = lib.norm(d1), lib.norm(d2)
            if n1 < 0.5 or n2 < 0.5:
                continue
            u1, u2 = (d1[0] / n1, d1[1] / n1), (d2[0] / n2, d2[1] / n2)
            turn = math.degrees(math.acos(max(-1.0, min(1.0, lib.dot(u1, u2)))))
            if not span[0] <= turn <= span[1]:
                continue
            den = lib.cross(u1, u2)
            chord = (p.x - p0.x, p.y - p0.y)
            s1, s2 = lib.cross(chord, u2) / den, lib.cross(u1, chord) / den
            if s1 < min_leg or s2 < min_leg:
                continue
            t1, t2 = n1 / s1, n2 / s2
            if keep_ends and max(t1, t2) > BOWL_MAX_K:
                continue
            target = circle_k(turn) if open_bowl else BOWL_K
            if max(t1, t2) < target + 0.01:
                continue
            t1 -= share * max(0.0, t1 - target)
            t2 -= share * max(0.0, t2 - target)
            h1.x, h1.y = p0.x + u1[0] * t1 * s1, p0.y + u1[1] * t1 * s1
            h2.x, h2.y = p.x - u2[0] * t2 * s2, p.y - u2[1] * t2 * s2
            k += 1
    return k


def hero_bowls(src, done, name, masters=None, top=None):
    """Rounder bowls for a hero glyph in the display masters (or the given
    masters): the largest share in BOWL_SHARES (from BOWL_SHARE, or top,
    down) that adds no interpolation kink and no outline kink. Returns
    (outlines, share or None)."""
    masters = tuple(DISPLAY) if masters is None else masters
    top = BOWL_SHARE if top is None else top
    base = kinks(done, name)
    rough0 = {m: rough(g) for m, g in done.items()}
    for share in (s for s in (BOWL_SHARES if masters == tuple(DISPLAY) else TEXT_BOWL_SHARES) if s <= top):
        trial = dict(done)
        changed = 0
        for m in masters:
            if m not in done:
                continue
            g = done[m].copy()
            changed += round_bowls(g, share, BOWL_LEG * stem(src[m]), open_bowl=name in OPEN_BOWLS,
                                   keep_ends=name in BOWL_ENDS_KEPT)
            lib.round2(g)
            trial[m] = g
        if not changed:
            return done, None
        if kinks(trial, name) <= base and all(rough(trial[m]) <= rough0[m] for m in masters if m in trial):
            return trial, share
    return done, None


# Shares of the way each master's fillet joins may move toward the curve
# points the Regular uses, one share for the text masters and one for the
# caption masters; the first pair (text share first) that interpolates
# without kinks and leaves no master with a corner its sans master lacks is
# kept, so outlines change no more than they must.
TRANSFER = (0.0, 0.25, 0.5, 0.75, 1.0)
# A glyph whose caption masters kink at every pair of shares (the small 2
# of the 1/2, which the sans's caption stem gain folds at Black) takes only
# part of its caption outlines: each caption master moves from its text
# master's rounded outline, centred on the caption glyph, toward its own by
# the largest of these shares that clears the check (0 is the text outline).
GAIN = (0.75, 0.5, 0.25, 0.0)


def caption_gain(done, k):
    out = dict(done)
    for c, (t, _) in sans.CAPTION.items():
        if c not in done or t not in done or not done[c].contours:
            continue
        a, b = done[t].getBounds(), done[c].getBounds()
        base = done[t].copy()
        dx = (b.xMin + b.xMax - a.xMin - a.xMax) / 2
        for con in base.contours:
            for pt in con.points:
                pt.x += dx
        g = lib.lerp_glyph(base, done[c], k)
        resmooth(g)
        unfold(g)
        lib.round2(g)
        g.width = done[c].width
        out[c] = g
    return out


# A smooth point whose two sides turn by more than this, or a corner next to
# a curve that turns by KINK degrees, is a kink in one master's outline.
SMOOTH_TOL = 2.0
KINK = (3.0, 25.0)


def rough(g):
    """Kinks in one master's outline: smooth points whose incoming and
    outgoing directions (to the nearest points more than half a unit away)
    differ by more than SMOOTH_TOL, and corners next to a curve that turn by
    a small angle within KINK."""
    n_k = 0
    for c in g.contours:
        P = c.points
        n = len(P)
        for i, p in enumerate(P):
            if p.type is None:
                continue

            def nb(step):
                k = i
                for _ in range(n):
                    k = (k + step) % n
                    q = P[k]
                    if math.hypot(q.x - p.x, q.y - p.y) > 0.5:
                        return q
                return None
            a, b = nb(-1), nb(1)
            if a is None or b is None:
                continue
            u = (p.x - a.x, p.y - a.y)
            v = (b.x - p.x, b.y - p.y)
            nu, nv = math.hypot(*u), math.hypot(*v)
            if nu < 1e-9 or nv < 1e-9:
                continue
            ang = math.degrees(math.acos(max(-1.0, min(1.0, (u[0] * v[0] + u[1] * v[1]) / (nu * nv)))))
            if p.smooth:
                n_k += ang > SMOOTH_TOL
            elif (P[i - 1].type is None or P[(i + 1) % n].type is None) and KINK[0] < ang < KINK[1]:
                n_k += 1
    return n_k + loops(g)


# 27.2 (upright 5): a fillet whose cut runs past the far side of its stroke
# twists the outline into a loop where the stroke has no width left. The
# superior and fraction 5s' bar is short beside radii in full-size stems, so
# its top and the upright's outer side are each ended by two fillets that
# meet; with the upright vertical, the corner's fillet ran along the bar's
# underside in the display Thin and crossed it once converted to quadratic
# curves. `rough` counts such loops with the kinks, so the fillet search
# takes the next pen in PEN_STEPS where one appears.
def loops(g):
    """Contours that a nonzero union of the outline, as the TrueType font
    holds it (`quadratic`), adds to its own count: a contour that crosses
    itself splits into pieces."""
    q = quadratic({'q': g})['q']
    p = pathops.Path()
    q.draw(p.getPen())
    return max(0, len(list(pathops.simplify(p, fix_winding=False).contours)) - len(q.contours))


# A line some master's fillets would use up, or leave shorter than this
# (in units), is ended by two fillets that meet at its middle in every
# master; a line with one fillet that would leave a sliver is taken whole.
MIN_LINE = 16
# No fillet chord under this many units (Thin's joins are a few units).
MIN_CHORD = 14
# Lines shorter than this share of the stem in every master keep sharp ends.
MICRO = 0.20
# Corners that turn back by more than this in any master (a crotch or spike
# a few degrees wide, such as where the 6's and 9's straight stems leave the
# bowl) keep their point: a fillet there cannot show and folds over.
CUSP = 160.0
# A stroke end shorter than this (in units) in any master keeps sharp corners.
MIN_TERM = 2.0


def _corner_turn(contour, i):
    segs = lib.to_segments(contour)
    n = len(segs)
    j = (i + 1) % n
    _, tin = lib.seg_dirs(segs[i - 1]['end'], segs[i])
    tout, _ = lib.seg_dirs(segs[i]['end'], segs[j])
    return math.degrees(math.acos(max(-1, min(1, lib.dot(tin, tout)))))


def _winding(g, x, y, steps=16):
    """Nonzero winding number of the point (x, y) in one outline."""
    w = 0
    for c in g.contours:
        segs = lib.to_segments(c)
        pts = []
        for i, s in enumerate(segs):
            if s['type'] == 'line':
                pts.append(s['end'])
            else:
                P = lib.seg_points(segs[i - 1]['end'], s)
                pts += [lib.bez(*P, k / steps) for k in range(1, steps + 1)]
        for (x0, y0), (x1, y1) in zip(pts[-1:] + pts[:-1], pts):
            if (y0 <= y) != (y1 <= y):
                xc = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                if xc > x:
                    w += 1 if y1 > y0 else -1
    return w


# A corner is buried when points BURIED stems away on both sides of it,
# along its bisector, lie in the ink.
BURIED = 0.15


def _buried(g, ci, i, sm):
    segs = lib.to_segments(g.contours[ci])
    n = len(segs)
    j = (i + 1) % n
    _, tin = lib.seg_dirs(segs[i - 1]['end'], segs[i])
    tout, _ = lib.seg_dirs(segs[i]['end'], segs[j])
    b = (tout[0] - tin[0], tout[1] - tin[1])
    if lib.norm(b) < 1e-9:
        return False
    b = lib.unit(b)
    p, d = segs[i]['end'], BURIED * sm
    return all(_winding(g, p[0] + s * d * b[0], p[1] + s * d * b[1]) for s in (1, -1))


def plan(src, gs, name=None):
    """Corners, terminals and meeting lines of each contour, decided once
    for every master. Of two neighbouring terminal candidates only the
    shorter is a stroke end (the other is a stem side)."""
    st = stem(src[REF])
    out = []
    outer = _outer_corners(gs[REF], st)
    for ci, c in enumerate(gs[REF].contours):
        corners, terms = lib.classify_corners(c, st, terminal_ratio=TERMINAL)
        if name in SOFT_NOTCH:
            for i, kind in list(corners.items()):
                if kind == 'concave':
                    corners[i] = 'notch'
        segs = lib.to_segments(c)
        n = len(segs)
        starts = [segs[i - 1]['end'] for i in range(n)]
        length = lambda j: lib.seg_len(starts[j], segs[j])
        # Notches a fraction of a stem across in every master (the inner
        # point of < and >) stay as the sans draws them.
        sharp = set()
        for j in range(n):
            if j in terms or segs[j]['type'] != 'line':
                continue
            if all(lib.seg_len(lib.to_segments(g.contours[ci])[j - 1]['end'], lib.to_segments(g.contours[ci])[j])
                   < MICRO * stem(src[m]) for m, g in gs.items()):
                for i in ((j - 1) % n, j):
                    if corners.pop(i, None):
                        sharp.add(i)
        cusps = set()
        # A stroke end that is all but a point in some master (the beak where
        # the superscript 6's and 9's diagonal leaves the bowl: 1 unit in the
        # Display Thin) cannot take a semicircle; its corners keep their point.
        for j in list(terms):
            if min(lib.seg_len(lib.to_segments(g.contours[ci])[j - 1]['end'], lib.to_segments(g.contours[ci])[j])
                   for g in gs.values()) < MIN_TERM:
                terms.discard(j)
                for i in ((j - 1) % n, j):
                    if corners.pop(i, None):
                        cusps.add(i)
        for i in list(corners):
            # an arrow's shaft-to-head joins keep their point (see ARROWS),
            # and so do its corners buried in the ink (the sans draws the
            # head's inner edge past the shaft's, a small loop under the head)
            if i in corners and (is_arrow(name) and (corners[i] == 'concave'
                                                     or any(_buried(g, ci, i, stem(src[m])) for m, g in gs.items()))
                                 or max(_corner_turn(g.contours[ci], i) for g in gs.values()) > CUSP):
                corners.pop(i)
                cusps.add(i)
                terms.discard(i)
                terms.discard((i + 1) % n)
        for j in sorted(terms, key=length, reverse=True):
            if j in terms and ((j - 1) % n in terms or (j + 1) % n in terms):
                terms.discard(j)
        meets, swallow = set(), {}
        for j in range(n):
            if segs[j]['type'] != 'line' or j in terms:
                continue
            at_start, at_end = (j - 1) % n in corners or (j - 1) % n in terms, j in corners or (j + 1) % n in terms
            if not (at_start or at_end):
                continue
            # a fillet never takes a line whole up to a cusp or a notch corner
            # it keeps sharp (it would end tangent to the far side of it: the
            # g's flag would slope into its bowl)
            kept = cusps | sharp
            if (at_start and not at_end and j in kept) or (at_end and not at_start and (j - 1) % n in kept):
                continue
            for m, g in gs.items():
                rv, rc, mc, rt = radii(m, stem(src[m]), name)
                _, _, cs, ce, L = lib.corner_cuts(g.contours[ci], corners, terms, rv, rc, mc, min_chord=MIN_CHORD,
                                                  r_turn=rt, min_line=MIN_LINE, r_outer=outer_radius(m, stem(src[m]), name))
                if L[j] - cs[j] - ce[j] < MIN_LINE:
                    if at_start and at_end:
                        meets.add(j)
                    else:
                        swallow[j] = 'start' if at_start else 'end'
                    break
        segs = lib.to_segments(c)
        for i, kind in list(corners.items()):
            if kind == 'concave' and _faces_outer(segs[i]['end'], outer, st):
                corners[i] = 'turn'
        out.append((corners, terms, meets, swallow))
    # outer corners on the outside of a turn (in any contour of the glyph)
    turns = [lib.to_segments(c)[i]['end'] for c, (cs, _, _, _) in zip(gs[REF].contours, out)
             for i, k in cs.items() if k == 'turn']
    for (p, b) in _outer_corners(gs[REF], st):
        for ci, (cs, ts, _, _) in enumerate(out):
            segs = lib.to_segments(gs[REF].contours[ci])
            for i, k in list(cs.items()):
                if k == 'convex' and segs[i]['end'] == p and _faces_outer_one(p, b, turns, st):
                    cs[i] = 'outer'
    return out


def _outer_corners(g, st):
    """[(point, bisector into the ink)] for the outer corners of one
    outline that are not stroke ends."""
    found = []
    for c in g.contours:
        corners, terms = lib.classify_corners(c, st, terminal_ratio=TERMINAL)
        segs = lib.to_segments(c)
        n = len(segs)
        starts = [segs[i - 1]['end'] for i in range(n)]
        for i, kind in corners.items():
            j = (i + 1) % n
            if kind != 'convex' or i in terms or j in terms:
                continue
            _, tin = lib.seg_dirs(starts[i], segs[i])
            tout, _ = lib.seg_dirs(starts[j], segs[j])
            found.append((segs[i]['end'], lib.unit((tout[0] - tin[0], tout[1] - tin[1]))))
    return found


def _faces_outer_one(p, b, turns, st):
    return any(_faces_outer(q, [(p, b)], st) for q in turns)


def _faces_outer(q, outer, st):
    for p, b in outer:
        v = (q[0] - p[0], q[1] - p[1])
        d = lib.norm(v)
        if 0.5 * st <= d <= TURN_REACH * st:
            if math.degrees(math.acos(max(-1.0, min(1.0, lib.dot(v, b) / d)))) <= TURN_ANGLE:
                return True
    return False


def fillet(src, gs, plans, alpha, alpha_cap=None, name=None):
    """Fillet copies of one glyph's masters. Radii scale with each master's
    stem (per weight, `radii`); with alpha > 0, each curve cut moves toward
    the Regular's (by alpha_cap in the caption masters, alpha elsewhere)."""
    done = {REF: gs[REF].copy()}
    rv, rc, mc, rt = radii(REF, stem(src[REF]), name)
    ro = outer_radius(REF, stem(src[REF]), name)
    t_ref = [lib.fillet_contour(c, cs, ts, r_convex=rv, r_concave=rc, max_cut=mc,
                                meets=ms, swallow=sw, min_chord=MIN_CHORD, r_turn=rt, min_line=MIN_LINE, r_outer=ro)
             for c, (cs, ts, ms, sw) in zip(done[REF].contours, plans)]
    for m, g in gs.items():
        if m == REF:
            continue
        g = done[m] = g.copy()
        rv, rc, mc, rt = radii(m, stem(src[m]), name)
        ro = outer_radius(m, stem(src[m]), name)
        for c, (cs, ts, ms, sw), tr in zip(g.contours, plans, t_ref):
            lib.fillet_contour(c, cs, ts, r_convex=rv, r_concave=rc, t_ref=tr,
                               alpha=alpha if m not in CAPTION or alpha_cap is None else alpha_cap,
                               max_cut=mc, meets=ms, swallow=sw, min_chord=MIN_CHORD, r_turn=rt, min_line=MIN_LINE,
                               r_outer=ro)
    for g in done.values():
        resmooth(g)
        unfold(g)
        lib.round2(g)
    return done


# The font checker runs the kink test with its default em of 1000 units on
# this 2048-unit font, which makes it about twice as sensitive; the fillet
# search uses the same setting (at 2048 the Rounded g passed here and showed
# one kink, Black against the caption Thin, in the built font).
KINK_UPEM = 1000


def kinks(done, name):
    """Kinks the interpolation check finds in one glyph, over every master
    as the font holds it: along the source order, along the
    order the font checker walks the variable font's masters (VF_ORDER),
    and between each group's Thin and Black directly."""
    from fontTools.varLib.interpolatable import test_gen
    outlines = dict(done)
    chains = [[m for m in MASTERS if m in outlines], [m for m in VF_ORDER if m in outlines]]
    for group in (TEXT, CAPTION):
        if group[0] in outlines and group[-1] in outlines:
            chains.append([group[-1], group[0]])
    n = 0
    for shapes in (outlines, quadratic(outlines)):
        for chain in chains:
            gs = [{name: shapes[m]} for m in chain]
            n += sum(1 for _, p in test_gen(gs, glyphs=[name], names=chain, upem=KINK_UPEM) if p['type'] == 'kink')
    return n


# The build's cubic-to-quadratic tolerance (the compiler's default, a
# thousandth of the em) for the TrueType outlines the font checker reads.
QUAD_ERR = 2048 * 0.001


def quadratic(outlines):
    """The masters' outlines as the TrueType font holds them: converted to
    quadratic curves together, with the compiler's tolerance and direction,
    and rounded to whole units."""
    from fontTools.cu2qu.ufo import glyphs_to_quadratic
    ms = list(outlines)
    qs = [outlines[m].copy() for m in ms]
    glyphs_to_quadratic(qs, max_err=[QUAD_ERR] * len(qs), reverse_direction=True)
    for q in qs:
        for c in q.contours:
            for pt in c.points:
                pt.x, pt.y = round(pt.x), round(pt.y)
    return dict(zip(ms, qs))


def _vf_order():
    """Masters in the order the font checker meets them in the variable
    font: the default, then masters off the default on one axis, then on
    both, each sorted by axis tag and normalised position."""
    d_op, d_w = MASTERS[REF]
    side = lambda v, d: (v > d) - (v < d)
    key = {}
    for m, (op, w) in MASTERS.items():
        peak = tuple((tag, v) for tag, v in (('opsz', side(op, d_op)), ('wght', side(w, d_w))) if v)
        key[m] = (len(peak), peak)
    return sorted(MASTERS, key=lambda m: key[m])


VF_ORDER = _vf_order()


def resmooth(g):
    """Points flagged smooth get collinear handles again after a blend of
    two masters (each handle keeps its length; a line's direction wins)."""
    for c in g.contours:
        P = c.points
        n = len(P)
        for i, p in enumerate(P):
            if p.type is None or not p.smooth:
                continue
            a, b = P[i - 1], P[(i + 1) % n]
            la, lb = (p.x - a.x, p.y - a.y), (b.x - p.x, b.y - p.y)
            na, nb = lib.norm(la), lib.norm(lb)
            if na < 1e-6 or nb < 1e-6:
                continue
            if a.type is None and b.type is None:
                u = lib.unit((la[0] / na + lb[0] / nb, la[1] / na + lb[1] / nb))
                a.x, a.y = p.x - u[0] * na, p.y - u[1] * na
                b.x, b.y = p.x + u[0] * nb, p.y + u[1] * nb
            elif a.type is None:
                u = lib.unit(lb)
                a.x, a.y = p.x - u[0] * na, p.y - u[1] * na
            elif b.type is None:
                u = lib.unit(la)
                b.x, b.y = p.x + u[0] * nb, p.y + u[1] * nb


def _ang(a, b):
    return math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]))


def unfold(g):
    """A tiny fillet that folds back on itself (Thin, a blended or
    emboldened master) keeps its handle directions but shortens them to the
    point where the two tangents meet, so the curve stays inside its
    corner; one whose tangents meet behind its ends (inverted) becomes a
    straight bevel."""
    k = 0
    for c in g.contours:
        P = c.points
        n = len(P)
        for i, p in enumerate(P):
            if p.type is None:
                continue
            h1, h2, q = P[(i + 1) % n], P[(i + 2) % n], P[(i + 3) % n]
            if h1.type is not None or h2.type is not None or q.type != 'curve':
                continue
            legs = [(h1.x - p.x, h1.y - p.y), (h2.x - h1.x, h2.y - h1.y), (q.x - h2.x, q.y - h2.y)]
            legs = [v for v in legs if lib.norm(v) > 0.5]
            if len(legs) < 2:
                continue
            fold = abs(sum(_ang(a, b) for a, b in zip(legs, legs[1:]))) > 180
            d1, d2 = (h1.x - p.x, h1.y - p.y), (q.x - h2.x, q.y - h2.y)
            chord = (q.x - p.x, q.y - p.y)
            if not fold and lib.norm(d1) > 0.5 and lib.norm(d2) > 0.5 and abs(_ang(d1, d2)) < 90:
                fold = lib.dot(d1, chord) < -1 or lib.dot(d2, chord) < -1
            if not fold:
                continue
            u1, u2 = lib.unit(d1), lib.unit(d2)
            den = lib.cross(u1, u2)
            s1 = s2 = None
            if abs(den) > 1e-9:
                s1 = lib.cross(chord, u2) / den
                s2 = lib.cross(u1, chord) / den
            if s1 is None or s1 <= 0 or s2 <= 0:
                # an inverted fillet (a caption master's stem gain is wider
                # than a small join's radius): a straight bevel
                h1.x, h1.y = p.x + chord[0] / 3, p.y + chord[1] / 3
                h2.x, h2.y = q.x - chord[0] / 3, q.y - chord[1] / 3
                p.smooth = q.smooth = False
                k += 1
                continue
            l1, l2 = min(lib.norm(d1), s1), min(lib.norm(d2), s2)
            h1.x, h1.y = p.x + u1[0] * l1, p.y + u1[1] * l1
            h2.x, h2.y = q.x - u2[0] * l2, q.y - u2[1] * l2
            k += 1
    return k


def kerning(f, sans_font):
    """The sans's kerning groups and pairs, restricted to Rounded's glyphs
    (same names), so strings keep the sans's widths."""
    have = set(f.keys())
    groups = {}
    for gname, members in sans_font.groups.items():
        if gname.startswith(('public.kern1.', 'public.kern2.')):
            keep = [m for m in members if m in have]
            if keep:
                groups[gname] = keep
    f.groups.update(groups)
    for (l, r), v in sans_font.kerning.items():
        if (l in have or l in groups) and (r in have or r in groups):
            f.kerning[(l, r)] = v


TOKEN = re.compile(r"\[[^\]]*\]'?|\S+")


def features(sans_text, have):
    """pnum/tnum, case and the sans's case-context calt rules, every class
    and rule kept only as far as Rounded has its glyphs."""
    cl = classes(sans_text)
    case = [(a, b) for a, b in zip(cl['@CASE_L'], cl['@CASE_R']) if a in have and b in have]
    defs = {'@CASE_L': [a for a, _ in case], '@CASE_R': [b for _, b in case]}
    for k, v in cl.items():
        if k not in defs:
            defs[k] = [x for x in v if x in have]
    calt = re.search(r'\nfeature calt \{(.*?)\n\} calt;', sans_text, re.S).group(1)
    lines = [ln.strip() for ln in calt.split('\n')]
    first = next(i for i, ln in enumerate(lines) if ln.startswith("sub colon'"))
    used, rules = set(), []
    # a named lookup in the sans's calt (figure_punct) stays its own lookup,
    # after the case rules, so it sees what they substituted
    named, block = {}, None
    for ln in lines[first:]:
        m = re.match(r'lookup (\w+) \{$', ln)
        if m:
            block = m.group(1)
            named[block] = []
            continue
        if block and ln == '} %s;' % block:
            block = None
            continue
        if not ln or ln.startswith('#') or not ln.endswith(';'):
            continue
        body = ln[:-1]
        out, ok = [], True
        for tok in TOKEN.findall(body):
            mark = "'" if tok.endswith("'") else ''
            t = tok[:-1] if mark else tok
            if t in ('sub', 'ignore', 'by'):
                out.append(t)
            elif t.startswith('['):
                items = []
                for x in t[1:-1].split():
                    items += defs.get(x, []) if x.startswith('@') else ([x] if x in have else [])
                if not items:
                    ok = False
                    break
                out.append('[' + ' '.join(items) + ']' + mark)
            elif t.startswith('@'):
                if not defs.get(t):
                    ok = False
                    break
                used.add(t)
                out.append(t + mark)
            else:
                if t not in have:
                    ok = False
                    break
                out.append(t + mark)
        if ok:
            (named[block] if block else rules).append('    ' + ' '.join(out) + ';')
    tab = ' '.join(FIGS)
    prop = ' '.join(sans.pnum_name(n) for n in FIGS)
    head = 'languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n\n'
    head += f'@TAB = [{tab}];\n@PROP = [{prop}];\n'
    for k in sorted(used | {'@CASE_L', '@CASE_R'}):
        head += f'{k} = [{" ".join(defs[k])}];\n'
    case_rules = ''.join(f'    sub {a} by {b};\n' for a, b in case)
    lookups = ''.join(f'    lookup {k} {{\n' + '\n'.join('    ' + r for r in v) + f'\n    }} {k};\n'
                      for k, v in named.items() if v)
    bare = ''
    if 'I.1' in have:
        bare = ('feature salt { sub I by I.1; } salt;\n'
                + f'feature {sans.SS_BARE_I} {{\n    featureNames {{\n        name "Upper-case I without serifs";\n    }};\n'
                + f'    sub I by I.1;\n}} {sans.SS_BARE_I};\n'
                + 'feature cv08 {\n    cvParameters {\n        FeatUILabelNameID {\n            name "Upper-case I without serifs";\n        };\n    };\n'
                + '    sub I by I.1;\n} cv08;\n')
    return (head + '\nfeature case {\n' + case_rules + '} case;\n\n'
            + 'feature calt {\n' + '\n'.join(rules) + '\n' + lookups + '} calt;\n\n'
            + fractions(sans_text, have)
            + bare
            + 'feature pnum { sub @TAB by @PROP; } pnum;\n'
            + 'feature tnum { sub @PROP by @TAB; sub zero.pnum.slash by zero.slash; } tnum;\n'
            + 'feature zero { sub zero by zero.slash; sub zero.pnum by zero.pnum.slash; } zero;\n')


def _filter_rule(body, defs, have):
    """One substitution rule with classes and glyphs kept only as far as
    Rounded has them (local classes from defs), or None if a glyph or a
    whole class it needs is missing."""
    out = []
    for tok in TOKEN.findall(body):
        mark = "'" if tok.endswith("'") else ''
        t = tok[:-1] if mark else tok
        if t in ('sub', 'ignore', 'by'):
            out.append(t)
        elif t.startswith('['):
            items = []
            for x in t[1:-1].split():
                items += defs.get(x, []) if x.startswith('@') else ([x] if x in have else [])
            if not items:
                return None
            out.append('[' + ' '.join(items) + ']' + mark)
        elif t.startswith('@'):
            if not defs.get(t):
                return None
            out.append(t + mark)
        elif t in have:
            out.append(t + mark)
        else:
            return None
    return ' '.join(out) + ';'


def fractions(sans_text, have):
    """The sans's `numr`, `dnom` and `frac` features, kept only as far as
    Rounded has their glyphs. The frac classes stay aligned: a figure keeps
    its place in @figures only with both its .numr and .dnom, so `1/2` (with
    U+2044 or a slash between figures) composes from the same glyphs, at the
    same widths, as in the sans."""
    out = ''
    for tag in ('numr', 'dnom'):
        m = re.search(r'\nfeature %s \{(.*?)\n\} %s;' % (tag, tag), sans_text, re.S)
        if not m:
            continue
        subs = []
        for ln in m.group(1).split('\n'):
            r = re.match(r'\s*sub (\S+) by (\S+);$', ln)
            if r and r.group(1) in have and r.group(2) in have:
                subs.append(f'    sub {r.group(1)} by {r.group(2)};')
        if subs:
            out += f'feature {tag} {{\n' + '\n'.join(subs) + f'\n}} {tag};\n\n'
    m = re.search(r'\nfeature frac \{(.*?)\n\} frac;', sans_text, re.S)
    if not m:
        return out
    block = m.group(1)
    local = {k: v.split() for k, v in re.findall(r'(@\w+) = \[([^\]]*)\];', block)}
    figs, numr, dnom = (local.get(k, []) for k in ('@figures', '@numerators', '@denominators'))
    keep = [(f, a, b) for f, a, b in zip(figs, numr, dnom) if f in have and a in have and b in have]
    if not keep:
        return out
    defs = {'@figures': [f for f, _, _ in keep], '@numerators': [a for _, a, _ in keep],
            '@denominators': [b for _, _, b in keep]}
    body, lookup, rules = [], None, []
    for ln in (x.strip() for x in block.split('\n')):
        lm = re.match(r'lookup (\w+) \{$', ln)
        if lm:
            lookup, rules = lm.group(1), []
            continue
        if lookup and ln == '} %s;' % lookup:
            if rules:
                body.append(f'    lookup {lookup} {{\n' + '\n'.join('        ' + r for r in rules)
                            + f'\n    }} {lookup};')
            lookup = None
            continue
        if not ln or ln.startswith('#') or not ln.endswith(';') or re.match(r'@\w+ = \[', ln):
            continue
        r = _filter_rule(ln[:-1], defs, have)
        if r:
            (rules if lookup else body).append(r if lookup else '    ' + r)
    head = ''.join(f'    {k} = [{" ".join(v)}];\n' for k, v in defs.items())
    return out + 'feature frac {\n' + head + '\n'.join(body) + '\n} frac;\n\n'


def make(sans_dir):
    sans_dir = Path(sans_dir)
    dest = sans_dir.parent / 'sans-rounded'
    shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir()
    src = {m: ufoLib2.Font.open(sans_dir / f'StrataSans-{m}.ufo') for m in MASTERS}
    glyphs = glyph_set(src[REF])
    print(f'  rounded glyphs: {len(glyphs)}', flush=True)
    # Every master, display included, is rounded from the sans master of the
    # same name, so Rounded's ink follows the sans display drawings at
    # 40-96 px (r3 reused the text outlines there: "80%" set 1% wider).
    rounded = round_masters({m: src[m] for m in TEXT + tuple(DISPLAY) + CAPTION}, glyphs)
    fea = features(src[REF].features.text, set(glyphs))
    ds = DesignSpaceDocument()
    op = AxisDescriptor(); op.tag = 'opsz'; op.name = 'Optical Size'; op.minimum = 8; op.default = 14; op.maximum = 32
    ds.addAxis(op)
    ax = AxisDescriptor(); ax.tag = 'wght'; ax.name = 'Weight'; ax.minimum = 100; ax.default = 400; ax.maximum = 900
    ax.map = list(lib.SANS_WGHT_MAP)
    ds.addAxis(ax)
    order = ['.notdef'] + [n for n in src[REF].glyphOrder if n in glyphs]
    for m, (opsz, w) in MASTERS.items():
        s = src[m]
        f = Font()
        f.info.familyName = 'Strata Sans Rounded'
        style = {100: 'Thin', 400: 'Regular', 900: 'Black'}[w]
        if opsz == 14:
            f.info.styleName = style
        elif opsz == 8:
            f.info.styleName = sans.CAPTION_STYLE[w]
        else:
            f.info.styleName = 'Display' if w == 400 else 'Display ' + style
        f.info.copyright = s.info.copyright
        for k in ('unitsPerEm', 'ascender', 'descender', 'xHeight', 'capHeight', 'versionMajor', 'versionMinor',
                  'openTypeHheaAscender', 'openTypeHheaDescender', 'openTypeHheaLineGap', 'openTypeOS2TypoAscender',
                  'openTypeOS2TypoDescender', 'openTypeOS2TypoLineGap', 'openTypeOS2WinAscent', 'openTypeOS2WinDescent',
                  'openTypeOS2Selection'):
            setattr(f.info, k, getattr(s.info, k))
        f.info.openTypeOS2WeightClass = w
        f.info.openTypeNameLicense = s.info.openTypeNameLicense
        f.info.openTypeNameLicenseURL = s.info.openTypeNameLicenseURL
        nd = s['.notdef'].copy(); lib.decompose(s, nd)
        f.layers.defaultLayer.insertGlyph(nd, '.notdef')
        for n, g in rounded[m].items():
            f.layers.defaultLayer.insertGlyph(g, n)
        f.lib['public.glyphOrder'] = order
        cats = s.lib.get('public.openTypeCategories', {})
        f.lib['public.openTypeCategories'] = {n: cats[n] for n in order if n in cats}
        f.features.text = fea
        kerning(f, s)
        path = dest / f'StrataSansRounded-{m}.ufo'
        f.save(path, overwrite=True)
        sd = SourceDescriptor(); sd.filename = path.name
        sd.location = {'Optical Size': opsz, 'Weight': w}
        sd.familyName = 'Strata Sans Rounded'; sd.styleName = f.info.styleName
        ds.addSource(sd)
    # Same named weights as Strata Sans, placed in user units (text size).
    for w, nm in ((100, 'Thin'), (200, 'ExtraLight'), (300, 'Light'), (400, 'Regular'), (500, 'Medium'),
                  (600, 'SemiBold'), (700, 'Bold'), (800, 'ExtraBold'), (900, 'Black')):
        i = InstanceDescriptor(); i.familyName = 'Strata Sans Rounded'; i.styleName = nm
        i.postScriptFontName = f'StrataSansRounded-{nm}'
        i.userLocation = {'Optical Size': 14, 'Weight': w}
        ds.addInstance(i)
    ds.write(dest / 'StrataSansRounded.designspace')
    for n in ('COPYRIGHT.txt', 'OFL.txt'):
        shutil.copyfile(sans_dir / n, dest / n)
