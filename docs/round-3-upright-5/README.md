# Round-top 3 and upright 5: before and after (`27.2.0.0`)

Each sheet shows the shipped `27.1.1.0` fonts above `27.2.0.0`, for Strata Sans Rounded and Strata Sans, in dark ink on the light sky of the Today page.

All sheets are made the same way:

- Text is shaped with HarfBuzz, with `tnum` on as the app sets it.
- Glyphs are rasterized unhinted with FreeType from the `dist/fonts/core/*.ttf` files. The letters sheet uses `dist/fonts/full/StrataSans.woff2` instead.
- Optical size follows the CSS pixel size (auto `opsz`).

Sheets:

- `hero-60px-w380.png`: 0–9 and 35°, 53°, 23°, 37°, -3° and 105° at 59.85 px, weight 380, letter-spacing −0.045em (the Today temperature). Rendered at 2x.
- `hero-60px-w380-zoom.png`: 35°, 53° and 23° at weight 380, opsz 32, 239.4 px (4x), with no letter-spacing.
- `text-17px-w400-w600.png`: the figures and a line of copy at 17 px and 15 px, weights 400 and 600, at 1x.
- `weights.png`: the weight axis from 100 to 900 at 44 px (opsz 32).
- `letters-sans-full.png`: letters of the full Strata Sans that are built from the 3 and 5. З Ӟ Ҙ Ɛ return to Inter's round top, ʒ ǯ Ӡ ӡ to Inter's flat top, and Ƽ follows the upright 5.

The cause, the change and the measurements are in [`candidates/r13-type/DESIGN-NOTES.md`](../../candidates/r13-type/DESIGN-NOTES.md).
