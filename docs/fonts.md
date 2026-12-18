# Strata Typeface System (`r13-type`, Release `27.1.0.0`)

Technical and usage reference for the finalized **Strata** variable font family (`candidates/r13-type`, packaged in [`dist/fonts/`](../dist/fonts/) at annual version **`27.1.0.0`**).

> [!NOTE]
> **Status:** Refined in `r13-type` for release `27.1.0.0` (preserving `r12-type` optical design while eliminating all core FontBakery `FAIL`s and interpolation kinks, expanding `Strata Sans Rounded` to `147`-codepoint weather-telemetry coverage with `frac` and sharp-crotch arrows, adding caption `f`-ligature release (`8–11.5 px`) and `GDEF` ligature carets on `Strata Serif`, adding a native `Regular (400)` default, default-on coding ligatures, raised superscripts, cell-fitted fractions, and desktop and Nerd Font Mono TTFs on `Strata Mono`, enabling lossless WOFF2 `hmtx` compression, and unifying `Optical Size` / `SemiBold` / `cv*` metadata). Released at [`v27.1.0.0`](https://github.com/Cazco-Industries/strata-type/releases/tag/v27.1.0.0), **`.venv/bin/python -I scripts/run.py gate --cand r13-type --strict` PASS (`quality_status: PASS`, `0` FAILs, `0` ERRORs, `0` interpolation findings)**, check-verified (`make checks` PASS across 10 telemetry strings, `vfkinks` `0`, `widths` `0.00%`), and **wired into `strata-weather`** (`PR #344`, merged 2026-12-02, with `DESIGN.md` updated to lock the four Strata faces).
>
> **`27.1.1.0`:** Strata Sans Rounded's 2, 3 and 5 (`two`, `three`, `five` and their `.pnum` forms) were re-derived in `transforms/rounded.py`: one bowl tension up to the terminal, the 5's flag corner kept, the 3's notch kept a V, and text-size terminals cut square to the stroke. Advance widths and kerning are unchanged, and the other three faces are byte-identical to `27.1.0.0`. See [DESIGN-NOTES](../candidates/r13-type/DESIGN-NOTES.md) and the [before/after sheets](rounded-digits-35/).
>
> **`27.2.0.0`:** In Strata Sans and Strata Sans Rounded the default 3 is Inter's round-top 3 in every 3 form, and the 5's upright is vertical (`transforms/keys.py`). The flat-top 3 stays the `cv09`/`salt` alternate. Every figure advance is unchanged. Kerning changes only for minus–3 and 3–degree, plus 1 unit on five minus pairs in Thin. Serif and Mono are byte-identical to `27.1.0.0`. See [DESIGN-NOTES](../candidates/r13-type/DESIGN-NOTES.md) and the [before/after sheets](round-3-upright-5/).

---

## Family Overview

| Face | Family Name | Shipped Files (`dist/fonts/`) | Core WOFF2 / TTF | Full WOFF2 | Core / Full Glyphs | Core / Full Codepoints | Upstream Fork (OFL 1.1) | Target Strata-Weather Token |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| **Sans** | `Strata Sans` | `StrataSans.{woff2,ttf}` | 111.6 KiB / 283.5 KiB | 413.0 KiB | 751 / 2,985 | 258 / 2,853 | Inter 4.1 | `--font-sans`, `--font-display` |
| **Rounded** | `Strata Sans Rounded` | `StrataSansRounded.{woff2,ttf}` | 99.4 KiB / 218.5 KiB | 99.3 KiB | 213 / 213 | 147 / 147 | Derived from Strata Sans | `--font-numeric` |
| **Serif** | `Strata Serif` | `StrataSerif.{woff2,ttf}` | 289.9 KiB / 661.1 KiB | 649.7 KiB | 565 / 1,483 | 258 / 937 | Source Serif 4 (4.005) | `--font-headline` |
| **Mono** | `Strata Mono` | `StrataMono.{woff2,ttf}` | 61.9 KiB / 137.5 KiB | 161.3 KiB | 672 / 2,166 | 258 / 1,609 | Fira Code 6.2 | `--font-mono` (code/data) |

All four faces are **upright variable TrueType/WOFF2 fonts** stamped with `head.fontRevision = 27.010` and `name` ID 5 = `Version 27.010;27.1.0.0`, and all four default natively to **`Regular` (`wght=400`)**. All outline and metadata edits are generated deterministically from `candidates/baseline/fonts/` by `candidates/r13-type/transforms/`.

---

## Harmonized Metrics

Measured at each face's default variable location (UPM-normalized values from `make gate`):

| Face | UPM | x-height | Cap height | Typo asc / desc / gap | hhea asc / desc / gap | Win asc / desc | Weight (`wght`) | Optical Size (`opsz`) |
| --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| **Strata Sans** | 2048 | `0.5459` (1118) | `0.7275` (1490) | `0.9688 / −0.2412 / 0` | `0.9688 / −0.2412 / 0` | `1.1260 / 0.3447` | `100–900` (default `400`) | `8–32` (default `14`) |
| **Strata Sans Rounded** | 2048 | `0.5459` (1118) | `0.7275` (1490) | `0.9688 / −0.2412 / 0` | `0.9688 / −0.2412 / 0` | `1.1260 / 0.3447` | `100–900` (default `400`) | `8–32` (default `14`) |
| **Strata Serif** | 1000 | `0.5390` (539) | `0.7300` (730) | `0.9690 / −0.2410 / 0` | `0.9690 / −0.2410 / 0` | `1.1300 / 0.3660` | `200–900` (default `400`) | `8–60` (default `20`) |
| **Strata Mono** | 1950 | `0.5462` (1065) | `0.7144` (1393) | `0.9687 / −0.2410 / 0` | `0.9687 / −0.2410 / 0` | `1.2482 / 0.5200` | `300–700` (default `400`) | — |

**Cross-face alignment guarantees (`make checks` PASS):**
- **Line box parity:** Typographic ascender (`~0.969 em`), descender (`~−0.241 em`), and line gap (`0`) match across all four faces so mixed-face lines stay vertically aligned without shifting line height.
- **Default tabular figures:** All four faces default to **tabular (equal-width) figures** across every tested axis location (`make checks`: Sans 21 locations PASS, Rounded 15 PASS, Mono 5 PASS, Serif 30 tabular INFO).
- **Regular vs. Rounded width parity:** At 96 px / weight 400, `Strata Sans` and `Strata Sans Rounded` match shaped ink width within the `1%` gate across all 10 weather-telemetry strings (`+0.000%` on `104°F`, `72°`, `18:30`, `−3°`, `½–¾`, `1⁄2 in`, `12 mph ↗`, and `2.4 m/s²`; `-0.180%` on `38°53′N 77°02″W`; `-0.400%` on `↑3° ↓2°`).

---

## Face Reference

### 1. Strata Sans

Primary interface, label, body, and UI display typeface.

- **Design character:** Neutral neo-grotesque with subtly squared round forms, axis-cut terminals with open apertures at text sizes, finer strokes and tighter tracking at display sizes (`opsz=32`), and emboldened stems with looser spacing at caption sizes (`opsz=8`).
- **Default disambiguation & weather forms:**
  - **Tabular figures** are the default (`0.6543 em` advance at default Regular); enable `pnum` (`font-variant-numeric: proportional-nums`) for hero temperatures or running prose.
  - **Barred uppercase `I`** and **tailed lowercase `l`** are the defaults (prevents `I`/`l`/`1` confusion in station codes, METARs, and units).
  - **Round-top `3`** (since `27.2.0.0`; the flat-top `3` was the default through `27.1.x`), **upright `5`**, **open `4`**, **straight-stem `6` and `9`**, **spurred `G`**, and **footed `1`** are the defaults.
  - **Contextual figure punctuation (`calt`):** Between two digits, `:` automatically substitutes a larger, more open, vertically centered `colon.fig` (for times like `18:30`), and `-` substitutes a shorter, x-height-centered `hyphen.fig`.
  - **Weather units:** Sized degree ring `°`, true minus `−` (`U+2212`) matched to figure width and height, composed `℉` (`U+2109`) and `℃` (`U+2103`), arrows, superscripts, and fractions (`¼ ½ ¾`, arbitrary `frac`).
- **Axes:**
  - `opsz`: `8` (Caption) → `14` (Text, default) → `32` (Display)
  - `wght`: `100` (Thin) → `400` (Regular, default) → `900` (Black), with custom ink-balanced `avar` stops (`500→495`, `600→590`, `700→670`, `800→780`)
- **Named instances (18 unique):** 9 Text weights (`Thin`–`Black`, `StrataSans-Thin`..`StrataSans-Black` at `opsz=14`) + 9 Display weights (`Display Thin`, `Display ExtraLight`, `Display Light`, `Display`, `Display Medium`, `Display SemiBold`, `Display Bold`, `Display ExtraBold`, `Display Black`, `StrataSans-Display*` at `opsz=32`). `STAT` table carries 11 axis values (`Text`/`Display` + all 9 weights).
- **OpenType features:**
  - **Default / automatic:** `calt` (figure colon/hyphen), `kern`, `locl`
  - **Figures & math:** `tnum` (default), `pnum` (proportional figures), `zero` (slashed zero), `frac`, `numr`, `dnom`, `sups`, `subs`, `sinf`, `ordn`
  - **Case & spacing:** `case` (all-caps punctuation), `cpsp`
  - **Stylistic sets (`ss*`):**
    - `ss01` — Classic digits · `ss02` — Disambiguation · `ss03` — Round quotes & commas
    - `ss04` — Disambiguation (no slashed zero) · `ss05` — Circled characters · `ss06` — Squared characters
    - `ss07` — Square punctuation · `ss08` — Square quotes · `ss09` — Upper-case `I` without serifs
  - **Character variants (`cv*`):**
    - `cv01` Alternate `1` · `cv02` Closed `4` · `cv03` Curved `6` · `cv04` Curved `9`
    - `cv05` Lowercase `l` without tail · `cv06` Simplified `u` · `cv07` Alternate `ß`
    - `cv08` Uppercase `I` without serif · `cv09` Flat-top `3` · `cv10` Capital `G` without spur
    - `cv11` Single-story `a` · `cv12` Compact `f` · `cv13` Compact `t`
  - **Other:** `aalt`, `dlig`, `salt`

---

### 2. Strata Sans Rounded

Dedicated rounded numeric face for standalone temperatures, clock times, gauges, and metric readouts (the role SF Rounded plays in Strata-Weather).

- **Design character:** Built deterministically from the finished `Strata Sans` masters (all 9 masters: Caption/Text/Display × Thin/Regular/Black) using a rounded pen on corners, joins, and terminals (plus a dedicated sharp-crotch / `0.35×`-tip arrow pen preventing diagonal crossings), with slightly rounder hero figure bowls (`0–9`, `°`, `%`, `.`, `:`) while keeping **exact advance-width and kerning parity** with `Strata Sans`.
- **Coverage (147 codepoints / 213 glyphs including `.notdef` — identical in core and full builds):**
  - Full printable **Basic Latin ASCII** (`U+0020`–`U+007E`: digits, uppercase/lowercase letters, punctuation, operators — supports unit labels like `mph`, `inHg`, `AM`/`PM`, `NNW` alongside numbers without font fallback).
  - **52 weather-telemetry & typographic extras:** spaces (`NBSP`, figure space, punctuation space, thin space, narrow NBSP), separators & dashes (`·`, `•`, `‒`, `–`, `—`, `…`), temperature, units & math (`°`, `℉`, `℃`, `µ`, `−`, `±`, `×`, `÷`, `‰`, `⁄`), coordinates (`′`, `″`), full superscript digits (`⁰`, `¹`, `²`, `³`, `⁴`, `⁵`, `⁶`, `⁷`, `⁸`, `⁹`), vulgar fractions (`¼`, `½`, `¾`, `⅓`, `⅔`, `⅛`, `⅜`, `⅝`, `⅞`) plus 20 `.numr`/`.dnom` fraction digits for automatic `frac` around `U+2044`, and all 10 wind/trend arrows (`← ↑ → ↓ ↔ ↕ ↖ ↗ ↘ ↙`).
- **Axes:** `opsz` `8–32` (default `14`, `"Optical Size"`), `wght` `100–900` (default `400`).
- **Named instances (9 unique):** `Thin` through `Black` (`StrataSansRounded-Thin`..`StrataSansRounded-Black`) at `opsz=14`. `STAT` table carries 10 axis values (`Text` + all 9 weights).
- **OpenType features:** `calt` (carries `colon.fig` and `hyphen.fig`), `case`, `cv08` (`Upper-case I without serifs`), `dnom`, `frac` (automatic around `U+2044`), `kern`, `numr`, `pnum`, `salt`, `ss09` (`Upper-case I without serifs`), `tnum` (default), `zero` (slashed zero).

---

### 3. Strata Serif

Editorial serif for the Today answer line, page titles, Radar answer line, and forecaster ledes (the role New York plays in Strata-Weather).

- **Design character:** Scaled `1.09×` from Source Serif 4 to match `Strata Sans` cap height, with raised x-height, trimmed display ascenders/descenders so 48 px multi-line headlines stay clear of line-contact collisions, stroke color matched to `Strata Sans`, a smooth single-cubic `?`/`¿` hook taper, strengthened caption hairlines, `0` interpolation kinks across all masters and fade layers, and variable `GDEF` ligature carets across all 9 `liga` ligatures.
- **9–13 px monotonic caption fade & caption `f`-ligature release (`r12-type` / `r13-type`):**
  - Caption masters (`opsz=8`) open right sidebearings by `+149` units so small 9–10 px text keeps ≥ 2 raster px clearance between adjacent characters at 2×.
  - A GSUB `FeatureVariations` rule (`f → f.noliga` at `opsz 8–11.5 px`) disables tight `f`-ligatures (`fi`, `fl`, `ff`, `ffi`, `ffl`) at caption sizes (`9–11 px`) so caption words like `after`, `drifting`, `office`, and `flurry` stay evenly spaced, while preserving kerning, marks, and all 9 `liga` ligatures + `GDEF` carets from `12 px` through `60 px`.
  - Two sparse glyph-only fade layers (`fade.12` at 12 px / `+11` units, `fade.13` at 13 px / `0` units) guarantee that CSS set width rises monotonically at every whole pixel from 9 to 13 px while keeping `13–60 px` identical to `r11-type`.
- **Axes:** `wght` `200–900` (default `400`), `opsz` `8–60` (default `20`, `"Optical Size"`).
- **Named instances (30 unique):** 5 optical bands (`Caption` at `opsz=8`, `SmText` at `opsz=16`, default Text at `opsz=20`, `Subhead` at `opsz=32`, `Display` at `opsz=60`) × 6 weights (`ExtraLight`, `Light`, `Regular`/base, `SemiBold`, `Bold`, `Black`). Default binary name is `Strata Serif Regular` (`StrataSerif-Regular`), `STAT` aligns on `SmText` and `SemiBold` (all combinations ≤ 31 chars), and `STAT` `ital` marks upright-only (`0`) without linking a nonexistent Italic style.
- **OpenType features:** `tnum` (default), `pnum`, `lnum` (lining, default), `onum` (oldstyle), `zero`, `frac`, `numr`, `dnom`, `sups`, `subs`, `sinf`, `ordn`, `smcp`, `c2sc`, `case`, `ccmp`, `liga` (with `GDEF` carets; `f`-ligatures auto-released at `opsz 8–11.5`), `locl`, `aalt`, `kern`, `mark`, `mkmk`.

---

### 4. Strata Mono

Monospace face for code, terminal output, METARs, raw forecaster discussions, and structured numeric tables.

- **Design character:** Strict single-width squared monospace (`1217`-unit cell on `1950` UPM, `0.6241 em` advance, `advanceWidthMax = 1217`, `numberOfHMetrics = 1` in core) matched to `Strata Sans` x-height and vertical metrics, with squared dots, axis-cut terminals, distinct dash lengths (hyphen `609`, minus `913`, en dash `1079`), separate plus glyphs in `++`/`+++`, true-height superscripts (`¹²³⁰⁴⁵⁶⁷⁸⁹`, `y/cap 0.62..1.09`), cell-fitted vulgar fractions (`½ ¼ ¾ ⅓ ⅔ ⅛ ⅜ ⅝ ⅞`, zero overhang or adjacent collision across `300–700`), and closed-ring `@`, conventional `&`, and dotted `0` as defaults.
- **Temperature unit shaping (`ccmp`, default ON):**
  - `℉` (`U+2109`) and `℃` (`U+2103`) decompose in the first `ccmp` lookup into the exact two-cell pair `°F` / `°C`, rendering pixel-identical to typed `°F`/`°C` regardless of ligature settings.
  - Standalone `uni2109`/`uni2103` glyphs remain in the `cmap` and fit cleanly inside one `1217`-unit cell for unshaped text environments.
- **Coding ligatures are on by default** through `calt`, as in Fira Code (`===`, `!==`, `=>`, `<=`, `>=`, `->`, `www` and others). Every ligature still takes one cell per character, so columns stay aligned.
  - To keep raw METAR, TAF and forecast-discussion text literal, set `font-variant-ligatures: no-contextual` or `font-feature-settings: "calt" 0`.
  - Apps that switch `calt` off can turn the coding ligatures back on with `dlig` or `ss11` (`Operator ligatures`).
  - A ligature wins over a variant of the same characters, as in Fira Code: `cv28` dots in `{..}` and the `ss06` thin `\` in `/\` show only with `calt` off.
  - Text ligatures (`fi`, `fl`, `Tl` and others) are opt-in through `ss10`.
- **Desktop TTFs:** [`dist/fonts/desktop/`](../dist/fonts/desktop/) holds the full-coverage variable font `StrataMono[wght].ttf` and five static weights, Light (`300`) to Bold (`700`). The statics install as `Strata Mono`. The variable font installs as `Strata Mono Variable`, as Inter does, so both can be installed side by side.
- **Nerd Font Mono TTFs:** [`dist/fonts/nerd/`](../dist/fonts/nerd/) holds the same five weights as `StrataMono Nerd Font Mono`, with the Nerd Fonts 3.5.1 icon sets added for terminal prompts and editors. Each icon is one cell wide, and the Strata glyphs and shaping are unchanged. The Strata outlines are under the [Mono OFL notice](../licenses/mono-LICENSE); the Nerd Fonts and icon-set notices are in [`licenses/nerd-fonts/`](../licenses/nerd-fonts/) and ship in `dist/licenses/nerd-fonts/`.
- **Axes:** `wght` `300–700` (default **`400` Regular**, `StrataMono-Regular`).
- **Named instances (5 unique):** `Light` (`300`), `Regular` (`400`, default), `Medium` (`500`), `SemiBold` (`600`), `Bold` (`700`), with matching 5-entry `STAT` table.
- **OpenType features:**
  - **Default / automatic:** `ccmp` (includes `℉`/`℃` decomposition), `calt` (coding ligatures and contextual forms), `locl`
  - **Coding ligatures when `calt` is off:** `dlig` and `ss11` (`Operator ligatures`)
  - **Figures & math:** `tnum` (default), `onum`, `zero`, `frac`, `numr`, `dnom`, `sups`, `subs`, `sinf`, `ordn`
  - **Stylistic sets (`ss01`–`ss11`):**
    - `ss01` Sans-serif lowercase `r` · `ss02` Horizontal-bar `<=`/`>=` · `ss03` Et ampersand and joined `&&`
    - `ss04` Lightweight `$` · `ss05` Open `@` · `ss06` Thin `\` · `ss07` Regex matching operator
    - `ss08` Gaps in `==`/`===` · `ss09` Restore `<<=`/`>>=`/`||=`/`|=` arrows · `ss10` `Tl`/`Fl`/`fi`/`fj`/`fl`/`ft` ligatures
    - `ss11` Operator ligatures
  - **Character variants (`cv01`–`cv32`):** All 32 variants carry accurate `cvParameters` UI labels (`cv01` Single-story `a`, `cv02` Single-story `g`, `cv03`–`cv06` lowercase `i`, `cv07`–`cv10` lowercase `l`, `cv11`–`cv13` zero styles, `cv14` Flat-top `3`, `cv15`–`cv16` asterisks, `cv17` Top-aligned `~`, `cv18` Filled-dot `%`, `cv19`–`cv28`/`cv32` operator alternates, `cv29` Round curly braces, `cv30` Tall vertical bar, `cv31` Round parentheses).

---

## Character Coverage

### Core Subset (`dist/fonts/core/`)

**258 codepoints** for Sans, Serif, and Mono (**147 codepoints** for Rounded):
- **Basic Latin (`U+0020`–`U+007E`)** — ASCII letters, digits, punctuation, operators
- **Latin-1 Supplement (`U+00A0`–`U+00FF`)** — accented Latin, `°`, `±`, `µ`, `¹ ² ³`, `¼ ½ ¾`, `×`, `÷`, currency & punctuation
- **Typographic spaces & punctuation (`U+2000`–`U+200A`, `U+2010`–`U+2015`, `U+2018`–`U+201E`, `U+2022`, `U+2026`, `U+202F`, `U+2030`, `U+2032`–`U+2033`, `U+2044`)**
- **Superscripts (`U+2070`–`U+2079`, excluding unassigned `U+2072`/`U+2073`)**
- **Weather & math symbols (`U+2103` `℃`, `U+2109` `℉`, `U+2212` `−`)**
- **Arrows (`U+2190`–`U+2199`)** — 10 wind/trend arrows (`← ↑ → ↓ ↔ ↕ ↖ ↗ ↘ ↙`)
- **Vulgar fractions (`U+2150`–`U+215E`)**

All OpenType layout features and their substitution glyph closures are preserved in core subsets.

### Full Build (`dist/fonts/full/`)

Ships complete variable WOFF2 builds covering every exported glyph from the UFO masters (Sans: 2,853 codepoints; Serif: 937 codepoints; Mono: 1,609 codepoints; Rounded: 147 codepoints). Note that the unsubsetted upstream full sets inherit `case_mapping` findings from Inter 4.1 (`12` missing Croatian/digraph case pairs such as `U+01C6 → U+01C4`) and Source Serif 4 (`5` missing Greek case pairs such as `U+03D7 → U+03CF`); Full Sans `uni0488`/`uni0489` GDEF mark classifications are fixed in `r13-type`.

---

## CSS & Web Usage

```css
@font-face {
  font-family: "Strata Sans";
  src: url("/fonts/StrataSans.woff2") format("woff2");
  font-weight: 100 900;
  font-style: normal;
  font-display: swap;
}

@font-face {
  font-family: "Strata Sans Rounded";
  src: url("/fonts/StrataSansRounded.woff2") format("woff2");
  font-weight: 100 900;
  font-style: normal;
  font-display: swap;
}

@font-face {
  font-family: "Strata Serif";
  src: url("/fonts/StrataSerif.woff2") format("woff2");
  font-weight: 200 900;
  font-style: normal;
  font-display: swap;
}

@font-face {
  font-family: "Strata Mono";
  src: url("/fonts/StrataMono.woff2") format("woff2");
  font-weight: 300 700;
  font-style: normal;
  font-display: swap;
}

:root {
  --font-sans: "Strata Sans", -apple-system, BlinkMacSystemFont, system-ui, sans-serif;
  --font-numeric: "Strata Sans Rounded", "Strata Sans", ui-rounded, system-ui, sans-serif;
  --font-headline: "Strata Serif", ui-serif, Georgia, Cambria, serif;
  --font-mono: "Strata Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
}

/* Keep automatic optical sizing on so opsz tracks rendered font-size. */
body {
  font-family: var(--font-sans);
  font-optical-sizing: auto;
}

/* Hero readings: proportional figures (tabular is already default everywhere else). */
.hero-temperature {
  font-family: var(--font-numeric);
  font-variant-numeric: proportional-nums;
  font-optical-sizing: auto;
}

/* Code blocks use the default coding ligatures and Regular (400). */
code, pre {
  font-family: var(--font-mono);
}

/* Raw METAR, TAF and forecast-discussion text: no coding ligatures. */
pre.weather-report {
  font-variant-ligatures: no-contextual;
  /* Equivalent: font-feature-settings: "calt" 0; */
}

/* Coding ligatures with contextual alternates off. */
code.coding-ligatures {
  font-feature-settings: "calt" 0, "ss11" 1;
}

/* Optional text ligatures (fi, fl, Tl). */
code.text-ligatures {
  font-feature-settings: "ss10" 1;
}
```

> [!NOTE]
> **Strata-Weather adoption:** Wired into `strata-weather` via `PR #344` (merged 2026-12-02; `apps/web/app/fonts.ts`, `packages/tailwind-config/family.css`, and `DESIGN.md` updated to lock the four Strata faces). Note that `strata-weather` web builds must use Turbopack (`next build`, the default in `package.json`), not `--webpack`.

---

## Verification & Attribution

FontBakery universal results for core `27.1.0.0` binaries (`.venv/bin/python -I scripts/run.py gate --cand r13-type --strict`, `quality_status: PASS`, network skipped):

| Face | Pass | Warn | Fail | Error | Interpolation Findings | Notes |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **Strata Sans** | 101 | 1 | 0 | 0 | 0 | Only remaining WARN is `soft_hyphen` (`U+00AD`, included in Latin-1 core subset). |
| **Strata Sans Rounded** | 101 | 0 | 0 | 0 | 0 | Zero warnings, zero failures, zero errors. |
| **Strata Serif** | 102 | 3 | 0 | 0 | 0 | Remaining WARNs are intentional `opsz=20` Text master, upright-only `STAT` `ital` value (no dangling Italic link), and `soft_hyphen`. |
| **Strata Mono** | 98 | 4 | 0 | 0 | 0 | Remaining WARNs are inherited Fira Code `1950` UPM, `hhea.numberOfHMetrics = 1`, `soft_hyphen`, and legacy >31-char ligature glyph names. |

When distributing any compiled binary, bundle the verbatim notices in [`dist/licenses/`](../dist/licenses/) (`sans-LICENSE.txt`, `serif-sources-LICENSE.md`, `mono-LICENSE`, and `*-{COPYRIGHT,OFL}.txt`).
