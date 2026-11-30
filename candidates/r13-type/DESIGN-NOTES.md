# `r13-type` Design & Quality Refinement Notes (`v27.1.0.0`)

Every change below is deterministic and generated from `candidates/baseline/fonts/` by `candidates/r13-type/transforms/apply.py` (with the new `transforms/refine.py` pass) plus compiler hygiene in `scripts/build.py` and `scripts/common.py`. Upstream copyright notices and OFL 1.1 licensing remain verbatim; zero external outlines were copied, traced, or imported.

`r13-type` preserves 100% of the hill-climbed `r12-type` optical design (including Serif's monotonic 9–13 px caption fade, Sans/Rounded `+0.000%` Regular/Rounded ink-width parity, and Mono's `ccmp` `℉`/`℃` decomposition) while closing every remaining core FontBakery `FAIL`, interpolation kink, weather-telemetry fallback gap, and cross-face metadata inconsistency so **`.venv/bin/python -I scripts/run.py gate --cand r13-type --strict`** passes with **`quality_status: PASS`** across all four variable faces.

## Summary of Changes (`r12-type` → `r13-type`)

| Face | Changes in `r13-type` | Result (`gate --strict` & `checks`) |
| --- | --- | --- |
| **Strata Sans** | Decomposed transformed bases first and applied unanimous cross-layer nested component flattening (cutting added outline points by 76% while maintaining 0 master-incompatible glyphs); fixed buried segment overlap in `interrobang` (`U+203D` / `U+2E18`); classified Full-set `uni0488`/`uni0489` as `GDEF` marks; standardized `opsz` axis label to `Optical Size`; capitalized `I` in `cv08`/`ss09` labels; enabled unhinted 7-byte `prep` smart-dropout + `gasp` + recalculated `OS/2.xAvgCharWidth` + lossless WOFF2 `hmtx` transform (`114,244 B` core / `422,960 B` full). | `101 PASS · 1 WARN (soft_hyphen) · 0 FAIL · 0 ERROR` · `0` interpolation findings · `0` `vfkinks`. |
| **Strata Sans Rounded** | Expanded repertoire from `108 → 147` codepoints (`141 → 213` glyphs incl. `.notdef`) with 39 added weather-telemetry codepoints (`· • ‒ – — …   µ × ÷ ′ ″ ‰ ⁰ ¹ ² ³ ⁴–⁹ ⅓ ⅔ ⅛ ⅜ ⅝ ⅞ ← ↑ → ↓ ↔ ↕ ↖ ↗ ↘ ↙`) plus 20 `.numr`/`.dnom` fraction digits and `frac`/`numr`/`dnom` features for automatic `U+2044` fractions; added dedicated sharp-crotch / `0.35×`-tip arrow pen (0 added crossings, `↑`/`↓` center alignment matching Sans); standardized `opsz` label to `Optical Size`; added `cv08` UI label + capitalized `I` in `ss09`; enabled unhinted `prep` smart-dropout + `gasp` (`101,768 B` core). | `101 PASS · 0 WARN · 0 FAIL · 0 ERROR` · `0` interpolation findings · `0` `vfkinks` · `0.00%` max width diff across 10 locations × 16 strings · `make checks` PASS across all 10 telemetry strings (`+0.000%` on `1⁄2 in`, `½–¾`, `12 mph ↗`, `2.4 m/s²`). |
| **Strata Serif** | Harmonized outlier handle ratios in `m02` Caption Black (`dagger`, `daggerdbl`, `f.ligalong`) eliminating all 5 inherited Source Serif 4 interpolation kinks and FontBakery `f_f_*` kinks; added caption `f`-ligature release via GSUB `FeatureVariations` (`f → f.noliga` at `opsz 8–11.5 px`) so 9–11 px words stay open while `12–60 px` retain all 9 `liga` ligatures + variable `GDEF` `LigCaretList` carets; flattened nested components across all 9 masters + `fade.12`/`fade.13` sparse layers; standardized weight 600 spelling `Semibold` → `SemiBold`; cleared dangling `STAT` `ital` link to nonexistent Italic; enabled unhinted `prep` smart-dropout + `gasp` + recalculated `OS/2.xAvgCharWidth` + lossless WOFF2 `hmtx` (`296,820 B` core). | `102 PASS · 3 WARN (opsz=20, STAT ital upright-only, soft_hyphen) · 0 FAIL · 0 ERROR` · `0` interpolation findings (down from `5` kinks) · `0` `vfkinks`. |
| **Strata Mono** | Added linearly interpolated `StrataMono-m02.ufo` (`Regular`, `wght=400`, `usWeightClass=400`, lerped vertical metrics) as the default master so `Strata Mono` natively defaults to `Regular` (`StrataMono-Regular`) everywhere; enforced strict `1217`-unit single-width invariant (`_part.numbersign` normalized, `advanceWidthMax = 1217`, `numberOfHMetrics = 1`); fitted all 18 vulgar fractions cleanly inside the `1217` cell with zero overhang or adjacent collision across `300–700`; raised superscript digits (`¹²³⁰⁴⁵⁶⁷⁸⁹`, `dy 639 → 860`, `y/cap 0.62..1.09`) to match Sans and Serif without altering fractions (`*.numr`); stripped illegal ISO 15924 script tags (`zinh`, `zyyy`); dropped stray `Abreve`/`breve.case` from core subset; flattened nested components & decomposed transformed components; fixed 5 buried segment overlaps in ligatures (`#?`, `$>`, `<$`, `<$>`); populated accurate `cvParameters` UI labels for all 19 unlabeled/mislabelled `cv*` sets (fixing duplicate `'Hexagonal asterisk'` on `cv29` → `'Round curly braces'`); enabled unhinted `prep` smart-dropout + `gasp` + lossless WOFF2 `hmtx` (`63,412 B` core). | `98 PASS · 4 WARN · 0 FAIL · 0 ERROR` · `0` interpolation findings · `0` `vfkinks` · default `wght=400` (`Regular`). |

## Verification Commands

```sh
.venv/bin/python -I candidates/r13-type/transforms/apply.py
make build  CAND=r13-type SUBSET=core
.venv/bin/python -I scripts/run.py gate --cand r13-type --strict
make checks CAND=r13-type
.venv/bin/python -I candidates/r13-type/checks/vfkinks.py build/r13-type
.venv/bin/python -I candidates/r13-type/checks/widths.py build/r13-type
.venv/bin/python -I scripts/run.py verify
make dist   CAND=r13-type
```
