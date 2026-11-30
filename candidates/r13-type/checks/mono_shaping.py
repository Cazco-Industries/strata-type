"""Verify default, literal and explicit Mono shaping against the compiled GSUB."""
from collections import defaultdict
from itertools import product
from pathlib import Path
import re
import sys

from fontTools.ttLib import TTFont
import uharfbuzz as hb

TARGET = re.compile(r'\.(?:liga|seq)(?:\.|$)')
PIECE = re.compile(r'\.(?:liga|seq|spacer)(?:\.|$)')


def context_rules(subtable):
    if subtable.Format == 1:
        for glyph, rule_set in zip(subtable.Coverage.glyphs, subtable.ChainSubRuleSet):
            if rule_set is None:
                continue
            for rule in rule_set.ChainSubRule:
                names = [*reversed(rule.Backtrack), glyph, *rule.Input, *rule.LookAhead]
                yield [(name,) for name in names], rule.SubstLookupRecord
    elif subtable.Format == 3:
        coverages = [*reversed(subtable.BacktrackCoverage), *subtable.InputCoverage, *subtable.LookAheadCoverage]
        yield [coverage.glyphs for coverage in coverages], subtable.SubstLookupRecord
    else:
        raise ValueError(f'Unexpected contextual format {subtable.Format}')


def ligatures(font):
    gsub = font['GSUB'].table
    lookups = gsub.LookupList.Lookup
    features = {r.FeatureTag: r.Feature.LookupListIndex for r in gsub.FeatureList.FeatureRecord}
    sources = defaultdict(set)
    for sub in (s for lookup in lookups for s in lookup.SubTable):
        for src, dest in getattr(sub, 'mapping', {}).items():
            if isinstance(dest, str):
                sources[dest].add(src)
    chars = defaultdict(set)
    for cp, glyph in font.getBestCmap().items():
        chars[glyph].add(chr(cp))

    def characters(glyph, seen=frozenset()):
        if glyph in seen:
            return set()
        return chars[glyph] | set().union(*(characters(n, seen | {glyph}) for n in sources[glyph]))

    witnesses = defaultdict(set)
    targets = defaultdict(set)
    for tag, indexes in features.items():
        if tag != 'dlig' and not tag.startswith(('ss', 'cv')):
            continue
        for index in indexes:
            lookup = lookups[index]
            for subtable in lookup.SubTable:
                if lookup.LookupType == 1:
                    for src, dest in subtable.mapping.items():
                        if TARGET.search(dest):
                            targets[tag].add(dest)
                            witnesses[tag].update(characters(src))
                elif lookup.LookupType == 6:
                    for items, records in context_rules(subtable):
                        outputs = {out for record in records
                                   for sub in lookups[record.LookupListIndex].SubTable
                                   for out in sub.mapping.values() if TARGET.search(out)}
                        if outputs:
                            targets[tag].update(outputs)
                            choices = [sorted(set().union(*(characters(glyph) for glyph in group))) for group in items]
                            witnesses[tag].update(''.join(chars) for chars in product(*choices))
    dlig = features['dlig']
    if dlig != features['ss11'] or [i for i in features['calt'] if i in dlig] != dlig:
        raise ValueError('calt, dlig and ss11 must share the ordered operator lookups')
    return witnesses, targets


def contextual_alternates(font):
    """Map each glyph to the forms the non-ligature calt lookups can give it."""
    gsub = font['GSUB'].table
    lookups = gsub.LookupList.Lookup
    features = {r.FeatureTag: r.Feature.LookupListIndex for r in gsub.FeatureList.FeatureRecord}
    alternates, seen = defaultdict(set), set()

    def collect(index):
        if index in seen:
            return
        seen.add(index)
        lookup = lookups[index]
        for subtable in lookup.SubTable:
            if lookup.LookupType == 1:
                for src, dest in subtable.mapping.items():
                    alternates[src].add(dest)
            elif lookup.LookupType == 6:
                for _, records in context_rules(subtable):
                    for record in records:
                        collect(record.LookupListIndex)
    for index in features['calt']:
        if index not in features['dlig']:
            collect(index)
    return alternates


def shaper(path, weight=None):
    face = hb.Face(path.read_bytes())
    font = hb.Font(face)
    if weight is not None:
        font.set_variations({'wght': weight})

    def shape(text, features=None):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(font, buffer, features or {})
        return tuple((font.glyph_to_string(g.codepoint), g.cluster, p.x_advance, p.y_advance, p.x_offset, p.y_offset)
                     for g, p in zip(buffer.glyph_infos, buffer.glyph_positions))
    return shape


SAMPLES = (
    'KBMG 300153Z 21008KT 10SM FEW250 M03/M08 A3012 RMK AO2 SLP210 T10281078 $',
    'TAF KIND 300520Z 3006/3112 22012G22KT P6SM -SHRA BKN040 FM301800 ////',
    '...WINTER STORM WATCH... 0xFF 18:30 12-24 www.weather.gov --> <= >=',
)

OFF = {'calt': False}
D_LIG = {**OFF, 'dlig': True}
SS11 = {**OFF, 'ss11': True}
STYLISTIC = {
    'ss03': ('&', '&&'),
    'ss08': ('==', '===', '!=', '!=='),
    'ss09': ('<<=', '>>=', '||=', '|='),
    'ss10': ('Tl', 'Fl', 'fi', 'fj', 'fl', 'ft'),
}


def checked_shape(shape, text, features=None):
    rows = shape(text, features)
    assert sum(row[2] for row in rows) == len(text) * 1217, (text, features, rows)
    return rows


def verify(path):
    with TTFont(path) as font:
        witnesses, targets = ligatures(font)
        cmap = font.getBestCmap()
        contextual = contextual_alternates(font)
    inventory = set().union(*targets.values())
    assert len(inventory) == 176, len(inventory)
    changed_samples = {}
    # aalt never offers a ligature piece ahead of a character's contextual form.
    shape = shaper(path)
    for cp, glyph in sorted(cmap.items()):
        if glyph in contextual:
            first = shape(chr(cp), {'aalt': True, 'calt': False})[0][0]
            assert first in contextual[glyph] or not PIECE.search(first), (path, chr(cp), 'aalt', first)
    for weight in (300, 400, 700):
        shape = shaper(path, weight)
        reached = set()
        for text in sorted(witnesses['dlig']):
            default = checked_shape(shape, text)
            literal = tuple((cmap[ord(ch)], i, 1217, 0, 0, 0) for i, ch in enumerate(text))
            assert checked_shape(shape, text, OFF) == literal, (path, weight, text, 'calt off')
            assert checked_shape(shape, text, D_LIG) == default, (path, weight, text, 'dlig')
            assert checked_shape(shape, text, SS11) == default, (path, weight, text, 'ss11')
            reached.update(row[0] for row in default)

        # ss09 restores three inherited arrow variants only when explicitly enabled.
        default_targets = reached & inventory
        assert len(default_targets) == 138, sorted(inventory - default_targets)
        assert targets['dlig'] - default_targets <= targets['ss09']
        covered = default_targets.copy()
        for tag, outputs in sorted(targets.items()):
            if tag in ('dlig', 'ss11'):
                continue
            features = {tag: True}
            if tag == 'cv30':
                features['ss09'] = True
            for text in sorted(witnesses[tag] | witnesses['dlig']):
                covered.update(row[0] for row in checked_shape(shape, text, features)
                               if row[0] in outputs)
        assert covered == inventory, sorted(inventory - covered)
        for tag, strings in STYLISTIC.items():
            for text in strings:
                default = checked_shape(shape, text)
                variant = checked_shape(shape, text, {tag: True})
                assert default != variant, (path, weight, tag, text)
                if tag == 'ss10':
                    assert not any(TARGET.search(row[0]) for row in default)
                    assert any(row[0].endswith('.liga.ss10') for row in variant)
        for text in SAMPLES:
            on = checked_shape(shape, text)
            off = checked_shape(shape, text, OFF)
            changes = [(i, plain, glyph) for (glyph, i, *_), (plain, _, *_) in zip(on, off)
                       if glyph != plain]
            assert changed_samples.setdefault(text, changes) == changes
        print(f'{path.name} {weight}: {len(witnesses["dlig"])} operator inputs, '
              f'{len(default_targets)} default targets, {len(covered)} with variants, '
              'literal and both fallbacks match; all advances 1217 per character')
    for sample, changes in changed_samples.items():
        print(f'{sample} ({len(sample) * 1217} units)')
        print('  ' + (', '.join(f'{i}: {plain} → {glyph}' for i, plain, glyph in changes) or 'No changes'))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('Usage: mono_shaping.py CORE_TTF FULL_TTF')
    for path in sys.argv[1:]:
        verify(Path(path))
