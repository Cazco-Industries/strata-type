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

## `27.1.1.0`: Strata Sans Rounded 2, 3 and 5

At 60 px, weight 380 (display masters), the 3 and 5 read out of family beside the 0, 2, 7, 9 and °. At 15 to 20 px their terminals ended in a bulb that turned back up. The Sans outlines, the `tnum`/`pnum` forms (one drawing) and interpolation were not the cause. It was four steps in `transforms/rounded.py`:

- **Bowl tension.** The hero-bowl pass rounds only curves that turn 80 to 100°. The quarter of the 2's, 3's and 5's bowls that runs into the terminal turns 61 to 77°, so it kept the Sans's squarish tension while the rest of the bowl went circular. At 60 px / 380 the stroke beside the terminal measured 0.78 stem (2), 0.84 (3) and 1.07 (5), against 0.96 to 1.02 on the 0, 6, 8 and 9.
- **The 5's flag.** The bar-to-upright corner took the full outer radius (2.2 stems in the display masters). That left 0.49 of the ink in a one-stem box at the corner (Sans 0.97, the 7's elbow 0.78), so the bar read stubby.
- **The 3's notch.** The notch under the flat top was filleted with a one-stem reach. That closed it into a small round counter, so the top read as a tight upper bowl.
- **Text terminals.** In the text and caption masters the Sans cuts the 2/3/5 terminals level, while the stroke arrives 17 to 28° off upright. The round cap set on that cut was wider than the stroke and pointed off its axis.

Changes, all in `rounded.py`:

- `OPEN_BOWLS`, `OPEN_TURN` and `circle_k`: one bowl tension up to the terminal.
- `FLAG` and `FLAG_OUTER = 1.0`: a smaller radius on the 5's flag corner.
- `NOTCH_CUT`: from 1.0 to 0.5 stems.
- `square_ends`, `SQUARE_PLAN` and `SQUARE_SHARE`: terminals cut square to the stroke before rounding, at half the cut in Black.

Glyphs changed: `two`, `three`, `five`, `two.pnum`, `three.pnum`, `five.pnum`.

Results:

- Stroke beside the terminal at 60 px / 380: 0.97 (2), 0.97 (3) and 1.03 (5).
- The 5's corner box: 0.77, and 0.78 at 14 px / 400.
- Text-size terminals now run along the stroke.
- Every advance width, default and `pnum`, is unchanged.
- Kerning is unchanged. Beyond the six outlines, the only changes are the 3's left side bearing in `hmtx` and the version stamps in `head`/`name`. Every other table is byte-identical.
- 0 kinks, `gate --strict` `PASS`.
- `skeleton.py`: the largest region stays 3.80 (400) and 3.63 (900).

Before/after sheets are in [`docs/rounded-digits-35/`](../../docs/rounded-digits-35/). In `dist/`, only the Rounded files and `release.json` were rebuilt. The other faces are byte-identical to `27.1.0.0` and still carry its revision. A rebuild at `27.1.1.0` would change only their `head` and `name` tables.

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
