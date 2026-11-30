#!/usr/bin/env python3
"""Sync flat draw-icons sources (icons/source/*.svg + icons/layers.json)
into layered Strata Icons candidate SVGs (candidates/r13-type/icons/*.svg)."""
from itertools import groupby
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import icons as strata_icons  # noqa: E402

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)

SOURCE_DIR = ROOT / "icons" / "source"
LAYERS_PATH = ROOT / "icons" / "layers.json"
TARGET_DIR = ROOT / "candidates" / "r13-type" / "icons"

SVG_HEADER = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
    'viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.875" stroke-linecap="round" stroke-linejoin="round">'
)


def serialize_child(el: ET.Element) -> str:
    tag = el.tag.split("}")[-1]
    attrs = " ".join(f'{k}="{v}"' for k, v in el.attrib.items())
    return f"<{tag} {attrs} />"


def main() -> None:
    layers_map: dict[str, list[str | None]] = json.loads(LAYERS_PATH.read_text())
    sources = sorted(p for p in SOURCE_DIR.glob("*.svg") if p.is_file())
    if not sources:
        raise SystemExit(f"No source SVGs found in {SOURCE_DIR}")

    existing = {p.stem for p in TARGET_DIR.glob("*.svg")}
    source_stems = {p.stem for p in sources}

    orphan_layers = sorted(set(layers_map) - source_stems)
    if orphan_layers:
        raise SystemExit(f"Orphan entries in layers.json: {orphan_layers}")

    # Preflight: parse, layer-map, and validate EVERY icon in memory before touching TARGET_DIR.
    prepared: list[tuple[Path, str]] = []
    layered_count = 0
    for src in sources:
        stem = src.stem
        root = ET.fromstring(src.read_text())
        children = list(root)
        if not children:
            raise SystemExit(f"{stem}: source SVG has no child elements")
        if stem in layers_map:
            layer_list = layers_map[stem]
            if len(layer_list) != len(children):
                raise SystemExit(
                    f"{stem}: element count ({len(children)}) != layers.json ({len(layer_list)})"
                )
            for layer in layer_list:
                if layer is not None and layer not in strata_icons.LAYERS:
                    raise SystemExit(f"{stem}: unknown layer {layer!r} in layers.json")
            groups = []
            for layer, items in groupby(zip(layer_list, children), key=lambda pair: pair[0]):
                inner = "".join(serialize_child(el) for _, el in items)
                if layer is None:
                    groups.append(inner)
                else:
                    groups.append(f'<g data-layer="{layer}">{inner}</g>')
            body = "".join(groups)
            layered_count += 1
        else:
            body = "".join(serialize_child(el) for el in children)

        out_svg = f"{SVG_HEADER}\n  {body}\n</svg>\n"
        if "data-waive-" in out_svg:
            raise SystemExit(f"{stem}: source waiver attribute leaked into candidate SVG")
        parsed = ET.fromstring(out_svg)
        errors = strata_icons.validate(parsed)
        if errors:
            raise SystemExit(f"Preflight validation failed for {stem}: {errors}")
        prepared.append((TARGET_DIR / f"{stem}.svg", out_svg))

    for stale in sorted(existing - source_stems):
        (TARGET_DIR / f"{stale}.svg").unlink()

    for target, out_svg in prepared:
        target.write_text(out_svg)

    added = sorted(source_stems - existing)
    removed = sorted(existing - source_stems)
    delta = f" (+{len(added)} added, -{len(removed)} removed)" if (added or removed) else ""
    print(f"Synced {len(prepared)} icons ({layered_count} layered){delta} into {TARGET_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
