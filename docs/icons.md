# Strata Icons (`r15-refined`, Release `27.1.0.0`)

Technical reference and complete 90-icon catalog for the finalized **Strata Icons** library (`icons/source/*.svg` → `candidates/r13-type/icons/` outline + `candidates/r13-type/icons-filled/` filled, packaged in [`dist/icons/`](../dist/icons/) at annual version **`27.1.0.0`**).

> [!NOTE]
> **Status:** Adopted by owner decision on 2026-11-22 (`r15-icons`, 71 icons at `v27.0.0.0`) and refined + expanded via `draw-icons`, deterministic filled silhouette generation, and controlled 3-model verification audits on 2026-11-27/29 (`r15-refined`, **90 outline + 90 filled icons** at **`v27.1.0.0`**). Incorporates all owner decisions: Option A attached trimmed-cap night composites (`d ≈ 0.65`, zero bleed), enlarged open-counter `r=3.15` composite sun across all `-day` precipitation icons, Option F1 solid-feel ice diamond + horizontal surface glaze bar flanked by `1:3` rain streaks on `freezing-rain`, staggered hollow teardrops on `showers*`, Option B flanking `1:3` rain streaks + staggered inner pellets on `sleet`, owner-approved `90°` inner-ring clearance on `radar`, upgraded 2-flake steady `snow`, **19 new icons** covering the complete snow intensity & winter/ice ladder (+9) plus everyday NWS/`ConditionGlyph` gaps (+10), and a complete **Filled Monochrome & Filled Colored** companion set (`candidates/r13-type/icons-filled/` → `dist/icons/filled/`). Synced and packaged in [`dist/icons/`](../dist/icons/); **not yet wired into `strata-weather`**.

---

## Visual & Technical Specification

Every icon in the 90-icon library adheres to two complementary automated checks:

- **Structural SVG & package contract (`scripts/icons.py` + `make gate`):** Enforces `viewBox="0 0 24 24"`, `fill="none"`, `stroke="currentColor"`, uniform `stroke-width="1.875"`, round caps/joins, allowed elements/attributes (including group-level `opacity` and `data-layer` strictly on `<g>`), zero XML entities/transforms/masks/defs/styles, and strict TypeScript 5.9 + React 19 compilation of all generated TSX components.
- **Geometric & optical craft contract (`draw-icons lint` via `icons.yaml`):** Enforces `padding >= 1.0`, `minGap >= 1.5` grid units (`>= 3.375` center-to-center; `TOUCH <= 0.9375`), `0.5`-grid snapping, corner radius consistency, angle discipline, G1 curve smoothness, and detail budget across all 90 icons + 4 shared parts (`94 checked · 0 errors · 0 unwaived warnings`, with named geometry waivers documented in `icons.yaml`).

| Property | Contract Value |
| --- | --- |
| **Grid / `viewBox`** | `0 0 24 24` |
| **Stroke width** | `1.875` (`1.25 CSS px` at 16 px; `1.5625 CSS px` at 20 px; `1.875 CSS px` at 24 px) |
| **Caps & joins** | `stroke-linecap="round"`, `stroke-linejoin="round"` |
| **Paint defaults** | `fill="none"`, `stroke="currentColor"` (monochrome by default) |
| **Allowed elements** | `path`, `circle`, `ellipse`, `line`, `polyline`, `polygon`, `rect`, `g` |
| **Allowed group attributes** | `data-layer` (strictly on `<g>` from the 10-layer vocabulary) and optional `opacity` |
| **Forbidden** | `transform`, `<mask>`, `<defs>`, `<style>`, embedded raster, `<!DOCTYPE>` / XML entities |
| **Small dots & dot rays** | Circles with `r <= 0.93`, or centered `0.1`-unit round-capped strokes (`M(x-0.05) y H(x+0.05)` / `M x (y-0.05) V(y+0.05)`) for `!`, `i`, snow/dust dots, and sun-dot rays so WebKit/Safari/iOS and Chromium never drop hairline points |
| **Target sizes** | Designed and visually verified at `16`, `20`, `24`, and `32 px` on light and dark backgrounds alongside `13–17 px` `Strata Sans` |
| **Clearance gate (`draw-icons`)** | Separate strokes/parts maintain ≥ `1.5` grid units (`1 CSS px` / `2 raster px` at 2×) ink clearance at 16 px; enclosed counters stay open; `0` viewport clipping (`padding >= 1.0`) |
| **Shared cloud silhouettes** | `parts/cloud-precip.svg` (`y=2..11`, shared by precipitation & cloud-base icons; `thunderstorm*` notches the lower cloud edge for its central bolt), `parts/cloud-composite.svg` (`x=7.25..22.0`, `y=6.5..12.5`, exact `0.5`-grid floor shared by all 10 precip day/night composites), and `parts/cloud-partly.svg` (`y=10.5..18.5`, shared by standalone `partly-cloudy-day`/`partly-cloudy-night`) |

> [!NOTE]
> **Authoring workflow (`draw-icons` + filled derivation):** Canonical flat SVG sources live in `icons/source/*.svg` (with shared parts in `icons/source/parts/`), geometry contract in `icons.yaml`, and multi-tone group assignments in `icons/layers.json` (`null` leaves an element neutral `currentColor` — used on `cold`'s thermometer, `flood`'s house, and `black-ice`'s road lanes). Run `node ~/.agents/skills/draw-icons/scripts/icons.js lint`, then `.venv/bin/python -I scripts/sync_icons.py` (outline `candidates/r13-type/icons/`) and `.venv/bin/python -I scripts/sync_filled_icons.py` (filled `candidates/r13-type/icons-filled/`).

---

## Delivery Formats (`dist/icons/`)

### Outline Variants (`dist/icons/`)

1. **Minified SVGs (`dist/icons/svg/<name>.svg`) — Primary outline format.** Preserves `<g data-layer="…">` groups for optional multi-tone weather coloring (`90` SVGs, median `391 B`, max `1,480 B`).
2. **React TSX components (`dist/icons/react/<PascalCase>Icon.tsx` + `index.ts`) — Recommended for web apps.**
   - Naming rule: split filename stem on `-`, capitalize the first letter of each segment (including acronyms: `uv-index` → `UvIndexIcon`), and append `Icon`.
   - Signature: `export function ClearDayIcon(props: SVGProps<SVGSVGElement>)` with `aria-hidden="true"` by default (pass `aria-label` + `role="img"` and `aria-hidden={undefined}` when an icon conveys standalone meaning).
   - Strictly typechecked against React 19 + TypeScript 5.9 (`make gate`: `icons.tsx_typecheck: PASS`).
3. **Icon font (`dist/icons/StrataIcons.woff2` + `dist/icons/manifest.json`) — Monochrome fallback only.**
   - Built by stroke-expanding every SVG centerline into filled outlines (`1000` UPM, ascent `850`, descent `-150`, `Version 27.010;27.1.0.0`, `90` encoded icons / `91` glyphs including `.notdef`, `9,128` bytes). Ignores `data-layer` groups.
   - **macOS rendering rule:** Always apply `-webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale;` wherever `StrataIcons.woff2` renders. Without it, macOS text dilation draws glyphs 16–19% heavier than the SVGs; with it, weight matches within 1.5%.
   - **Codepoint stability warning:** PUA codepoints (`U+E000`–`U+E059`) are assigned alphabetically per build (`manifest.json`), and glyph names are positional (`i0`–`i89`). Do not hardcode codepoints in app CSS/TS; prefer React/SVG exports or read `manifest.json` at build time.

### Filled Variants — Monochrome & Colored (`dist/icons/filled/`)

Every one of the 90 icons ships a companion **Filled** SVG derived deterministically from `icons/source/*.svg` by `scripts/sync_filled_icons.py` using Skia `pathops` boolean cutouts (`0` `<mask>`, `0` `<defs>`, `0` transforms, median `655 B`, max `1,331 B`). Outer silhouettes match the outline set's exact `+0.9375` (`stroke-width / 2`) optical envelope; internal counters (`alert*`, `info`, `clock`, `today`, `places`, `map`, `settings`, `visibility`, `delete`, `edit`, `smoke`, `wildfire`, `humidity`, `thermometer`, `heat`, `cold`, `dew-point`, `pressure`) are carved directly into the filled contour, and overlapping composite bodies (all 12 day/night composites, `mostly-cloudy`, `thunderstorm*`, `flood`) use clean negative-space moats (`1.05 u`; `0.85 u` + `opacity="0.72"` rear cloud on `mostly-cloudy`) so filled icons read cleanly in both monochrome and multi-tone color.

1. **Minified Filled SVGs (`dist/icons/filled/svg/<name>.svg`):** One SVG per icon drives both **Filled Monochrome** (default `currentColor` inheritance on fills and strokes) and **Filled Colored** (CSS `color` overrides on `<g data-layer="…">`).
2. **React TSX components (`dist/icons/filled/react/<PascalCase>FilledIcon.tsx` + `index.ts`):**
   - Naming rule: PascalCase stem + `FilledIcon` (e.g., `ClearDayFilledIcon`, `FreezingRainFilledIcon`, `UvIndexFilledIcon`).
   - Strictly typechecked against React 19 + TypeScript 5.9 (`make gate`: `icons_filled.tsx_typecheck: PASS`).
3. **Filled Icon font (`dist/icons/filled/StrataIconsFilled.woff2` + `dist/icons/filled/manifest.json`):**
   - Family `Strata Icons Filled` (`StrataIconsFilled-Regular`, `Version 27.010;27.1.0.0`, `90` encoded icons / `91` glyphs including `.notdef` at `U+E000`–`U+E059`, `7,432` bytes). Same macOS font-smoothing and per-build codepoint rules as `StrataIcons.woff2`.

---

## Multi-Tone Weather Layers (`data-layer`)

Weather icons (55 of 90 icons, across both Outline and Filled sets) wrap tintable parts in `<g data-layer="…">`. Without CSS overrides, every group inherits `currentColor` (both `stroke="currentColor"` and `fill="currentColor"`) and renders monochrome. Non-weather objects inside weather icons (`cold`'s thermometer, `flood`'s house, `black-ice`'s road) remain unwrapped (`null` in `icons/layers.json`) so they stay neutral `currentColor` in multi-tone themes.

> [!TIP]
> **Filled cloud tone:** For **Filled Colored** icons, tint `[data-layer="cloud"]` with a softer atmospheric cloud neutral (e.g. `#6b7685` on light surfaces — `4.6:1` WCAG PASS on `#fff` — and `#d8dde6` on dark surfaces) instead of full foreground ink so solid clouds read cleanly like native weather symbols and snow/rain accents separate clearly beneath them.

Ten layer names are allowed by `scripts/icons.py`:

| `data-layer` | Used In (`r15-refined`, 55 layered icons) | Suggested Strata-Weather Token | Notes / Caveats |
| --- | --- | --- | --- |
| `sun` | `clear-day`, `partly-cloudy-day`, `rain-day`, `showers-day`, `snow-day`, `snow-showers-day`, `thunderstorm-day`, `haze`, `sunrise`, `sunset`, `uv-index` | `--icon-tone-sun` | Composite sun (`r=3.15` on precip composites) pulls endpoints back `d ≈ 0.65` outside cloud centerline for zero cap bleed. |
| `moon` | `clear-night`, `partly-cloudy-night`, `rain-night`, `showers-night`, `snow-night`, `snow-showers-night`, `thunderstorm-night` | `--icon-tone-moon` | Composite crescent endpoints pull back `d ≈ 0.65` outside cloud centerline for zero cap bleed. |
| `cloud` | `cloudy`, `mostly-cloudy`, `cloudy-windy`, `fog`, `drizzle`, `rain*`, `heavy-rain`, `showers*`, `thunderstorm*`, `light-snow`, `snow*`, `heavy-snow`, `snow-showers*`, `sleet`, `freezing-rain`, `wintry-mix`, `hail`, `partly-cloudy-*` | `--icon-tone-cloud` | Direct match (`mostly-cloudy` wraps both cloud decks in `cloud`). |
| `rain` | `drizzle`, `rain*`, `heavy-rain`, `showers*`, `sleet`, `freezing-rain`, `wintry-mix`, `humidity`, `dew-point`, `umbrella`, `flood`, `storm-surge` | `--icon-tone-rain` | Direct match (`flood` keeps its house roofline neutral `currentColor` and wraps only the waves in `rain`; `thunderstorm*` has no `rain` layer). |
| `snow` | `light-snow`, `snow*`, `heavy-snow`, `snow-showers*`, `blizzard`, `wintry-mix`, `cold` | `--icon-tone-snow` | Direct match (`cold` keeps its thermometer neutral `currentColor` and wraps only its snowflake in `snow`). |
| `ice` | `hail`, `sleet`, `freezing-rain`, `frost`, `black-ice`, `freezing-fog` | `--icon-tone-snow` or `--icon-tone-cold` | `black-ice` keeps road lanes neutral `currentColor` and wraps only its freezing crystal in `ice`. No `--icon-tone-ice` token exists in `strata-weather` yet. |
| `bolt` | `thunderstorm`, `thunderstorm-day`, `thunderstorm-night` | `--icon-tone-storm` | Name differs from app's `storm` token. |
| `wind` | `wind`, `wind-gust`, `cloudy-windy`, `blizzard`, `dust`, `tornado`, `hurricane`, `air-quality` | `--icon-tone-wind` | Note: `strata-weather` currently tints `tornado` and `hurricane` with `--icon-tone-storm` rather than `--icon-tone-wind`. |
| `fog` | `fog`, `freezing-fog`, `haze`, `smoke`, `dust` | `--icon-tone-fog` | Direct match (`dust` wraps wind lines in `wind` and suspended dust particles in `fog`). |
| `heat` | `heat`, `thermometer`, `dew-point`, `wildfire` | `--icon-tone-hot` | Direct match (`cold` thermometer was removed from `heat` in `r15-refined`). |

Example multi-tone CSS helper (specimen light/dark palettes maintain ≥ `3.65:1` light and ≥ `6.21:1` dark WCAG 1.4.11 non-text contrast across all tones):

```css
.strata-icon--tinted [data-layer="sun"]   { color: var(--icon-tone-sun); }
.strata-icon--tinted [data-layer="moon"]  { color: var(--icon-tone-moon); }
.strata-icon--tinted [data-layer="cloud"] { color: var(--icon-tone-cloud); }
.strata-icon--tinted [data-layer="rain"]  { color: var(--icon-tone-rain); }
.strata-icon--tinted [data-layer="snow"]  { color: var(--icon-tone-snow); }
.strata-icon--tinted [data-layer="ice"]   { color: var(--icon-tone-cold, var(--icon-tone-snow)); }
.strata-icon--tinted [data-layer="bolt"]  { color: var(--icon-tone-storm); }
.strata-icon--tinted [data-layer="wind"]  { color: var(--icon-tone-wind); }
.strata-icon--tinted [data-layer="fog"]   { color: var(--icon-tone-fog); }
.strata-icon--tinted [data-layer="heat"]  { color: var(--icon-tone-hot); }
```

---

## Complete Icon Catalog (90 Icons)

### 1. Weather Conditions, Sky & Hazards (45)

| File Stem | React Component | Visual Description (`r15-refined`) | `data-layer`s | Lineage | `ConditionGlyph` Match |
| --- | --- | --- | --- | --- | --- |
| `clear-day` | `ClearDayIcon` | Sun circle with 8 radial rays | `sun` | Original | `clear-day` |
| `clear-night` | `ClearNightIcon` | Crescent moon | `moon` | Original | `clear-night` |
| `partly-cloudy-day` | `PartlyCloudyDayIcon` | Sun arc tucked upper-left behind standalone cloud with 4 centered dot rays | `sun`, `cloud` | Original (r14/r15/27.1) | `partly-cloudy-day` |
| `partly-cloudy-night` | `PartlyCloudyNightIcon` | Option A attached crescent tucked upper-left behind standalone cloud (trimmed caps, zero bleed) | `moon`, `cloud` | Original (r15/27.1) | `partly-cloudy-night` |
| `mostly-cloudy` | `MostlyCloudyIcon` | Layered double cloud deck | `cloud` | Original (27.1) | *(new NWS/sky gap)* |
| `cloudy` | `CloudyIcon` | Single overcast cloud | `cloud` | Original | `cloudy` |
| `cloudy-windy` | `CloudyWindyIcon` | Cloud above curled wind streamline and lower gust bar | `cloud`, `wind` | Original (27.1) | *(new NWS/sky gap)* |
| `fog` | `FogIcon` | Cloud above two shorter staggered mist bars | `cloud`, `fog` | Original (r14/r15) | `fog` |
| `freezing-fog` | `FreezingFogIcon` | Four staggered fog bars beside 6-arm freezing crystal (Option B) | `fog`, `ice` | Original (27.1) | *(new winter/NWS gap)* |
| `haze` | `HazeIcon` | Hazy sun dome + 3 centered dot rays cleanly separated above two horizontal haze bands | `sun`, `fog` | Original (27.1) | `haze` |
| `smoke` | `SmokeIcon` | Diagonal rising smoke plume | `fog` | Original (27.1 polish) | *(maps cleanly from `haze`/smoke)* |
| `dust` | `DustIcon` | Curled wind stream and gust bars sweeping 4 pixel-aligned dust particles | `wind`, `fog` | Original (27.1) | *(new NWS hazard)* |
| `drizzle` | `DrizzleIcon` | Cloud above two light slanted drizzle marks | `cloud`, `rain` | Original (r12) | `drizzle` |
| `rain` | `RainIcon` | Cloud above three diagonal `1:3` rain streaks | `cloud`, `rain` | Original | `rain` |
| `rain-day` | `RainDayIcon` | Enlarged `r=3.15` open-counter sun + 4 dot rays behind composite cloud + three `1:3` rain streaks | `sun`, `cloud`, `rain` | Original (r14/r15/27.1) | *(steady rain day)* |
| `rain-night` | `RainNightIcon` | Option A attached crescent behind composite cloud + three `1:3` rain streaks | `moon`, `cloud`, `rain` | Original (r15/27.1) | *(steady rain night)* |
| `heavy-rain` | `HeavyRainIcon` | Cloud above four bold diagonal `1:3` rain streaks | `cloud`, `rain` | Original (r14/r15) | `heavy-rain` |
| `showers` | `ShowersIcon` | Cloud above two tall, vertically staggered hollow teardrops | `cloud`, `rain` | Original (r10/27.1) | *(neutral showers)* |
| `showers-day` | `ShowersDayIcon` | Enlarged `r=3.15` sun + 4 dot rays behind composite cloud + two staggered hollow teardrops | `sun`, `cloud`, `rain` | Original (27.1) | `showers-day` |
| `showers-night` | `ShowersNightIcon` | Option A attached crescent behind composite cloud + two staggered hollow teardrops | `moon`, `cloud`, `rain` | Original (27.1) | `showers-night` |
| `thunderstorm` | `ThunderstormIcon` | Notched cloud above single open 3-segment lightning bolt | `cloud`, `bolt` | Original (r14/r15) | `thunderstorm` |
| `thunderstorm-day` | `ThunderstormDayIcon` | Enlarged `r=3.15` sun + 4 dot rays behind notched composite cloud + single 3-segment bolt | `sun`, `cloud`, `bolt` | Original (27.1) | *(day thunderstorm)* |
| `thunderstorm-night` | `ThunderstormNightIcon` | Option A attached crescent behind notched composite cloud + single 3-segment bolt | `moon`, `cloud`, `bolt` | Original (27.1) | *(night thunderstorm)* |
| `light-snow` | `LightSnowIcon` | Cloud above single centered `r=3.25` 6-arm snowflake | `cloud`, `snow` | Original (27.1) | *(light snow / flurries)* |
| `snow` | `SnowIcon` | Cloud above two level balanced 6-arm snowflakes (steady snow) | `cloud`, `snow` | Original (r15/27.1) | `snow` |
| `snow-day` | `SnowDayIcon` | Enlarged `r=3.15` sun + 4 dot rays behind composite cloud + two level `r=2.65` 6-arm snowflakes | `sun`, `cloud`, `snow` | Original (r15/27.1) | *(day snow)* |
| `snow-night` | `SnowNightIcon` | Option A attached crescent behind composite cloud + two level `r=2.65` 6-arm snowflakes | `moon`, `cloud`, `snow` | Original (r15/27.1) | *(night snow)* |
| `heavy-snow` | `HeavySnowIcon` | Cloud above two full `r=2.75` 6-arm snowflakes + two pixel-centered snow dots (Option B) | `cloud`, `snow` | Original (27.1) | *(heavy snow)* |
| `snow-showers` | `SnowShowersIcon` | Cloud above one bold `r=3.15` 6-arm snowflake + two staggered flurry dots | `cloud`, `snow` | Original (27.1) | *(snow showers)* |
| `snow-showers-day` | `SnowShowersDayIcon` | Enlarged `r=3.15` sun + 4 dot rays behind composite cloud + `r=3.05` snowflake and staggered flurry dot | `sun`, `cloud`, `snow` | Original (27.1) | *(day snow showers)* |
| `snow-showers-night` | `SnowShowersNightIcon` | Option A attached crescent behind composite cloud + `r=3.05` snowflake and staggered flurry dot | `moon`, `cloud`, `snow` | Original (27.1) | *(night snow showers)* |
| `blizzard` | `BlizzardIcon` | Curled wind streamlines sweeping a 6-arm snowflake and two blowing snow dots | `wind`, `snow` | Original (27.1) | *(blizzard / blowing snow)* |
| `frost` | `FrostIcon` | Standalone branched 6-arm freeze crystal | `ice` | Original (27.1) | *(frost / freeze advisory)* |
| `black-ice` | `BlackIceIcon` | Neutral road lanes + dashed centerline beneath a 6-arm freezing crystal (Option A) | `ice` *(road neutral)* | Original (27.1) | *(road ice hazard)* |
| `sleet` | `SleetIcon` | Cloud above two flanking `1:3` rain streaks framing two staggered `r=0.8` ice pellets (Option B) | `cloud`, `rain`, `ice` | Original (r12/27.1) | `sleet` |
| `freezing-rain` | `FreezingRainIcon` | Cloud above two flanking `1:3` rain streaks + compact solid-feel faceted ice diamond over horizontal ice glaze bar (Option F1) | `cloud`, `rain`, `ice` | Original (r15/27.1) | `freezing-rain` |
| `wintry-mix` | `WintryMixIcon` | Cloud above one `1:3` rain streak + one 6-arm snowflake | `cloud`, `rain`, `snow` | Original | *(app maps to `sleet`/mix)* |
| `hail` | `HailIcon` | Cloud above two level hollow circular hailstones | `cloud`, `ice` | Original | `hail` |
| `wind` | `WindIcon` | Three curled wind streamlines | `wind` | Original (27.1 polish) | `wind` |
| `wind-gust` | `WindGustIcon` | Broken-streamline wind burst | `wind` | Original (r10) | *(wind gust)* |
| `tornado` | `TornadoIcon` | Elliptical vortex rim over three gently swaying tapered funnel bands | `wind` | Original (27.1 polish) | `tornado` |
| `hurricane` | `HurricaneIcon` | Eye with two spiral storm arms | `wind` | Original | `hurricane` |
| `flood` | `FloodIcon` | Neutral house roofline over two stacked tinted water waves | `rain` *(house neutral)* | Original (27.1) | *(flood hazard)* |
| `storm-surge` | `StormSurgeIcon` | Curling breaking surge wave over a secondary trough wave | `rain` | Original (27.1) | *(coastal surge / tsunami)* |
| `wildfire` | `WildfireIcon` | Open-valley two-tongue flame silhouette (distinct from `humidity` droplet) | `heat` | Original (27.1) | *(fire weather / red flag)* |

### 2. Weather Metrics & Solar (12)

| File Stem | React Component | Visual Description (`r15-refined`) | `data-layer`s | Lineage | Notes |
| --- | --- | --- | --- | --- | --- |
| `sunrise` | `SunriseIcon` | Half-sun on horizon with 4 dot rays and upward arrow | `sun` | Original (r14/r15) | Matches `ConditionGlyph` `sunrise`. |
| `sunset` | `SunsetIcon` | Half-sun on horizon with 4 dot rays and downward arrow | `sun` | Original (r14/r15) | Matches `ConditionGlyph` `sunset`. |
| `thermometer` | `ThermometerIcon` | Pythagorean `(8,15,17)` thermometer tube/bulb with two scale ticks | `heat` | Adapted from Lucide `thermometer` (ISC) | Neutral temperature metric icon. |
| `heat` | `HeatIcon` | Thermometer with rising wavy heat line | `heat` | Adapted from Lucide `thermometer` (ISC) | `ConditionGlyph` calls this `hot` (see [naming-review.md](naming-review.md)). |
| `cold` | `ColdIcon` | Neutral thermometer with 6-arm snowflake | `snow` *(thermometer neutral)* | Adapted from Lucide `thermometer` (ISC) | Matches `ConditionGlyph` `cold`. |
| `humidity` | `HumidityIcon` | Single water droplet | `rain` | Original | Relative humidity metric. |
| `dew-point` | `DewPointIcon` | Water droplet optically centered beside thermometer | `rain`, `heat` | Adapted from Lucide `thermometer` (ISC) | Dew point metric. |
| `pressure` | `PressureIcon` | Barometer dial with centered pivot `(12, 13.5)` and `45°` needle | *(none)* | Original (27.1 polish) | Atmospheric pressure metric. |
| `visibility` | `VisibilityIcon` | Eye outline with pupil circle | *(none)* | Original | Horizontal visibility metric. |
| `uv-index` | `UvIndexIcon` | Small sun with 5 radial dot rays (including top-middle ray) above `UV` letterforms | `sun` | Original (r14/r15) | Note PascalCase export is `UvIndexIcon`. |
| `air-quality` | `AirQualityIcon` | Monoline `AQI` letterforms | `wind` | Original (r12/27.1) | Wider than precipitation glyphs by design. |
| `umbrella` | `UmbrellaIcon` | Open umbrella with handle joined cleanly to center scallop | `rain` | Original (27.1 polish) | Precipitation probability / rain gear indicator. |

### 3. Alerts (5)

Monochrome (`currentColor`); pair with `--severity-*` color tokens and text labels per `strata-weather/DESIGN.md`.

| File Stem | React Component | Container Shape & Visual | NWS / Product Role | Lineage |
| --- | --- | --- | --- | --- |
| `alert` | `AlertIcon` | Exclamation in a **rounded square** | Generic severe-weather / alert trigger | Original |
| `alert-advisory` | `AlertAdvisoryIcon` | Exclamation in a **circle** | NWS Advisory (lowest alert tier) | Original |
| `alert-watch` | `AlertWatchIcon` | Exclamation in a **diamond** | NWS Watch (conditions favorable) | Original |
| `alert-warning` | `AlertWarningIcon` | Exclamation in a **triangle** | NWS Warning (imminent/occurring hazard) | Adapted from Lucide `triangle-alert` (ISC) |
| `alert-emergency` | `AlertEmergencyIcon` | Flashing **siren** | NWS Emergency (extreme life-safety threat) | Adapted from Lucide `siren` (ISC) |

### 4. Navigation, Map & UI Controls (28)

All 28 UI icons are monochrome (`currentColor`, no `data-layer`).

| File Stem | React Component | Visual Description | Lineage | Primary Role |
| --- | --- | --- | --- | --- |
| `today` | `TodayIcon` | Calendar with center dot | Original | Strata Today destination |
| `radar` | `RadarIcon` | Open concentric sweep rings + `45°` sweep needle (S2, owner-locked; `90°` inner-ring clearance approved in `27.1.0.0`) | Original | Strata Radar destination |
| `places` | `PlacesIcon` | Map pin over curved ground arc | Original | Strata Places destination |
| `map` | `MapIcon` | Three equal `6\|6\|6` folded map panels on landscape keyline | Original (27.1 polish) | Map view / regional layer |
| `layers` | `LayersIcon` | Three stacked diamond planes with circular `A` corners | Adapted from Lucide `layers` (ISC) | Map layer selector |
| `locate` | `LocateIcon` | Crosshair target circle with center dot | Adapted from Lucide `locate-fixed` (ISC) | Use current location |
| `search` | `SearchIcon` | Magnifying glass | Adapted from Lucide `search` (ISC) | Place / settings search |
| `settings` | `SettingsIcon` | Six-lobed rounded gear | Adapted from Hugeicons Free `Settings02Icon` (MIT) | Settings destination |
| `menu` | `MenuIcon` | Three horizontal bars | Original | Navigation menu |
| `more` | `MoreIcon` | Three horizontal dots (`⋯`) | Original | Overflow menu |
| `back` | `BackIcon` | Left-pointing arrow (`←`) | Original | Navigate back |
| `close` | `CloseIcon` | Diagonal cross (`×`) | Adapted from Lucide `x` (ISC) | Dismiss / close |
| `add` | `AddIcon` | Plus sign (`+`) | Adapted from Lucide `plus` (ISC) | Add place / view |
| `check` | `CheckIcon` | Checkmark | Original | Selected / confirmed |
| `edit` | `EditIcon` | Angled pencil | Original | Edit / customize |
| `delete` | `DeleteIcon` | Trash bin with two vertical slats | Original | Delete / remove |
| `refresh` | `RefreshIcon` | Clockwise circular arrow | Original | Manual refresh |
| `share` | `ShareIcon` | Three connected `r=2.75` nodes fitted to keylines | Adapted from Lucide `share-2` (ISC) | Share link / view |
| `external-link` | `ExternalLinkIcon` | Box with top-right outbound arrow | Original | External authority link |
| `info` | `InfoIcon` | Lowercase `i` in a circle | Original | Information / detail |
| `bell` | `BellIcon` | Notification bell | Original | Notifications |
| `clock` | `ClockIcon` | Analog clock face (`3:00`) | Original | Time / forecast history |
| `play` | `PlayIcon` | Right-pointing triangle (`y=4.5..19.5`, matching `pause` height) | Original (27.1 polish) | Play radar loop |
| `pause` | `PauseIcon` | Two vertical rounded bars (`y=4.5..19.5`) | Original | Pause radar loop |
| `chevron-up` | `ChevronUpIcon` | Upward chevron | Companion to Lucide `chevron-right` (ISC) | Collapse / sort up |
| `chevron-down` | `ChevronDownIcon` | Downward chevron | Companion to Lucide `chevron-right` (ISC) | Expand / dropdown |
| `chevron-left` | `ChevronLeftIcon` | Leftward chevron | Companion to Lucide `chevron-right` (ISC) | Previous step |
| `chevron-right` | `ChevronRightIcon` | Rightward chevron | Adapted from Lucide `chevron-right` (ISC) | Drill-in / next step |

---

## Remaining Coverage Gaps vs. `strata-weather`

With `27.1.0.0` shipping `haze`, `showers-day`, `showers-night`, the full snow intensity & winter/ice ladder (`light-snow`, `heavy-snow`, `snow-showers*`, `blizzard`, `frost`, `black-ice`, `freezing-fog`), and everyday NWS hazards (`dust`, `wildfire`, `storm-surge`, `mostly-cloudy`, `cloudy-windy`, `thunderstorm-day/night`), the remaining deferred items recorded in `inventory/icons.json` are:

- **Remaining `ConditionGlyph` mapping:** `unknown` (fallback placeholder) and deciding whether `strata-weather` aliases `hot` → `HeatIcon` or adds a dedicated `hot` export.
- **Future specialty weather expansion (`DESIGN-BRIEF.md`):** 8 moon phases (`moon-new` through `moon-waning-crescent`), 4 tide states (`tide-high`, `tide-low`, `tide-rising`, `tide-falling`), `wind-direction`, and `light-rain` if needed.
- **Additional app UI icons:** `strata-weather` currently imports ~182 distinct Lucide icons across `apps/web` and `packages/ui`; `r15-refined` covers the 28 core navigation/control icons and 5 alert icons.

---

## Authoring Rules for Extending the Library

1. **Grid & stroke:** `viewBox="0 0 24 24"`, `fill="none"`, `stroke="currentColor"`, `stroke-width="1.875"`, `stroke-linecap="round"`, `stroke-linejoin="round"`. Never mix stroke widths within the set.
2. **Clean SVG markup:** No `transform`, `<mask>`, `<defs>`, `<style>`, or inline hex colors. Keep straight segments snapped to the `0.5` grid where geometry permits, and run both `draw-icons lint` and `scripts/sync_icons.py`.
3. **Small-size legibility:** Render and inspect at `16`, `20`, `24`, and `32 px` on both light and dark backgrounds before accepting. Maintain ≥ `1.5` grid units (`1 CSS px` at 16 px) ink clearance between separate components and verify enclosed counters stay visibly open.
4. **Collision check:** Test new icons against existing look-alikes (`alert-advisory` vs `info`, `radar` vs `locate`, `freezing-rain` vs `sleet`/`wintry-mix`, `light-snow` vs `snow`/`heavy-snow`/`snow-showers`, `fog` vs `freezing-fog`/`haze`/`smoke`/`dust`, `flood` vs `storm-surge`, `haze` vs `sunrise`/`sunset`).
5. **Naming:** Follow lowercase kebab-case `[a-z][a-z0-9-]*` and the rules in [naming-review.md](naming-review.md#part-3-recommended-naming-rules-going-forward).
6. **License hygiene:** Never copy, trace, or export Apple SF Symbols, Google Weather assets, AccuWeather/TWC/CARROT assets, or Hugeicons Pro. Any adaptation from Lucide (ISC) or Hugeicons Free Stroke Rounded (MIT) must be logged in `SOURCES.md`, and the bundled notices in `dist/licenses/lucide-LICENSE`, `dist/licenses/feather-LICENSE`, and `dist/licenses/hugeicons-free-LICENSE.md` (mirrored under `dist/icons/licenses/`) must stay intact.
