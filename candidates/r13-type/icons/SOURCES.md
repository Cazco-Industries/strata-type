# Sources and adaptation lineage

## Inherited round-10 record

The round-10 starting point was the round-9 shipping library. Against round 6, that incumbent differs only in air-quality, freezing-rain and smoke; the other historical round-9 experiments are not its shipping state. All round-10 concepts and revisions are direct constructions from lines, curves and circles on the inherited grid. No new external outline, typeface outline or asset was fetched, traced, copied or exported. Concept research supplied in the brief informs metaphors only.

| Output | Upstream set | Upstream name | Treatment |
| --- | --- | --- | --- |
| search | Lucide, ISC | search | Unchanged inherited geometry. |
| share | Lucide, ISC | share-2 | Unchanged inherited geometry. |
| add | Lucide, ISC | plus | Unchanged inherited geometry. |
| close | Lucide, ISC | x | Unchanged inherited geometry. |
| chevron-right | Lucide, ISC | chevron-right | Unchanged inherited geometry. |
| chevron-left, chevron-up, chevron-down | Lucide, ISC | chevron-right | Unchanged inherited directional companions. |
| locate | Lucide, ISC | locate-fixed | Unchanged inherited geometry. |
| layers | Lucide, ISC | layers | Unchanged inherited diamond lineage. |
| alert-emergency | Lucide, ISC | siren | Unchanged inherited geometry. |
| alert-warning | Lucide, ISC | triangle-alert | Unchanged inherited geometry. |
| thermometer, heat, cold, dew-point | Lucide, ISC | thermometer | Unchanged inherited tube and bulb convention and companions. |
| settings | Hugeicons free Stroke Rounded, MIT | Settings02Icon | Unchanged inherited six-lobed outline. |

The retained Lucide snapshot is lucide-static 1.72.0. The upstream snapshot location recorded in the incumbent is sources/lucide; that snapshot is not copied into this narrow round. The retained Hugeicons snapshot is @hugeicons/core-free-icons 4.4.0, free Stroke Rounded only. Its inherited definitions and metadata are recorded at sources/hugeicons-free in the original lineage; no upstream snapshot is added in this round. Radar is an unchanged direct construction; its retained upstream snapshot is historical provenance. No Pro asset is present.


## Round 15

Lucide (ISC) and Hugeicons free Stroke Rounded (MIT) remain the inherited adaptation bases listed above. LICENSES.md is byte-identical to round 14. No new upstream path or external asset was fetched, copied, traced or exported. All new geometry is direct construction on the inherited grid. Never use Hugeicons Pro. Other sets shown in the supplied sheets are convention references only.

- **freezing-rain:** a > c > b. a is the selected detached, broad open ice taper plus a detached liquid streak. Its pointed terminal and opposite slopes separate it from ordinary parallel rain; it has no snow crystal or hail circle. c tests one shorter, broader central taper with two flanking liquid streaks: more parts, the same 16 px density and less emphasis on a long ice tip. b tests rain falling beside a contact-glaze ledge with a hanging ice stroke: lighter, but the ledge can suggest furniture. All three have at least three ink components, density at most 24% and minimum measured gap at least two raster pixels at 16 CSS px. Reference: references/1-freezing-sleet-mix.png; use the icicle convention and the liquid/solid separation contrast, without borrowing outlines. a remains a visual choice pending blind first-read naming.
- **partly-cloudy-night:** a > b. Both isolate the whole crescent above-left of the inherited cloud. a retains a larger visible crescent body; b is a smaller, tighter study with extra separation. The partly-cloudy moon is offset down 3.5 units from the precipitation moon to centre the complete icon. Cloud coordinates remain exactly those of its day partner. Reference: references/4-partly-cloudy.png; separate celestial silhouette and layered-cloud conventions only.
- **rain-night:** a > b. Same crescent paths as the corresponding partly-cloudy studies, with the shared vertical placement rule. Cloud and all three rain streaks remain exact. a keeps a separate moon component and open counter; b tests the smaller alternate. Reference: references/4-partly-cloudy.png.
- **snow-night:** a > b. Same crescent construction and cloud as rain-night. The original crystal moves right 0.25 and down 0.18 units; it is not scaled. The same alternate moon remains in b. Reference: references/4-partly-cloudy.png for the night silhouette and references/1-freezing-sleet-mix.png for snow/ice contrast.
- **snow:** a only. Original six-arm crystal moves down 0.35 units. Cloud and arm lengths remain exact. Reference: references/1-freezing-sleet-mix.png. The extra cloud gap improves separation, with the cap-crop limit below.
- **snow-day:** a only. Original crystal moves right 0.25 and down 0.18 units; all sun and cloud bytes remain exact. Reference: references/1-freezing-sleet-mix.png, with the established day construction in references/4-partly-cloudy.png.

Before/after evidence:

- **freezing-rain:** evidence/01-freezing-rain-before-after.png; r14 beside r15 at 16/24 px, light/dark; r13 also shown.
- **partly-cloudy-night:** evidence/02-partly-cloudy-night-before-after.png; r14 beside r15 at 16/24 px, light/dark; r13 also shown.
- **rain-night:** evidence/03-rain-night-before-after.png; r14 beside r15 at 16/24 px, light/dark; r13 also shown.
- **snow-night:** evidence/04-snow-night-before-after.png; r14 beside r15 at 16/24 px, light/dark; r13 also shown.
- **snow:** evidence/05-snow-before-after.png; r14 beside r15 at 16/24 px, light/dark.
- **snow-day:** evidence/06-snow-day-before-after.png; r14 beside r15 at 16/24 px, light/dark.

DESIGN.md records the ranking rationale and acceptance limits. evidence/weight-gates.md and measurements.json record the measurements, including natural taper rows and the snow cap crop.


## Round 15 Refinement & Weather Expansion (`r15-refined`, Release `27.1.0.0`)

Flat authoring sources (`icons/source/*.svg`, shared parts in `icons/source/parts/*.svg`, layer map `icons/layers.json`, and `icons.yaml`) were introduced, refined, and expanded from 71 to 90 icons via `draw-icons` + `scripts/sync_icons.py` without introducing any new external outlines or proprietary assets. Lucide (ISC) and Hugeicons Free Stroke Rounded (MIT) remain the sole upstream adaptation bases; `LICENSES.md` is unchanged. All 19 new weather icons are 100% original direct constructions on the 24×24 · `1.875` grid (metaphor research on Apple Weather, Google Weather, AccuWeather, TWC, CARROT, and the Met Office informed conceptual conventions only; zero external outlines were traced or copied).

Owner-approved decisions and consensus 3-model audit polish included in `27.1.0.0`:

- **Night & day composites (`partly-cloudy-day`, `partly-cloudy-night`, `rain-day`, `rain-night`, `snow-day`, `snow-night`, `showers-day`, `showers-night`, `snow-showers-day`, `snow-showers-night`, `thunderstorm-day`, `thunderstorm-night`):** Adopted **Option A** attached crescent with pulled-back sun/moon endpoints (`d ≈ 0.65` outside cloud centerline) so monochrome joins stay seamless while multi-tone tinting exhibits zero cap bleed into the cloud interior. Scaled standalone `partly-cloudy-*` cloud (`parts/cloud-partly.svg`) +18% vs. Round 1; unified all 10 precip-composite icons on `parts/cloud-composite.svg` (`x=7.25..22.0`, `y=6.5..12.5`) with an open-counter `r=3.15` composite sun (`max_arc_cloud_d = 3.55 u`), level 2-flake pairs on `snow-day`/`snow-night` matching steady `snow`, and wider open-counter teardrop bowls on `showers*` with zero viewport clipping.
- **`radar` (owner-approved minGap adjustment):** Preserved the owner-locked S2 open concentric sweep silhouette, outer ring, `45°` needle, and `r=0.6` hub; explicitly approved widening the inner `r=5` ring opening from `70°` (`v27.0.0.0`) to `90°` (`M17 12 A5 5 0 1 1 12 7`) to increase the 16 px inner-ring-to-needle ink clearance from `0.99` to `1.66` units (`minGap` PASS).
- **`freezing-rain`:** Adopted **Option F1** — two flanking `1:3` slanted rain streaks (`data-layer="rain"`) framing a compact solid-feel faceted ice diamond (`M12 14.5 L13 16 L12 17.5 L11 16 Z`, compliant `fill="none"` stroke overlap) floating `3.5 u` above a full-width horizontal surface ice-glaze bar (`M4.5 21 H19.5`, `data-layer="ice"`), uniting solid-crystal and freezing-glaze conventions with zero 16 px counter collapse or cloud-floor overlap.
- **`showers` & `sleet`:** Adopted staggered wider-bowl hollow teardrops on `showers*` (open 16 px interior pixels, cleanly separated from level `hail`) and **Option B** on `sleet` (flanking exact `1:3` slanted rain streaks framing two inner vertically staggered `r=0.8` ice pellets, eliminating the `"! !"` column read).
- **Snow intensity & winter/ice expansion (+9 icons):** Built a strictly monotonic 16 px snow ladder: `light-snow` (1 centered `r=3.25` crystal) < `snow-showers` (`1` bold `r=3.15` crystal + `2` pixel-centered flurry dots; `-day`/`-night` `r=3.05` crystal + `1` flurry dot) < `snow` (`2` level `r=2.75` crystals; `-day`/`-night` `2` level `r=2.65` crystals) < `heavy-snow` (`2` full `r=2.75` crystals + `2` pixel-centered companion snow dots); plus `blizzard` (wind streamlines + blowing crystal & dots), `frost` (standalone branched 6-arm crystal), `black-ice` (Option A neutral road lanes + freezing crystal), and `freezing-fog` (Option B centered staggered fog bars + 6-arm crystal).
- **Everyday NWS & `ConditionGlyph` expansion (+10 icons):** Added `haze` (hazy sun dome + 3 centered dot rays cleanly separated above twin haze bands), `dust` (wind curl, gust bars, and 4 pixel-centered particles), `wildfire` (open-valley two-tongue flame), `showers-day`, `showers-night`, `thunderstorm-day`, `thunderstorm-night`, `mostly-cloudy` (layered double cloud deck), `cloudy-windy`, and `storm-surge` (centered breaking surge wave).
- **Portability, layer semantics & vector craft polish:** Restored all micro-stroke dots from `0.005` to centered `0.1`-unit round-capped strokes (`WebKit`/`iOS` safe); moved `cold`'s thermometer, `flood`'s house, and `black-ice`'s road lanes out of tinted layers to neutral `currentColor` (`null` in `icons/layers.json`); centered `pressure` dial pivot at `(12, 13.5)`; set `clock` to valid `3:00`; converted `tornado`'s top rim to an exact `A9 2.5` ellipse while preserving subtle vortex sway; replaced `Q` circular corners with `A` arcs (`pause`, `edit`, `bell`); stripped stray mid-edge `M` nodes (`alert-watch`, `alert-warning`, `layers`, `play`); extended `play` (`y=4.5..19.5`) to match `pause`'s exact `16.875` u ink height, fit `share` (`r=2.75`) inside keylines, centered `dew-point`, and equalized `map` to `6|6|6` panels.
- **Owner locks preserved:** `radar` S2 open-ring sweep silhouette (with owner-approved `90°` inner-ring clearance) and all five `r15-icons` owner fixes (`heavy-rain` 4 diagonal streaks, `uv-index` top-middle ray, `partly-cloudy-day`/`rain-day` 4 sun-dot rays, shorter `fog` bars, single-bolt `thunderstorm`).
- **Filled companion set (`candidates/r12-type/icons-filled/` → `dist/icons/filled/`):** All 90 filled SVGs are derived deterministically from canonical `icons/source/*.svg` geometry via `scripts/sync_filled_icons.py` using Skia `pathops` boolean cutouts (`0` `<mask>`, `0` `<defs>`, exact `+stroke/2` optical silhouette parity, negative-space composite moats, and preserved `<g data-layer="…">` groups for both Filled Monochrome and Filled Colored rendering). Zero external outlines or Apple SF Symbols assets were copied, traced, or exported.
