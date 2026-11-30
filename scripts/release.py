"""Package a versioned release bundle under dist/ from a built candidate."""
import argparse
import hashlib
import json
import shutil
import sys
from tempfile import TemporaryDirectory
from pathlib import Path
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.ttLib import TTFont
from fontTools.ttLib.woff2 import WOFF2FlavorData

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, release_version, opentype_revision
from gate import checked_build
from nerd_font import patch_desktop


FONT_TIMESTAMP = 3406620153
MONO_WEIGHTS = {300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def font_entry(dist, path):
    return {'path': path.relative_to(dist).as_posix(), 'bytes': path.stat().st_size,
            'sha256': sha256_file(path)}


def rename_desktop_variable(font, version):
    """Name the desktop variable font Strata Mono Variable, as Inter does, so
    installing it beside the statics gives two families rather than duplicates."""
    family, ps_family = 'Strata Mono Variable', 'StrataMonoVariable'
    names = font['name']
    ps_ids = {6} | {i.postscriptNameID for i in font['fvar'].instances if i.postscriptNameID != 0xFFFF}
    renamed = {}
    for name_id in ps_ids:
        old = names.getDebugName(name_id)
        if not old or not old.startswith('StrataMono-'):
            raise ValueError(f'Unexpected PostScript name {old!r} in name ID {name_id}')
        renamed[name_id] = ps_family + old[len('StrataMono'):]
    style = names.getDebugName(2)
    renamed.update({1: family, 3: f'{renamed[6]};{version}', 4: f'{family} {style}', 25: ps_family})
    for name_id in (16, 17, 18):
        names.removeNames(nameID=name_id)
    for name_id, value in renamed.items():
        names.removeNames(nameID=name_id)
        names.setName(value, name_id, 3, 1, 0x409)
    stale = [(r.nameID, r.toUnicode()) for r in names.names
             if r.toUnicode() == 'Strata Mono'
             or (r.toUnicode().startswith(('Strata Mono ', 'StrataMono-'))
                 and not r.toUnicode().startswith('Strata Mono Variable'))]
    if stale:
        raise ValueError(f'Desktop variable font keeps static names: {stale}')


def write_mono_desktop(full_ttf, directory, version):
    directory.mkdir(parents=True)
    variable = directory / 'StrataMono[wght].ttf'
    with TTFont(full_ttf, recalcTimestamp=False) as full:
        full['head'].created = full['head'].modified = FONT_TIMESTAMP
        rename_desktop_variable(full, version)
        full.save(variable)

    statics = []
    for weight, style in MONO_WEIGHTS.items():
        with TTFont(full_ttf, recalcTimestamp=False) as full:
            source_widths = {name: width for name, (width, _) in full['hmtx'].metrics.items()}
            font = instantiateVariableFont(full, {'wght': weight}, inplace=True)
            family = 'Strata Mono'
            ps_name = f'StrataMono-{style}'
            ribbi = weight in (400, 700)
            names = font['name']
            values = {1: family if ribbi else f'{family} {style}',
                      2: 'Bold' if weight == 700 else 'Regular',
                      3: f'{ps_name};{version}', 4: f'{family} {style}', 6: ps_name}
            for name_id in (16, 17, 18, 25):
                names.removeNames(nameID=name_id)
            if not ribbi:
                values.update({16: family, 17: style})
            for name_id, value in values.items():
                names.removeNames(nameID=name_id)
                names.setName(value, name_id, 3, 1, 0x409)

            os2 = font['OS/2']
            os2.usWeightClass = weight
            os2.fsSelection = (os2.fsSelection & ~0x60) | (0x20 if weight == 700 else 0x40)
            os2.panose.bProportion = 9
            head = font['head']
            head.macStyle = (head.macStyle & ~1) | int(weight == 700)
            head.created = head.modified = FONT_TIMESTAMP
            font['post'].isFixedPitch = 1
            for name, (width, _) in font['hmtx'].metrics.items():
                if width != source_widths[name]:
                    raise ValueError(f'{ps_name}: unexpected advance {width} for {name}')

            output = directory / f'{ps_name}.ttf'
            font.save(output)
            statics.append(output)
    return variable, statics


def package_dist(cand: str, icon_set: str = 'r15-refined', icons_dir: str | None = None,
                 nerd_patcher_zip: Path | None = None, fontforge_python: str = 'python3') -> dict:
    _, build_dir, report, _ = checked_build(cand, icons_dir)
    ver = release_version()
    if report['subset'] != 'core':
        raise ValueError('Release requires a core build; run make build with SUBSET=core')
    if report['version'] != ver:
        raise ValueError(f"Build version {report['version']} does not match release version {ver}; run make build")

    dist = ROOT / 'dist'
    with TemporaryDirectory(prefix='dist.tmp-', dir=ROOT) as tmp:
        stage = Path(tmp) / 'bundle'
        release = write_bundle(stage, build_dir, report, cand, icon_set, ver, nerd_patcher_zip, fontforge_python)
        previous = Path(tmp) / 'previous'
        if dist.exists():
            dist.rename(previous)
        try:
            stage.rename(dist)
        except BaseException:
            if previous.exists():
                previous.rename(dist)
            raise

    print(f'dist packaged: version {ver} ({cand} + {icon_set})', flush=True)
    return release


def write_bundle(dist, build_dir, report, cand, icon_set, ver, nerd_patcher_zip=None,
                 fontforge_python="python3"):
    _, rev_str = opentype_revision(ver)
    (dist / 'fonts' / 'core').mkdir(parents=True)
    (dist / 'fonts' / 'full').mkdir(parents=True)

    release = {
        'version': ver,
        'opentypeRevision': rev_str,
        'typeCandidate': cand,
        'iconSet': icon_set,
        'fonts': {},
        'icons': {},
    }
    for face, info in report['faces'].items():
        ttf_name = info['ttf']
        woff_name = info['woff2']
        shutil.copyfile(build_dir / ttf_name, dist / 'fonts' / 'core' / ttf_name)
        shutil.copyfile(build_dir / woff_name, dist / 'fonts' / 'core' / woff_name)
        full_ttf = ROOT / info['full_ttf']
        full_woff_out = dist / 'fonts' / 'full' / woff_name
        with TTFont(full_ttf, recalcTimestamp=False) as ft:
            ft['head'].created = ft['head'].modified = FONT_TIMESTAMP
            ft.flavor = 'woff2'
            if face in ('sans', 'serif', 'mono', 'sans-rounded'):
                ft.flavorData = WOFF2FlavorData(transformedTables=('glyf', 'loca', 'hmtx'))
            ft.save(full_woff_out)
        release['fonts'][face] = {
            'coreWoff2': f'fonts/core/{woff_name}',
            'coreWoff2Bytes': (dist / 'fonts' / 'core' / woff_name).stat().st_size,
            'coreWoff2Sha256': sha256_file(dist / 'fonts' / 'core' / woff_name),
            'coreTtf': f'fonts/core/{ttf_name}',
            'coreTtfBytes': (dist / 'fonts' / 'core' / ttf_name).stat().st_size,
            'coreTtfSha256': sha256_file(dist / 'fonts' / 'core' / ttf_name),
            'fullWoff2': f'fonts/full/{woff_name}',
            'fullWoff2Bytes': full_woff_out.stat().st_size,
            'fullWoff2Sha256': sha256_file(full_woff_out),
        }

        if face == 'mono':
            variable, statics = write_mono_desktop(full_ttf, dist / 'fonts' / 'desktop', ver)
            mono = release['fonts']['mono']
            mono['desktopVariable'] = font_entry(dist, variable)
            mono['desktopStatic'] = [font_entry(dist, path) for path in statics]
            if nerd_patcher_zip is not None:
                nerd = patch_desktop(statics, dist / 'fonts' / 'nerd', nerd_patcher_zip,
                                     fontforge_python, ver)
                mono['nerd'] = [font_entry(dist, path) for path in nerd]

    shutil.copytree(build_dir / 'icons', dist / 'icons')
    (dist / 'icons' / 'typecheck.log').unlink(missing_ok=True)
    (dist / 'icons' / 'filled' / 'typecheck.log').unlink(missing_ok=True)
    shutil.copytree(build_dir / 'licenses', dist / 'licenses')

    if nerd_patcher_zip is not None:
        notices = sorted((dist / 'licenses' / 'nerd-fonts').iterdir())
        release['fonts']['mono']['nerdLicenses'] = [font_entry(dist, path) for path in notices]

    manifest = json.loads((dist / 'icons' / 'manifest.json').read_text())
    release['icons'] = {
        'count': len(manifest['icons']),
        'strokeWidth': manifest['stroke_width'],
        'woff2': 'icons/StrataIcons.woff2',
        'woff2Bytes': (dist / 'icons' / 'StrataIcons.woff2').stat().st_size,
        'woff2Sha256': sha256_file(dist / 'icons' / 'StrataIcons.woff2'),
        'manifest': 'icons/manifest.json',
    }
    filled_manifest_path = dist / 'icons' / 'filled' / 'manifest.json'
    if filled_manifest_path.is_file():
        fman = json.loads(filled_manifest_path.read_text())
        release['iconsFilled'] = {
            'count': len(fman['icons']),
            'woff2': 'icons/filled/StrataIconsFilled.woff2',
            'woff2Bytes': (dist / 'icons' / 'filled' / 'StrataIconsFilled.woff2').stat().st_size,
            'woff2Sha256': sha256_file(dist / 'icons' / 'filled' / 'StrataIconsFilled.woff2'),
            'manifest': 'icons/filled/manifest.json',
        }
    (dist / 'release.json').write_text(json.dumps(release, indent=2) + '\n')
    return release


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--cand', default='r13-type')
    p.add_argument('--icon-set', default='r15-refined')
    p.add_argument('--icons-dir')
    p.add_argument('--nerd-patcher-zip', type=lambda path: Path(path).expanduser().resolve())
    p.add_argument('--fontforge-python', default='python3')
    args = p.parse_args()
    package_dist(args.cand, args.icon_set, args.icons_dir,
                 args.nerd_patcher_zip, args.fontforge_python)


if __name__ == '__main__':
    main()
