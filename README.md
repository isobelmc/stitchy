# Stitchy 🧶

A home screen web app for the iPad mini that tracks colorwork charts, pattern steps, sizes and counters. Dark, high-contrast UI with a left-hand nav; everything is project based: Overview, Pattern (raw text), Work (step beside the chart and counters) and Project (settings, steps, charts, counters). Projects and Stash sit at the top level. Everything is stored on the iPad (localStorage); nothing leaves the device.

## Files
- `index.html` : the whole app (no dependencies, works offline once installed over https)
- `manifest.json`, `sw.js`, `icon-*.png` : home screen install + offline cache
- `xlsx2stitchy.py` : converts a chart workbook (one sheet per chart, cell fill = yarn, × = duplicate stitch in the font color, / \ = decreases, · = steek, red = cut line, pale grey = no stitch) into a Stitchy project JSON
- `serve.sh` : serves the folder on the local network
- `ski-sweater.stitchy.json` : the Ski mountain sweater, already converted (5 charts, 9 colors, 10 construction steps)

## Hosted copy
Live at https://isobelmc.github.io/stitchy/ (GitHub Pages from the public repo isobelmc/stitchy). Open it in Safari on any iPad, Share > Add to Home Screen; after the first load it works offline. Each device keeps its own projects. To load the ski sweater in one go: https://isobelmc.github.io/stitchy/?import=ski-sweater.stitchy.json

To publish a change: `git add -A && git commit -m "..." && git push` in this folder; Pages rebuilds in about a minute.

## Put it on the iPad (local, no internet)
1. On the Mac: `./serve.sh` (prints a URL like http://192.168.1.20:8766)
2. On the iPad, same Wi-Fi: open that URL in Safari, Share > Add to Home Screen.
3. In Stitchy: gear > Import, pick `ski-sweater.stitchy.json` (AirDrop it to the iPad first, or open it from iCloud Drive).

The home screen icon loads the app from the Mac each time it opens, so the Mac needs to be awake and on the same Wi-Fi. Your data stays on the iPad either way. For a copy that opens without the Mac, host the folder on any https static host (GitHub Pages, Netlify drop) and add that URL to the home screen instead; the service worker then caches it for offline use.

## Convert another chart workbook
```
python3 xlsx2stitchy.py "My sweater.xlsx" --name "My sweater"
```
Needs `openpyxl` (`pip3 install openpyxl`). Writes `My sweater.stitchy.json` next to the workbook. Import it in the app via gear > Import.

## Using it
- **Get ready** (new projects): yarn thickness against the pattern's, balls to buy, a color preview, swatch advice and a size from your measurement. Projects already in progress skip it; it is under Project > Yarn, swatch and size check. Yarn thickness: gauge shift is taken as sqrt(your m per 100 g / the pattern's) - 1. Up to 5% is a match, up to 12% is close. Wash stretch per fiber is a rule of thumb and is ignored once the swatch is washed.
- **Stash**: yarn you own, with photos. New projects suggest yarn from it, and finishing a project asks what is left over.
- **Time**: gaps between check-offs count as knitting up to 30 minutes with the app on screen, 15 in the background. Rows ticked off faster than 15 seconds each (or 2 stitches a second) are treated as catching up and not counted. Time left = stitches or rows left / your pace.
- **Ravelry**: links and a ready-written progress update to paste. Nothing is sent; posting needs a server that holds the API secret.
- **Charts** (open from their step): tap anywhere on the chart to cross off the next stitch (right to left, bottom up), hold a cell to jump progress there, or use +1 stitch / Row done. Done stitches are dimmed with a dot (no slash, which means a decrease in knitting), the current row has a blue frame and the next stitch a black and white outline. Auto focus (crosshair button) sizes cells so you see the next 10 and the previous 5 stitches and re-centers after every stitch; dragging the zoom slider turns it off. Run counts (# button) label every run of 4 or more same-color stitches with its length; on the current row the label shows how many are left. The strip under the chart reads the current row as color runs ("12 × Regatta Blue (12 left)"). Section markers and 25/50/75% lines are drawn between rows. Pinch is off; use the zoom slider. Arrow keys / space / enter work with a keyboard.
- **Edit mode**: paint with a color + symbol, fill row/column, add or remove rows and stitches, edit the palette. For × (duplicate stitch) the selected swatch sets the × color.
- **Steps**: paste a whole pattern and it splits on blank lines. Sizes written as `56 (64, 72)` collapse to your size (set in Info) with a yellow highlight; measurements, "until ... measures", "at the same time", dec/inc and rep ... times are highlighted. Wrap text in `==like this==` to highlight it yourself.
- **Counters**: a counter can reset at a target and bump another one (rows → repeats).
- **Backup**: gear > Export backup. Do this now and then; clearing Safari data clears the app's storage.
