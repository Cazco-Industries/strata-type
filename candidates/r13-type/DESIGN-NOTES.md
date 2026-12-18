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

## `27.2.0.0`: round-top 3 and upright 5 (Strata Sans and Strata Sans Rounded)

The 3 and 5 read oddly in the big temperature (59.85 px, weight 380). The owner chose a round-top 3 and an upright 5. Both changes are made in the Sans transforms, and Rounded, derived from the Sans, follows.

Where the old shapes came from:

- **Flat-top 3.** Inter's default 3 has a round top. `keys.py` swapped it with Inter's flat-top alternate (`three.1`, Inter's `cv09`) in every 3 form, and relabelled `cv09` "Round-top three". Rounded inherited the flat top from the Sans, along with the notch under its bar that `SOFT_NOTCH` and `NOTCH_CUT` were written for.
- **Slanted 5.** This is Inter's own 5; no transform touched it. Its upright leaned 3.8° off vertical at 60 px / 380 and 7.2° at 14 px Thin (outer edge).

Changes:

- `keys.py`: `SWAP` keeps only the 6 and 9, so every 3 form uses Inter's round-top 3. That covers default/tabular, `.pnum`, `.tf`, superior, inferior, numerator, denominator, circled and squared, and the fractions built from them. The flat-top 3 stays the `cv09` and `salt` alternate, under Inter's own label "Flat-top three". `ss01` ("Classic digits") no longer swaps the 3 to the flat top (`classic_keeps_three`), because the round top is now the default.
- `keys.py`, `five_upright`: the 5's upright turns vertical about the height where it meets the bowl. The bowl and its join keep their points. The upright's foot moves right (16 units in the Regular) and the bar's left end moves left. Applies to `five`, `five.dnom` and `five.sups`; the other 5 forms and the fractions use these as components.
- `sans.py`, `keep_three_advances`: the 3's `.pnum`, numerator/denominator and superior/inferior forms keep their 27.1 advances in the text and display masters. The drawing is re-centred by whole units; a fractional shift changed rounding and put a kink in Rounded's Thin 3.
- `rounded.py`: the 3 leaves `SOFT_TURNS` and `SOFT_NOTCH`, since the round-top 3 has no notch. New `BOWL_ENDS_KEPT` / `BOWL_MAX_K`: the bowl pass now leaves the 3's terminal ends alone (curves whose handle runs past the tangent leg). Moving the Thin terminal's end kinked it between the optical sizes, which held the 3's display bowls at share 0.5, squarer than the 0, 6, 8 and 9 (0.14 against 0.00). With the ends left alone, the 3 takes share 1.0 like the others.
- `rounded.py`, `loops`: the superior, numerator and denominator 5s (and ⅝) have a bar that is short beside the full-size radii, so two fillets meet at its top-left corner. With the upright vertical, that corner's fillet in the display Thin ran along the underside of the bar. Once converted to quadratic curves it crossed the bar, a twisted loop at opsz 17 to 32, weight 100. `rough` now counts such loops along with kinks, so the fillet search takes the next pen. These four glyphs use pen 0.85 instead of 1.0 in all nine masters.

Measured on unhinted FreeType rasters (1 px = 1 font unit), with lengths in stems of the 1. Squareness of a bowl's outer corner is 0 for a circle and 1 for a box.

| 60 px / 380 (opsz 32) | 3 upper / lower | 0 | 2 | 5 | 6 | 8 upper / lower | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rounded squareness | −0.01 / 0.00 (27.1: 0.70 flat top / 0.00) | 0.00 | 0.07 | −0.01 | 0.00 | 0.01 / −0.01 | 0.00 |
| Rounded stroke at 45° | 0.97 / 0.97 | 1.01 | 0.99 | 0.96 | 0.96 | 0.96 / 0.98 | 0.96 |
| Rounded bowl width | 6.15 / 6.67 | 7.09 | 6.22 | 6.43 | 6.52 | 5.88 / 6.60 | 6.52 |
| Sans squareness | 0.29 / 0.30 (27.1: 0.84 flat top / 0.31) | 0.23 | 0.30 | 0.22 | 0.30 | 0.20 / 0.21 | 0.29 |
| Sans stroke at 45° | 1.07 / 1.07 | 1.12 | 1.06 | 1.05 | 1.10 | 1.03 / 1.05 | 1.08 |
| Sans bowl width | 6.22 / 6.73 | 7.09 | 6.28 | 6.56 | 6.52 | 5.88 / 6.60 | 6.52 |

- **Side strokes.** The 3's side strokes are 1.01 stems in both faces; the other figures range from 0.97 to 1.03.
- **Text sizes.** At 17 px / 400 the 3's squareness is 0.12 / 0.12 in Rounded (0, 2, 6, 8 and 9: 0.11 to 0.15) and 0.30 / 0.29 in the Sans (0.20 to 0.30).
- **Terminals.** The 3's two terminals mirror each other within 2°: −110° / 109° in Rounded and −119° / 118° in the Sans, at 60 px / 380. They sit between the 2's top terminal (−102°, −117°) and the 5's (120°, 125°).
- **The 5's upright.** In the Sans the outer edge stays at the same x from 55% to 95% of the cap height at every measured location (opsz 14 to 32, weights 100 to 900). In Rounded it does the same up to the flag's corner fillet. 27.1 drifted about 5 units for every 5% of height.
- **Advances.** Every figure advance is unchanged in both faces: default, `.pnum`, `.tf`, superior, inferior, numerator and denominator, compared through `hmtx` and `HVAR` at 35 axis locations. `hmtx` changes only the 3's and 5's left side bearings. In the Sans, the opt-in flat-top alternates (`three.1.pnum` and the four `three.*.ss01` forms) hold the flat-top drawing again and take its advance, 4 to 9 units wider at the default. The app turns on only `tnum`, which does not reach them.
- **Kerning.** The figure-kerning pass re-derives two pairs for the new 3. Minus–3 goes from −48 to −38 at 60 px / 380 and from −38 to −55 at 17 px / 400. 3–degree goes from −34 to −26 and from −43 to −25. In the Thin text and caption masters, minus–0, 2, 5, 6 and 8 each change by 1 unit, because `MINUS_PAIRS` includes 3 0. The other 317 pairs of figures, °, −, -, ., ,, :, % and / are unchanged at 12 locations (HarfBuzz).
- **Letters built from the 3 and 5** (full Sans). З Ӟ Ҙ Ɛ return to Inter's round-top drawing and ʒ ǯ Ӡ ӡ to Inter's flat top. Through 27.1 the swap had exchanged them, because swapping glyphs does not rename component references. Ƽ follows the upright 5 and ↉ the new 3.
- **Caption masters.** `sans.caption` solves the caption stem gain from the ink of `INK_SAMPLE`, which contains "18:30". The new 3 moves the gain by less than 0.1 unit (Black from 88.5 to 88.6). As a result, 46 core / 180 full Sans glyphs and 30 Rounded glyphs move by 1 unit, below opsz 14 only.
- **Overlaps.** A scan at 40 axis locations compares each glyph's contours with their nonzero union and measures double-wound area. The new 3 and 5 forms are clean in both faces. The flat-top 3's double-wound join, already present in 27.1's `three`, now sits in the `three.1` alternates and the ezh letters, with an area within 3% of 27.1's. Rounded's ¾ loses a double-wound join it had in 27.1. The other figures' joins are unchanged.
- **Serif.** `serif.py` calibrates its weights from the same Sans ink, so a Serif regenerated from this source differs from `27.1.0.0`. 660 glyphs per master differ. All but 0 to 4 of them move by less than half a unit; the largest move is `g.sups` in Display Black, 25 units. Mono regenerates unchanged. `dist/` keeps the `27.1.0.0` Serif and Mono binaries byte-identical.
- **Gates.** 0 kinks, and `gate --strict` gives `quality: PASS` with interpolation clear in all four faces. `make checks` PASS, `vfkinks` 0, widths 0.00%, outline hygiene 0 outliers.
- **`skeleton.py`.** The largest region stays 3.80 (400) and 3.63 (900), the G's. The 3 is 2.12 / 3.04 (27.1: 0.43 / 0.78) and the 5 is 1.88 / 3.34 (2.41 / 2.66), all under the 4.0 limit. For both figures, the largest region is the outer corner of the lower terminal, Sans ink that Rounded's round end leaves out; for the 5 in Black, the top-left corner of its flag. The script still exits 1, as in `27.1.1.0`, because seven arrow `.case` glyphs have no Sans counterpart.

Before/after sheets are in [`docs/round-3-upright-5/`](../../docs/round-3-upright-5/). In `dist/`, only the Sans and Rounded files and `release.json` were rebuilt.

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
