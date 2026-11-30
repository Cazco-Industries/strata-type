# Strata type

Local font and icon workshop. No remotes, uploads, app integration, Apple font
files, or proprietary icon packages are needed. Forks are OFL 1.1; SVG/React/icon
font output bundles the ISC/MIT notices. Read [DESIGN-BRIEF.md](DESIGN-BRIEF.md)
and [licenses/RFN.md](licenses/RFN.md) before editing.

```sh
uv sync --frozen
npm ci --ignore-scripts
.venv/bin/python -I -m playwright install chromium webkit
scripts/fetch_upstream.sh
make inventory                         # reads sibling strata-weather only
make prepare                           # once: Glyphs → UFO, native Serif UFOs
make build CAND=baseline SUBSET=core
make gate CAND=baseline
make checks CAND=baseline               # build/<id>/checks.{json,md}; exit 1 on FAIL
make render CAND=baseline REFS=1 \
  OUT="$HOME/strata-ml/type-climb/renders/test" \
  MAP="$HOME/strata-ml/type-climb-lead/labels.map"
make build CAND=baseline SUBSET=full
make verify
```

`uv.lock` pins the Python toolchain (Python 3.12); Python Playwright pins browser
revisions. `package-lock.json` pins the TypeScript parser/compiler and React
types. All Python entry points use `-I`; no upstream scripts, npm imports,
plugins, or app code execute. The five git checkouts are shallow and pinned;
the free icon package has SHA-512 integrity and the open font control archive
has SHA-256 integrity. Upstreams live in ignored `sources/upstream/`.

`candidates/<id>/fonts/{sans,serif,mono}/` each contain one `.designspace` and
its editable UFO masters. An optional `fonts/sans-rounded/` directory contains
exactly one Rounded numeric designspace and its masters. Standard build,
name/RFN and interpolation gates include it. Rendering adds light/dark/sky
numeric sheets, the same card with regular numerals, and regular-above-Rounded
comparisons at 24 / 48 / 96 px. Its coverage gate checks
the numeric repertoire rather than a full alphabet. `icons/` contains semantic
SVG names on a 24 grid.
`inventory/icons.json` records the read-only app scan, mappings, approximations,
and library gaps. Baseline icon geometry comes from Lucide; it does not claim
that reused shapes constitute the finished weather library. Baselines are
upright only. Metrics harmonization, extra scripts, and new glyphs remain candidate design work.

To iterate, copy `candidates/baseline` to `candidates/<id>`, put your deterministic
ufoLib2/fontTools edits in `<id>/transforms/`, run them explicitly with the
isolated interpreter, then build → gate → render. Transforms never execute
implicitly. Or import a builder directory:

```sh
.venv/bin/python -I scripts/import_candidate.py --id round-one --icons /path/to/svg
# Optional --fonts /path/to/fonts, with the same three-face directory layout.
make build CAND=round-one ICONS_DIR=/path/to/svg
make gate CAND=round-one ICONS_DIR=/path/to/svg
make render CAND=round-one ICONS_DIR=/path/to/svg OUT=/empty/reviewer/dir MAP=/lead/map.json
```

`ICONS_DIR` overrides only icons, for all three commands; it is read-only. Use
the same input for build/gate/render. Changed source or binary bytes fail stale
build checks. Whole source bytes and locked tooling determine compile caches;
core output retains all layout features and their substitution closure. Full
builds compile every exported glyph; core output is a Unicode subset of that
same variable font. Both ship TTF and WOFF2. SVGs are XML-minified; strokes are
expanded into filled contours for the icon WOFF2. Its codepoint manifest is
per-build; use semantic React exports when stable identities are needed.
On macOS, set `-webkit-font-smoothing: antialiased` and
`-moz-osx-font-smoothing: grayscale` wherever the icon font is shown. Without them
text dilation draws the glyphs 16% (Chromium) to 19% (WebKit) heavier than the
SVGs; with them the difference is under 1.5%.

Gates write `build/<id>/gate.{json,md}` and raw Fontbakery/interpolation reports.
The universal profile runs with network checks explicitly skipped. Name-table,
SVG and generated TSX violations fail immediately. Baseline coverage,
interpolation and Fontbakery quality failures remain visible in `quality_status`;
report generation succeeds so a baseline can be reviewed. Add `--strict` to
`scripts/run.py gate` to reject every quality failure. No missing glyph is
silently supplied from a different face. Specimens use an embedded synthetic
tofu as their explicit last fallback, and report missing codepoints in the
render audit. No system font supplies missing candidate glyphs. Metrics are
measured, not harmonized.

`make checks` measures the shaped outline ink width (not advance width) of
10 weather-telemetry strings (`104°F`, `72°`, `18:30`, `−3°`, `½–¾`, `1⁄2 in`,
`12 mph ↗`, `38°53′N 77°02″W`, `2.4 m/s²`, and `↑3° ↓2°`) at 96 px, weight 400
and automatic optical size, with a 1% Regular/Rounded limit. It also checks direct cmap and default
shaped figure advances at named instances and axis min/default/max combinations:
Sans, Rounded and Mono must be tabular; Serif is informational. A candidate
without Rounded reports that comparison as not applicable. Checks fail their
own target without preventing anonymous specimen rendering.

For isolated icon measurements in both installed Playwright engines, run
`.venv/bin/python -I scripts/resource_guard.py -- .venv/bin/python -I scripts/run.py icon_measure --cand ID --out build/ID/icon-measurements`.
Pass the same `--icons-dir` used for the build. Results include coverage-weighted
ink area, an integrated cross-stem width on the add icon, 50%-coverage bounding
boxes and centroid offsets at 16/20/24/32 px and 1×/2× device scale. Comparison
montages and measurements stay outside anonymous reviewer output.

Rendering needs an **empty OUT** and a **lead-only JSON MAP outside OUT**.
`newlabel.py --key <identity> --map /lead/map.json` mints opaque labels; the
renderer adds missing labels automatically. OUT contains PNGs plus an anonymous
index and anonymous headline line-contact findings. HTML, fallback checks,
contrast measurements, engine comparisons and skipped-reference reasons stay
under `build/<id>/`. Chromium renders the candidate; baseline is the single
unmodified open-font control (there is no duplicate `ref:open` label).
WebKit renders installed system families; a
Chromium comparison is emitted if system widths differ and every requested system family resolves without fallback. Apple glyph zooms are
raster text only, never outline diagrams. SF Symbols are emitted only when
WebKit's system-font PUA probes distinguish them from missing-glyph boxes.
Every final PNG is decoded after stripping metadata; a lossless IDAT reframing
also removes accidental identity words from compressed bytes, so literal grep
of OUT is clean. `python -I scripts/blindcheck.py OUT` repeats the audit.

Every intended text element must resolve to its label face, with loaded font,
cmap and generic-width checks. Every code `pre` also measures its own first
line against `monospace`. Metadata captions deliberately use the neutral UI
face. Sky text is measured against its rendered background at ≥4.5:1; the
terminal requires ≥7:1. Headline collisions use 8-connected raster ink at 2×,
with separate masks for each DOM line; components containing ink from adjacent
lines are findings rather than render failures. `findings.json` travels with
the PNGs and is linked from the generated guide.

CPU work pauses in UTC :00–:05, :15–:20, :30–:35 and :45–:50 windows, on the
shared pause flag. Memory pressure ≥2 pauses between bounded units after data collection, so an interrupted allocation does not hold the machine under pressure. The guard checks disk continuously,
pausing below a 15 GiB reserve to preserve the 14 GiB floor. Do not disable it.
An explicitly authorized low-space run may set `STRATA_TYPE_DISK_RESERVE_GIB`
for that invocation only (minimum 14.25, default 15). Such a run stops below its
reserve; the normal guard continues to pause at 15 GiB. Build timings exclude
setup and report guard pauses separately. Intermediate
masters are deleted by fontmake; content-addressed full TTFs are the iteration
cache. Remove old `build/.cache/` entries when no longer needed.

For a multi-label review, render each candidate into its own empty staging
directory (under ignored `build/`), with `REFS=1` only on the baseline run.
The WebKit `ui-rounded` numeric control receives its own opaque label when
its raster probe distinguishes it from fallback families. Then assemble into
an empty reviewer directory:

```sh
.venv/bin/python -I scripts/review_set.py --input build/stage-a --input build/stage-b \
  --out /review/round-0/renders --guide /review/round-0/SHEETS.md
```

The guide lists every sheet without identities. Gate summaries can be kept
lead-only with `make gate ... GATE_SUMMARY=/lead/gates/candidate.md`; raw reports
remain under ignored `build/`. Deterministic candidate masters can be regenerated
using their transform entry points with `--output-dir`, then checked with
`scripts/compare_outlines.py sources BEFORE AFTER`. Its `binaries` mode compares
compiled outline/variation/metrics/axis tables byte for byte.

For a PNG-only reviewer folder, pass `--images-only` to `review_set.py`; anonymous
line-contact counts stay inline in `SHEETS.md`, with detailed JSON retained in
the staging directories. `make render ... IDENTITY=<key>` selects a lead-only
label-map key independently of the candidate directory. Card hero temperatures
use proportional figures for every label; hourly rows remain tabular.

## Specimen site

`make site` writes `site/index.html` and the Weather Iconography Guide `site/symbols.html` (both ignored), which open from disk in any
browser. `site/index.html` shows the newest `build/r<N>-type` plus `lumen-146`, `quartz-571`
and `baseline`, and the icon sets in `~/strata-ml/type-climb-work/r<N>-icons`; `site/symbols.html`
presents all 90 Strata Icons across Filled Color, Filled Mono, Outline Color, and Outline Mono modes.
It only regenerates when a source changes, judged by the content hash of every
font and SVG (`FORCE=1` forces it). A build or icon set with a missing face, or
with any file or its directory touched in the last 3 minutes, keeps the previous
copy until it has been quiet that long (the page says "being written").
`make site-agent-install` runs it every 10 minutes as the LaunchAgent
`com.strata-type.site`. A run that starts in UTC :00–:05/:15–:20/:30–:35/:45–:50
waits for the window to end, and a run with under 14 GiB free on `/` is skipped. It logs to
`~/Library/Logs/strata-type-site.log`.
`make site-agent-uninstall` removes it.

## Documentation

Reference documentation for release **`27.1.0.0`** (`r13-type` fonts + `r15-refined` 90-icon outline & filled library, packaged in [`dist/`](dist/)) lives under `docs/`:

- [docs/README.md](docs/README.md) — Release `27.1.0.0` overview, annual versioning scheme (`27.xx.xx.xx`), rebuild commands, and license summary.
- [docs/fonts.md](docs/fonts.md) — Font system reference (`Strata Sans`, `Strata Sans Rounded`, `Strata Serif`, `Strata Mono`).
- [docs/icons.md](docs/icons.md) — Icon library specification and complete 90-icon catalog (`Strata Icons`, `r15-refined`).
- [docs/naming-review.md](docs/naming-review.md) — Audit of font names, OpenType metadata (`name`/`fvar`/`STAT`), feature labels, icon names, and `data-layer` tokens.

### Strata Mono

Coding ligatures are on by default. To keep raw METAR and TAF text literal,
use `font-variant-ligatures: no-contextual` (or `font-feature-settings: "calt" 0`).
With `calt` off, `dlig` or `ss11` turns the coding ligatures back on. Text
ligatures (`ss10`) are opt-in.

On desktop, install the five static TTFs (`Strata Mono`), the full-coverage
variable TTF (`Strata Mono Variable`), or both, from
[`dist/fonts/desktop/`](dist/fonts/desktop/). For terminal prompts,
the five [Strata Mono Nerd Font Mono TTFs](dist/fonts/nerd/) add the Nerd Fonts
icons, each one cell wide. Ship the [Mono OFL notice](dist/licenses/mono-LICENSE)
and the [Nerd Fonts and icon-set notices](dist/licenses/nerd-fonts/) with them.
