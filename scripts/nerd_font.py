"""Add the locked Nerd Fonts Mono symbols to the desktop instances."""
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from fontTools.fontBuilder import buildCmapSubTable
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.ttLib.tables.ttProgram import Program

from common import ROOT, opentype_revision


def add_symbols(base, patched):
    """Keep the original glyph IDs, outlines, and layout tables."""
    cmap = base.getBestCmap()
    patched_cmap = patched.getBestCmap()
    glyphs = base['glyf']
    metrics = base['hmtx']
    symbols = patched['glyf']
    order = base.getGlyphOrder().copy()
    new_codepoints = sorted(patched_cmap.keys() - cmap.keys())
    if not new_codepoints or base['head'].unitsPerEm != patched['head'].unitsPerEm:
        raise ValueError('The patched font must add symbols at the source UPM')
    added = {}
    for cp in new_codepoints:
        source_name = patched_cmap[cp]
        name = f'nerd.{cp:04X}'
        if name in glyphs:
            raise ValueError(f'Symbol glyph name already in use: {name}')
        coordinates, endpoints, flags = symbols[source_name].getCoordinates(symbols)
        glyph = Glyph()
        glyph.numberOfContours = len(endpoints)
        glyph.coordinates = coordinates
        glyph.endPtsOfContours = endpoints
        glyph.flags = flags
        glyph.program = Program()
        glyph.program.fromBytecode([])
        glyphs[name] = glyph
        metrics[name] = (1217, patched['hmtx'][source_name][1])
        order.append(name)
        added[cp] = name
    base.setGlyphOrder(order)
    subtables = base['cmap'].tables
    bmp = {cp: name for cp, name in added.items() if cp < 0xFFFF}
    for subtable in subtables:
        if subtable.isUnicode() and subtable.format in (4, 12):
            subtable.cmap.update(bmp if subtable.format == 4 else added)
    if not any(sub.format == 12 and sub.platformID == 3 and sub.platEncID == 10 for sub in subtables):
        subtables.append(buildCmapSubTable(cmap | added, 12, 3, 10))
    base['OS/2'].recalcUnicodeRanges(base)

    # Combining marks, zero-width space and BOM keep their zero advance, as in
    # the desktop statics; every other glyph, symbols included, is one cell.
    for name, (advance, _) in metrics.metrics.items():
        if advance not in (0, 1217):
            raise ValueError(f'Expected a single-cell or zero advance for {name}, got {advance}')


def patch_desktop(static_fonts, out, archive, fontforge_python, version):
    """Patch each static instance using the pinned archive and add its symbols."""
    lock = json.loads((ROOT / 'upstream.lock.json').read_text())
    patcher = next(item for item in lock['optionalArtifacts'] if item['id'] == 'nerd-fonts-patcher')
    if hashlib.sha256(archive.read_bytes()).hexdigest() != patcher['sha256']:
        raise ValueError(f'Wrong Nerd Fonts patcher archive. Expected {patcher["url"]}')
    _, revision = opentype_revision(version)
    out.mkdir(parents=True)
    outputs = []
    with TemporaryDirectory(prefix='strata-nerd-') as scratch:
        work = Path(scratch)
        with ZipFile(archive) as zipped:
            zipped.extractall(work)
        for source in static_fonts:
            result = subprocess.run([
                fontforge_python, '-I', str(work / 'font-patcher'), str(source),
                '--complete', '--mono', '--careful', '--quiet', '--outputdir', str(work),
            ], cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            if result.returncode:
                raise RuntimeError(f'Patching {source.name} failed:\n{result.stdout}')
            patched_path, = work.glob('*.ttf')
            with TTFont(source, recalcTimestamp=False) as base, TTFont(patched_path) as patched:
                add_symbols(base, patched)
                names = base['name']
                patch_names = patched['name']
                for name_id in (1, 2, 4, 6, 16, 17):
                    names.removeNames(nameID=name_id)
                    value = patch_names.getDebugName(name_id)
                    if value is not None:
                        names.setName(value, name_id, 3, 1, 0x409)
                names.removeNames(nameID=18)
                names.setName(f'{names.getDebugName(6)};{version}', 3, 3, 1, 0x409)
                names.setName(f'Version {revision};{version}', 5, 3, 1, 0x409)
                output = out / patched_path.name
                base.save(output)
                outputs.append(output)
            patched_path.unlink()
    return outputs
