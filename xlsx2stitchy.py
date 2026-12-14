#!/usr/bin/env python3
"""Convert a colorwork chart workbook (one sheet per chart, cell fill = yarn,
x = duplicate stitch in the font color, / = k2tog, \\ = ssk, . = steek,
red fill = cut line, pale grey = no stitch) into a Stitchy project JSON.

Usage: python3 xlsx2stitchy.py "chart.xlsx" [-o out.json]
Then on the iPad: Stitchy > gear > Import backup > pick the JSON.
"""
import argparse, json, re, sys, time, random, os
import openpyxl

NO_STITCH = {"F2F2F2"}
CUT_LINE = {"E06666"}
SKIP_SHEETS = {"finished look", "shopping list", "colour key", "color key", "construction"}


def uid():
    return "%s%s" % ("".join(random.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(7)), format(int(time.time()), "x")[-4:])


def rgb6(rgb):
    if not rgb or not isinstance(rgb, str):
        return None
    rgb = rgb[-6:].upper()
    return rgb if re.fullmatch(r"[0-9A-F]{6}", rgb) else None


def fill_of(c):
    return rgb6(c.fill.fgColor.rgb) if c.fill is not None and c.fill.fill_type else None


def font_of(c):
    return rgb6(c.font.color.rgb) if c.font is not None and c.font.color is not None else None


SYM_CODE = {"": ".", "p": "p", "k2tog": "/", "ssk": "\\", "cdd": "^", "m1l": "l", "m1r": "r", "kfb": "v", "yo": "o",
            "sl": "-", "bo": "_", "ns": "#", "dup": "x", "steek": ":", "cut": "!"}
B36 = "0123456789abcdefghijklmnopqrstuvwxyz"


def pack_cell(col, sym, dup=0):
    """Two chars per cell (color base36 + symbol code), three for a duplicate stitch (its color last)."""
    return B36[col] + SYM_CODE[sym] + (B36[dup] if sym == "dup" else "")


def palette_from_key(wb):
    """Yarn shade name + swatch fill from the Colour key sheet, deduped by shade."""
    pal, seen = [], {}
    for name in wb.sheetnames:
        if name.lower() in ("colour key", "color key"):
            ws = wb[name]
            hdr = None
            for row in ws.iter_rows():
                vals = [c.value for c in row]
                if hdr is None and any(isinstance(v, str) and "shade" in v.lower() for v in vals):
                    hdr = {str(v).lower(): i for i, v in enumerate(vals) if v}
                    continue
                if hdr is None:
                    continue
                shade_i = next((i for k, i in hdr.items() if "shade" in k), None)
                sw_i = next((i for k, i in hdr.items() if "yarn swatch" in k), None)
                if shade_i is None or sw_i is None:
                    continue
                shade = row[shade_i].value
                hexv = fill_of(row[sw_i])
                if isinstance(shade, str) and hexv and hexv not in seen:
                    seen[hexv] = len(pal)
                    pal.append({"name": shade.strip(), "hex": "#" + hexv})
    return pal, seen


def convert_sheet(ws, pal, seen):
    # Row labels live in column A; find the data rows.
    data_rows = [(r, ws.cell(r, 1).value) for r in range(1, ws.max_row + 1) if isinstance(ws.cell(r, 1).value, (int, float))]
    if not data_rows:
        return None
    first_r, last_r = data_rows[0][0], data_rows[-1][0]
    labels = [int(v) for _, v in data_rows]
    top_down = labels[0] == 1 and labels[-1] > 1
    # Column extent: filled cells in the first data row block
    max_c = 1
    for r in range(first_r, last_r + 1):
        for c in range(2, ws.max_column + 1):
            if fill_of(ws.cell(r, c)):
                max_c = max(max_c, c)
    cols = max_c - 1
    # Build rows in knitting order (row 1 first)
    by_label = {}
    for r, lab in data_rows:
        cells = []
        for c in range(2, max_c + 1):
            cell = ws.cell(r, c)
            f = fill_of(cell)
            v = cell.value
            col, sym, dup = 0, "", 0
            if f in NO_STITCH or f is None:
                sym = "ns"
            elif f in CUT_LINE:
                sym = "cut"
            else:
                if f not in seen:
                    seen[f] = len(pal)
                    pal.append({"name": "C%d" % (len(pal) + 1), "hex": "#" + f})
                col = seen[f]
            if isinstance(v, str):
                s = v.strip()
                if s in ("×", "x", "X"):
                    sym = "dup"
                    fc = font_of(cell)
                    if fc not in seen:
                        seen[fc] = len(pal)
                        pal.append({"name": "C%d" % (len(pal) + 1), "hex": "#" + (fc or "000000")})
                    dup = seen[fc]
                elif s in ("·", ".", "•"):
                    sym = "steek"
                elif s == "/":
                    sym = "k2tog"
                elif s == "\\":
                    sym = "ssk"
            cells.append(pack_cell(col, sym, dup))
        by_label[int(lab)] = "".join(cells)
    rows = max(by_label)
    grid = [by_label.get(i, "0#" * cols) for i in range(1, rows + 1)]
    desc = " ".join(str(ws.cell(r, 1).value) for r in (2, 3) if isinstance(ws.cell(r, 1).value, str))
    return {
        "id": uid(), "name": ws.title, "cols": cols, "rows": rows, "inRound": True, "rsFirst": True,
        "topDown": top_down, "repeatEvery": 0, "showPct": True, "palette": pal, "markers": [],
        "prog": {"row": 1, "st": 0}, "packed": grid, "note": desc,
    }


def steps_from_construction(wb):
    steps, markers = [], []
    for name in wb.sheetnames:
        if name.lower() != "construction":
            continue
        ws = wb[name]
        in_steps = False
        for row in ws.iter_rows():
            v = row[0].value
            if not isinstance(v, str):
                continue
            t = v.strip()
            if t.lower().startswith("step by step"):
                in_steps = True
                continue
            m = re.match(r"^[•\-\*]\s*Row (\d+), ([^.]+)\.", t)
            if m:
                markers.append({"row": int(m.group(1)), "label": m.group(2).strip().capitalize()})
            if in_steps and re.match(r"^[•\-\*]\s*", t):
                body = re.sub(r"^[•\-\*]\s*", "", t)
                parts = body.split(". ", 1)
                title = parts[0].rstrip(".")
                text = parts[1] if len(parts) > 1 else body
                steps.append({"id": uid(), "title": title, "text": text, "chartId": "", "counterId": "", "done": False})
    return steps, markers


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx")
    ap.add_argument("-o", "--out")
    ap.add_argument("--name")
    a = ap.parse_args()
    wb = openpyxl.load_workbook(a.xlsx)
    pal, seen = palette_from_key(wb)
    charts = []
    for ws in wb:
        if ws.title.lower() in SKIP_SHEETS:
            continue
        ch = convert_sheet(ws, pal, seen)
        if ch and ch["cols"] > 1 and ch["rows"] > 1:
            charts.append(ch)
            print("  chart %-24s %3d sts x %3d rows%s" % (ws.title, ch["cols"], ch["rows"], " (top down)" if ch["topDown"] else ""), file=sys.stderr)
    for ch in charts:
        ch["palette"] = pal
    steps, markers = steps_from_construction(wb)
    for ch in charts:
        if not ch["topDown"]:
            ch["markers"] = [m for m in markers if m["row"] <= ch["rows"]]
    # link steps that mention a chart by name
    body = next((c for c in charts if "body" in c["name"].lower()), None)
    sleeve = next((c for c in charts if "sleeve" in c["name"].lower()), None)
    for s in steps:
        t = s["title"].lower()
        if body and (t.startswith("row") or "body" in t or "neck shaping" in t):
            s["chartId"] = body["id"]
        elif sleeve and "sleeve" in t:
            s["chartId"] = sleeve["id"]
    name = a.name or os.path.splitext(os.path.basename(a.xlsx))[0]
    proj = {
        "id": uid(), "name": name, "emoji": "🧶", "status": "planned", "sizes": "", "sizeIdx": 0, "showAllSizes": False,
        "yarn": ", ".join(p["name"] for p in pal), "needles": "", "gauge": "", "source": os.path.basename(a.xlsx), "notes": "",
        "created": time.strftime("%Y-%m-%d"), "steps": steps, "charts": charts,
        "counters": [{"id": uid(), "name": "Rows", "count": 0, "target": 0, "linkTo": ""}],
    }
    out = a.out or os.path.splitext(a.xlsx)[0] + ".stitchy.json"
    with open(out, "w") as f:
        json.dump({"projects": [proj]}, f, separators=(",", ":"))
    print("wrote %s (%d charts, %d steps, %d colors)" % (out, len(charts), len(steps), len(pal)), file=sys.stderr)


if __name__ == "__main__":
    main()
