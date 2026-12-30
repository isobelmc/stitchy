# Stitchy 🧶

A home screen web app for the iPad mini that tracks colorwork charts, pattern steps, sizes and counters. Light, high-contrast UI; everything is project based: Overview, Pattern (raw text), Work (step beside the chart and counters) and Project (settings, steps, charts, counters). Projects and Stash sit at the top level. Your projects are stored on the device (IndexedDB, with a localStorage copy) and are never uploaded. The app does load its fonts from Google Fonts and, when you open an attached PDF, the PDF viewer (pdf.js) from Cloudflare's cdnjs, so those two services see that a device connected.

## Files
- `index.html` : the whole app (works offline once opened over https; the fonts and the PDF viewer need internet)
- `manifest.json`, `sw.js`, `icon-*.png` : home screen install + offline cache
- `xlsx2stitchy.py` : converts a chart workbook (one sheet per chart, cell fill = yarn, × = duplicate stitch in the font color, / \ = decreases, · = steek, red = cut line, pale grey = no stitch) into a Stitchy project JSON
- `serve.sh` : serves the folder on this Mac, or on the local network with `BIND=0.0.0.0`
- `deploy.sh` : stamps a new build id, commits everything and pushes to GitHub Pages
- `lock.js` : encrypts a project file with a passphrase so it can sit on the public site (`node lock.js in.stitchy.json out.enc "passphrase"`)
- `*.enc` : converted patterns, locked with `lock.js`; the app asks for the passphrase when you add one. `ski-sweater.enc` is the Ski mountain sweater (5 charts, 9 colors, 10 construction steps)
- `patterns/` : the scripts and notes behind the converted patterns

**Keep private:** this repo is public. Pattern text, PDFs, unlocked `*.stitchy.json` files, `*.private.json` files and backups must stay on your Mac. `.gitignore` covers these names; a backup saved under another name is not covered.

## Hosted copy
Live at https://isobelmc.github.io/stitchy/ (GitHub Pages from the public repo isobelmc/stitchy). Open it in Safari on any iPad, Share > Add to Home Screen; after the first load it works offline, except for attached PDFs, which need internet to display inside the app. Each device keeps its own projects. To load the ski sweater in one go, open https://isobelmc.github.io/stitchy/?import=ski-sweater.enc and enter the passphrase. Import links only open files from this site.

To publish a change: check `git status`, then run `./deploy.sh "what changed"`. It commits everything in the folder and pushes; Pages rebuilds in about a minute. Use the script rather than plain git: the new build id is what makes installed copies update themselves.

## Put it on the iPad (local, no internet)
1. On the Mac: `BIND=0.0.0.0 ./serve.sh` (prints a URL like http://192.168.1.20:8766). Anyone on the same Wi-Fi can open the folder while it runs, unlocked files included. Plain `./serve.sh` is for this Mac only.
2. On the iPad, same Wi-Fi: open that URL in Safari, Share > Add to Home Screen.
3. In Stitchy: New project > From a file, and pick an unlocked `.stitchy.json` file (AirDrop it to the iPad first, or open it from iCloud Drive). Locked `.enc` patterns need the hosted https copy, because Safari only allows decryption on secure pages.

The home screen icon loads the app from the Mac each time it opens, so the Mac needs to be awake and on the same Wi-Fi. Your data stays on the iPad either way. For a copy that opens without the Mac, host the folder on any https static host (GitHub Pages, Netlify drop) and add that URL to the home screen instead; the service worker then caches it for offline use.

## Convert another chart workbook
```
python3 xlsx2stitchy.py "My sweater.xlsx" --name "My sweater"
```
Needs `openpyxl` (`pip3 install openpyxl`). Writes `My sweater.stitchy.json` next to the workbook. Add it in the app via New project > From a file.

## Using it
- **Get ready** (new projects): yarn thickness against the pattern's, balls to buy, a color preview, swatch advice and a size from your measurement. Projects already in progress skip it; it is under Project > Yarn, swatch and size check. Yarn thickness: gauge shift is taken as sqrt(your m per 100 g / the pattern's) - 1. Up to 5% is a match, up to 12% is close. Wash stretch per fiber is a rule of thumb and is ignored once the swatch is washed.
- **Your plan** (last section of that page): one answer from the yarn, swatch and size sections: size, needle, balls to buy and finished measurement. With a swatch 2.5 to 12.5% off it shows two plans, matching the gauge or keeping yours and changing size; yarn use is then scaled by stitch width. Past 12.5% it says no.
- **Stash**: yarn you own, with photos. New projects suggest yarn from it, and finishing a project asks what is left over.
- **Time**: gaps between check-offs count as knitting up to 30 minutes with the app on screen, 15 in the background. Rows ticked off faster than 15 seconds each (or 2 stitches a second) are treated as catching up and not counted. Time left = stitches or rows left / your pace.
- **Ravelry**: links and a ready-written progress update to paste. Nothing is sent; posting needs a server that holds the API secret.
- **Charts** (open from their step): the Off / Tap / Remote switch above the chart sets how you cross off. **Tap**: tap the chart to finish the next color run. **Remote**: use a click ring, page turner or keyboard; each press finishes a color run or one stitch, set in Settings. **Off**: touch only moves the chart. In every mode you can hold a stitch, then let go, to jump there, or use +1 stitch / Row done / Undo. Done stitches are dimmed with a dot (no slash, which means a decrease in knitting), the current row has a blue frame and the next stitch a black and white outline. Pinch to zoom; Fit resets the size. Auto focus (crosshair button) keeps the current stitch in view. Run counts (# button) label every run of 4 or more same-color stitches with its length; on the current row the label shows how many are left. The strip under the chart reads the current row as color runs. Section markers and 25/50/75% lines are drawn between rows.
- **Something's off?** (under a chart, or above written rows): enter your stitch count and it compares it with the count expected at your place, then lists likely causes. Chart counts come from the symbols; written rows need counts in the pattern's text. If a chart covers only part of your row, say how many times it is worked across. **Find the row** asks about one row at a time, starting near the needle, until it reaches the row with the mistake, and can move your place back there.
- **Click ring**: pair it in the iPad's Bluetooth settings, then use Settings > Test my remote. Some rings also need Zoom or AssistiveTouch turned on (iPad Settings > Accessibility). Buttons can be changed in Stitchy's Settings.
- **Rows and chart together**: when a step has written rows and a chart with the same row numbers and stitches, both keep the same place, repeats included, and the written row shows above the chart. When they do not clearly match they keep separate places and the step says so; the link under the counter switches this
- **Symbols**: lifted increases (LLI, RLI, LLPI, RLPI) are drawn like M1L and M1R, and the key says how each is worked, in the pattern's own words when it has them. Brioche (brk, brp, sl1yo), a turn mark for short rows (not counted as a stitch), and `?` for a stitch Stitchy could not read, instead of drawing it as knit
- **Edit mode**: paint with a color + symbol, fill row/column, add or remove rows and stitches, edit the palette. For × (duplicate stitch) the selected swatch sets the × color.
- **Steps for some sizes**: in the step editor (pencil), tap the sizes a step is for; none means every size. Steps for other sizes are hidden, skipped by Next and left out of progress and yarn. "Show" under the step list, or Show all sizes on the Project page, brings them back dimmed. In a pattern file this is `"sizes": ["S", "M"]` on a step, using the names in the project's size list; a title like "Heel flap: size 2 only" also works.
- **Steps**: paste a whole pattern and it splits on blank lines. Sizes written as `56 (64, 72)` collapse to your size (set on the Project page) with a yellow highlight; measurements, "until ... measures", "at the same time", dec/inc and rep ... times are highlighted. Wrap text in `==like this==` to highlight it yourself.
- **Counters**: a counter can reset at a target and bump another one (rows → repeats).
- **Backup**: Settings > Export backup, and Settings > Restore a backup. Do this now and then; clearing Safari data clears the app's storage.
