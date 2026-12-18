# Strata Type & Icon System Documentation

Reference documentation, versioning specification, and naming review for the **Strata** typeface family and icon library (**Release `27.2.0.0`**).

## Release `27.2.0.0` (round-top 3 and upright 5)

Release `27.2.0.0` changes two default figures in **Strata Sans** and **Strata Sans Rounded**:

- **The 3 has a round top.** It is Inter's own 3, in every 3 form: default/tabular, `.pnum`, superior, inferior, numerator, denominator, circled and squared, and the fractions built from them. The flat-top 3 that was the default through `27.1.x` stays the `cv09` and `salt` alternate.
- **The 5's upright is vertical.** Its bar and bowl keep their shape.

Rounded is derived from the Sans, so the two faces still match. Every figure advance is unchanged, including default, `.pnum` and fraction forms, so no layout moves. Kerning changes only for minus–3 and 3–degree, plus 1 unit on five minus pairs in Thin.

In `dist/`, only `fonts/{core,full}/StrataSans.*`, `fonts/{core,full}/StrataSansRounded.*` and `release.json` changed. The Serif and Mono binaries and the icons are byte-identical to `27.1.0.0`.

A Serif regenerated from this source would differ slightly, because its weight calibration samples the Sans ink. See the notes. For `27.2.0.0`, the Sans and Rounded `head.fontRevision` is `27.020` and name ID 5 is `Version 27.020;27.2.0.0`.

Cause, change and measurements: [`candidates/r13-type/DESIGN-NOTES.md`](../candidates/r13-type/DESIGN-NOTES.md). Before/after sheets: [`round-3-upright-5/`](round-3-upright-5/).

## Release `27.1.1.0` (Strata Sans Rounded figures)

Release `27.1.1.0` is a patch that redraws the derived 2, 3 and 5 in **Strata Sans Rounded** (`two`, `three`, `five` and their `.pnum` forms; both widths):

- The bowls have one tension up to their terminals.
- The 5's flag keeps its corner.
- The 3's notch under its flat top stays a V.
- Text-size terminals are cut square to the stroke before they are rounded.

Every advance width and all kerning are unchanged. In `dist/`, only `fonts/{core,full}/StrataSansRounded.*` and `release.json` changed. The Sans, Serif and Mono binaries and the icons are byte-identical to `27.1.0.0`, so they keep that release's `27.010` revision.

Cause and measurements: [`candidates/r13-type/DESIGN-NOTES.md`](../candidates/r13-type/DESIGN-NOTES.md). Before/after sheets: [`rounded-digits-35/`](rounded-digits-35/). The versioning table below shows the `27.1.0.0` values. For `27.1.1.0`, Rounded's `head.fontRevision` is `27.011` and name ID 5 is `Version 27.011;27.1.1.0`.

## Release `27.1.0.0` Summary

The blind council hill-climb concluded on **2026-11-22** (`v27.0.0.0`). Release **`27.1.0.0`** refines all four variable typefaces in **`r13-type`** (zero core FontBakery `FAIL`s, zero `ERROR`s, zero interpolation findings, `--strict` gate `PASS`, `147`-codepoint weather-complete `Strata Sans Rounded` with `frac` and sharp-crotch arrows, caption `f`-ligature release + `GDEF` ligature carets on `Strata Serif`, native `Regular 400` default + raised superscripts + cell-fitted fractions on `Strata Mono`, lossless WOFF2 `hmtx` compression, and unified `Optical Size` / `SemiBold` / `cv*` metadata) and ships the expanded **`r15-refined`** **90-icon** library (`71` refined icons + `19` new snow/ice/everyday weather icons) in both **Outline** and **Filled** variants (each supporting Monochrome and Multi-Tone Colored rendering via `<g data-layer="…">`), authored through `draw-icons` (`icons/source/*.svg` + `icons/layers.json` → `scripts/sync_icons.py` + `scripts/sync_filled_icons.py` → `candidates/r13-type/{icons,icons-filled}/` → `dist/icons/`) and verified by controlled multi-model audits.

| Deliverable | Source Set | Canonical Source in Repo | Release Output (`dist/`) | Status |
| --- | --- | --- | --- | --- |
| **Typefaces** (4 variable faces + Mono desktop/Nerd) | `r13-type` | `candidates/r13-type/transforms/` | `dist/fonts/{core,full,desktop,nerd}/` | Released (`v27.1.0.0`), core `--strict` gate `PASS` (`0` FAILs / `0` kinks), wired into Strata-Weather (`PR #344`, 2026-12-02) |
| **Mono desktop** (variable and 5 static TTFs) | `r13-type` full coverage | `candidates/r13-type/transforms/mono.py` | `dist/fonts/desktop/` | Packaged |
| **Mono Nerd Font Mono** (5 static TTFs) | Strata Mono and Nerd Fonts 3.5.1 | `upstream.lock.json` | `dist/fonts/nerd/` | Packaged |
| **Icons — Outline** (90 SVGs + React + WOFF2) | `r15-refined` | `icons/source/` + `icons/layers.json` → `candidates/r13-type/icons/` | `dist/icons/{svg,react,StrataIcons.woff2}` | Packaged (`27.1.0.0`), `draw-icons` lint `0/0` & TSX-typechecked, not yet wired into Strata-Weather |
| **Icons — Filled** (90 SVGs + React + WOFF2) | `r15-refined` | Derived from `icons/source/` via `scripts/sync_filled_icons.py` → `candidates/r13-type/icons-filled/` | `dist/icons/filled/{svg,react,StrataIconsFilled.woff2}` | Packaged (`27.1.0.0`), gate-validated & TSX-typechecked, not yet wired into Strata-Weather |

> [!NOTE]
> **Bookmarked future work (on hold until owner approval):**
> - **Strata Math** font face
> - Noto multi-script coverage merge & Nerd Font patching for `Strata Mono`
> - Full Windows glyph-level TrueType hinting (unhinted smart-dropout `prep` + `gasp` is now enabled in `r13-type`)
> - Integration into `strata-weather` (requires a `DESIGN.md` update)

## Annual Versioning (`27.xx.xx.xx`)

Strata Type uses an **annual 4-part version scheme** (`YY.minor.patch.build`), anchored to the target release year series (`27` for the 2027 series):

| Artifact | Format | `27.1.0.0` Value |
| --- | --- | --- |
| [`VERSION`](../VERSION), [`dist/release.json`](../dist/release.json), `build.json`, `icons/manifest.json` | `YY.minor.patch.build` | `27.1.0.0` |
| Git tag (intended release tag) | `vYY.minor.patch.build` | `v27.1.0.0` |
| Python [`pyproject.toml`](../pyproject.toml) (PEP 440) | `YY.minor.patch.build` | `27.1.0.0` |
| Node [`package.json`](../package.json) & [`package-lock.json`](../package-lock.json) (SemVer) | `YY.minor.patch` | `27.1.0` |
| OpenType `head.fontRevision` (16.16 Fixed) | `YY.mmP` (`minor` 00–99, `patch` 0–9) | `27.010` |
| OpenType `name` ID 5 (`Version`) | `Version YY.mmP;YY.minor.patch.build` | `Version 27.010;27.1.0.0` |
| OpenType `name` ID 3 (`Unique ID`) | `<PostScriptName>;YY.minor.patch.build` | `StrataSans-Regular;27.1.0.0` |

## System Overview

| Name | Role | Upstream Base | License | Core WOFF2 | Full WOFF2 |
| --- | --- | --- | --- | ---: | ---: |
| **Strata Sans** | UI reading, labels, headlines, body | Inter 4.1 | SIL OFL 1.1 | 111.6 KiB | 413.0 KiB |
| **Strata Sans Rounded** | Standalone numbers & weather readouts | Derived from Strata Sans | SIL OFL 1.1 | 99.4 KiB | 99.3 KiB |
| **Strata Serif** | Answer line & editorial headlines | Source Serif 4 (4.005) | SIL OFL 1.1 | 289.9 KiB | 649.7 KiB |
| **Strata Mono** | Code, terminal, technical data | Fira Code 6.2 | SIL OFL 1.1 | 61.9 KiB | 161.3 KiB |
| **Strata Icons (Outline)** | Weather & UI icon library (90 icons, mono + color) | Original + Lucide (ISC) + Hugeicons Free (MIT) | ISC & MIT | 8.9 KiB (font) / 90 SVGs | — |
| **Strata Icons (Filled)** | Solid companion library (90 icons, mono + color) | Derived from Strata Icons outline sources | ISC & MIT | 7.3 KiB (font) / 90 SVGs | — |

All four faces share harmonized vertical metrics (`typoAsc ≈ 0.969`, `typoDesc ≈ −0.241`), aligned x-height/cap-height proportions, default tabular figures, and weather-first typography (`°`, `−`, `℉`, `℃`, fractions, arrows).

Strata Mono has coding ligatures on by default. For literal METAR and TAF text,
use `font-variant-ligatures: no-contextual` or `font-feature-settings: "calt" 0`.
With `calt` off, `dlig` or `ss11` turns the coding ligatures back on. `ss10`
adds text ligatures such as `fi`, `fl` and `Tl`.

## Documents

| Document | Contents |
| --- | --- |
| [fonts.md](fonts.md) | Complete specification and usage guide for `Strata Sans`, `Strata Sans Rounded`, `Strata Serif`, and `Strata Mono`: metrics, axes, named instances, defaults, OpenType features, character coverage, and CSS recipes. |
| [icons.md](icons.md) | Complete specification and 90-icon catalog for `Strata Icons` (`r15-refined`): grid/stroke contract, delivery formats (SVG, React TSX, WOFF2), `data-layer` multi-tone tinting, Strata-Weather mapping, and extension rules. |
| [naming-review.md](naming-review.md) | Baseline `27.0.0.0` audit of font family names, OpenType binary metadata (`name`/`fvar`/`STAT` — P0 items resolved in `27.0.0.0`), OpenType feature labels, initial 71 icon stems, React exports, `data-layer` tokens, and naming rules followed by all 19 new `27.1.0.0` stems. |

Related repository files:
- [DESIGN-BRIEF.md](../DESIGN-BRIEF.md) — Original design direction and license hygiene rules.
- [README.md](../README.md) — Build, gate, check, release packaging, and local specimen site instructions.
- [licenses/RFN.md](../licenses/RFN.md) — Reserved Font Name policy and required license notices.
- [candidates/r13-type/DESIGN-NOTES.md](../candidates/r13-type/DESIGN-NOTES.md) — Engineering and quality-gate refinement notes for the `r13-type` release build (`r12-type/DESIGN-NOTES.md` retains the caption-fade calibration record).

## Rebuilding & Packaging a Release

```sh
# 1. Regenerate r13-type UFO masters deterministically from candidates/baseline/fonts/
.venv/bin/python -I candidates/r13-type/transforms/apply.py

# 2. Lint flat draw-icons sources and sync layered outline + filled SVGs
node ~/.agents/skills/draw-icons/scripts/icons.js lint
.venv/bin/python -I scripts/sync_icons.py
.venv/bin/python -I scripts/sync_filled_icons.py

# 3. Build core fonts + r15-refined outline & filled icons, strict gate, and check
make build  CAND=r13-type SUBSET=core
.venv/bin/python -I scripts/run.py gate --cand r13-type --strict
make checks CAND=r13-type

# 4. Package the web fonts, desktop TTFs, icons, and manifest
make dist   CAND=r13-type

# 5. Regenerate local specimen site + Weather Iconography Guide (site/index.html + site/symbols.html)
make site   FORCE=1
```

To package the Nerd Font Mono TTFs too, download `FontPatcher.zip` from the
Nerd Fonts release pinned in [`upstream.lock.json`](../upstream.lock.json),
and point `FONTFORGE_PYTHON` at a Python with FontForge bindings (FontForge
is not part of the project's uv environment).

```sh
make nerd CAND=r13-type NERD_PATCHER_ZIP=/path/to/FontPatcher.zip FONTFORGE_PYTHON=/path/to/python3
```

`make dist` with the same two variables does the same thing. Without them,
`make dist` rebuilds `dist/` with no `dist/fonts/nerd/`, so use `make nerd`
for release builds. The archive's checksum is checked before it is used.

## Licensing Summary

- **Fonts (SIL OFL 1.1):** Zero upstream Reserved Font Names (`Inter`, `Source`, `Fira`) appear in any compiled binary `name` table. Bundled verbatim upstream licenses and copyright notices in `licenses/` and `dist/licenses/` must accompany every distribution.
- **Strata Mono Nerd Font Mono** ships the Mono OFL notice, the Nerd Fonts MIT and OFL notices, and the licence of every bundled icon set (CC BY 4.0, MIT, Apache 2.0, OFL 1.1 and the Unlicense; `GLYPH-SOURCES.md` maps each set to its licence), all in [`dist/licenses/nerd-fonts/`](../dist/licenses/nerd-fonts/).
- **Icons (ISC & MIT):** Retain the Lucide ISC notice, verbatim Feather MIT notice, and Hugeicons Free Stroke Rounded MIT notice (`licenses/lucide-LICENSE`, `licenses/feather-LICENSE`, `licenses/hugeicons-free-LICENSE.md`, `dist/licenses/`, `dist/icons/licenses/`, and `candidates/r13-type/icons/LICENSES.md`).
- **Proprietary references:** SF Pro, SF Rounded, New York, SF Symbols, Berkeley Mono, and Hugeicons Pro were never copied, traced, exported, or included as assets.
