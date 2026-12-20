#!/usr/bin/env python3
"""Build Bunamono: an Amharic (Ge'ez / Ethiopic) monospace font.

Outlines are derived from the OFL-licensed Noto Sans Ethiopic variable font.
Every glyph is decomposed and re-centred into a fixed-width advance cell, so
Latin and Fidel text both line up in columns.

Usage: python3 build_font.py
"""

from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source" / "NotoSansEthiopic.ttf"
OUT = ROOT / "fonts" / "ttf"
OUT.mkdir(exist_ok=True)

FAMILY = "Bunamono"
VERSION = "Version 1.000"
UPM = 1000
ADV = 900          # fixed advance for every glyph
PAD = 55           # minimum horizontal padding inside the cell
MAX_INK = ADV - 2 * PAD

COPYRIGHT = (
    "Copyright 2026 The Bunamono Project Authors "
    "(https://github.com/neg-sudo/Bunamono). "
    "Glyph outlines derived from Noto Sans Ethiopic "
    "(Copyright 2022 The Noto Project Authors, https://github.com/notofonts/ethiopic), "
    "licensed under the SIL Open Font License, Version 1.1."
)
LICENSE = (
    "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
    "This license is available with a FAQ at: https://openfontlicense.org"
)


def set_names(font, full, ps, style):
    """Rewrite the name table uniformly for all platform/encoding records."""
    table = font["name"]
    values = {
        0: COPYRIGHT,
        1: FAMILY,
        2: style,
        3: f"{FAMILY} {style} 1.000",
        4: full,
        5: VERSION,
        6: ps,
        13: LICENSE,
        14: "https://openfontlicense.org",
        16: FAMILY,
        17: style,
    }
    for name_id, text in values.items():
        table.setName(text, name_id, 3, 1, 0x409)
        table.setName(text, name_id, 1, 0, 0)
    # drop stale records that could carry the upstream family name
    for rec in list(table.names):
        if rec.nameID in values:
            continue
        if rec.nameID in (7, 8, 9, 10, 11, 12, 18, 19, 20, 21, 22):
            table.names.remove(rec)


def build(weight, style, outfile):
    src = TTFont(SOURCE)
    font = instantiateVariableFont(src, {"wght": weight, "wdth": 100}, inplace=False)

    glyf = font["glyf"]
    order = font.getGlyphOrder()

    # 1. Decompose composites so a uniform transform can be applied to all.
    glyph_set = font.getGlyphSet()
    for name in order:
        rec = DecomposingRecordingPen(glyph_set)
        glyph_set[name].draw(rec)
        ttpen = TTGlyphPen(None)
        rec.replay(ttpen)
        glyf[name] = ttpen.glyph()

    # 2. Re-metric: scale only glyphs wider than the cell, centre in the cell.
    hmtx = font["hmtx"]
    glyph_set = font.getGlyphSet()
    for name in order:
        g = glyf[name]
        lsb = 0
        if g.numberOfContours:
            bp = BoundsPen(glyph_set)
            g.draw(bp, glyf)
            xmin, ymin, xmax, ymax = bp.bounds
            ink = max(1, xmax - xmin)
            s = min(1.0, MAX_INK / ink)
            tx = ADV / 2 - ((xmin + xmax) / 2) * s
            coords, _, _ = g.getCoordinates(glyf)
            coords.transform(((s, 0), (0, s)))
            coords.translate((tx, 0))
            coords.toInt()
            g.recalcBounds(glyf)
            lsb = round(xmin * s + tx)
        hmtx[name] = (ADV, lsb)
        g.removeHinting()  # drop now-invalid TrueType hinting instructions

    # 3. Font-wide metrics and flags.
    font["head"].unitsPerEm = UPM
    font["post"].isFixedPitch = 1
    font["post"].italicAngle = 0
    for tag in ("fpgm", "prep", "cvt "):
        if tag in font:
            del font[tag]
    if "maxp" in font:
        font["maxp"].maxSizeOfInstructions = 0

    full = f"{FAMILY} {style}"
    ps = f"{FAMILY}-{style}"
    set_names(font, full, ps, style)

    font.recalcBBoxes = True
    target = OUT / outfile
    font.save(target)
    font.close()
    src.close()
    print(f"wrote {target} ({target.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build(400, "Regular", f"{FAMILY}-Regular.ttf")
    build(700, "Bold", f"{FAMILY}-Bold.ttf")
