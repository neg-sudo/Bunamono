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
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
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
    # Google Fonts requires no legacy Macintosh (platform 1) name records.
    for rec in list(table.names):
        if rec.platformID == 1:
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
    head = font["head"]
    head.unitsPerEm = UPM
    head.fontRevision = 1.0
    head.macStyle = 0 if style == "Regular" else 1

    post = font["post"]
    post.isFixedPitch = 1
    post.italicAngle = 0

    os2 = font["OS/2"]
    os2.fsSelection = 0x0040 if style == "Regular" else 0x0020
    os2.xAvgCharWidth = ADV
    os2.panose.bProportion = 9  # PANOSE "monospaced"

    # No glyph hints survive the re-metricing; drop them but keep the small
    # prep program that enables smart dropout control for unhinted outlines.
    for tag in ("fpgm", "cvt "):
        if tag in font:
            del font[tag]
    prep = newTable("prep")
    prep.program = ttProgram.Program()
    prep.program.fromBytecode(b"\xb8\x01\xff\x85\xb0\x04\x8d")
    font["prep"] = prep
    if "maxp" in font:
        font["maxp"].maxSizeOfInstructions = 7

    # All glyphs are spacing in a monospace font, so an inherited GDEF
    # GlyphClassDef marking accents as non-spacing is no longer valid.
    if "GDEF" in font:
        gdef = font["GDEF"].table
        gdef.GlyphClassDef = None  # GPOS still needs MarkGlyphSetsDef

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
