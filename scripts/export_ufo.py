#!/usr/bin/env python3
"""Export editable UFO design sources from the built Bunamono binaries.

The TTFs are built by build_font.py; this script mirrors their outlines and
metrics into UFO v3 sources so the project has real source files in a standard
font-editor format (a Google Fonts upstream-repo requirement).
"""

from pathlib import Path

from fontTools.pens.pointPen import AbstractPointPen
from fontTools.ttLib import TTFont
import ufoLib2

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "fonts" / "ttf"
SOURCES = ROOT / "sources"


class RecordingPointPen(AbstractPointPen):
    def __init__(self):
        self.ops = []

    def beginPath(self, identifier=None, **kwargs):
        self.ops.append(("beginPath", identifier))

    def addPoint(self, pt, segmentType=None, smooth=False, name=None,
                 identifier=None, **kwargs):
        self.ops.append(("addPoint", pt, segmentType, smooth, name, identifier))

    def endPath(self):
        self.ops.append(("endPath",))

    def addComponent(self, glyphName, transform, identifier=None, **kwargs):
        self.ops.append(("addComponent", glyphName, transform, identifier))

    def replay(self, pen):
        for name, *args in self.ops:
            getattr(pen, name)(*args)


def export(ttf_path, style, version):
    font = TTFont(ttf_path)
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    reverse = {v: k for k, v in cmap.items()}

    ufo = ufoLib2.Font()
    ufo.info.unitsPerEm = font["head"].unitsPerEm
    ufo.info.familyName = "Bunamono"
    ufo.info.styleName = style
    ufo.info.versionMajor, ufo.info.versionMinor = version
    ufo.info.openTypeNameRecords = []

    for name in font.getGlyphOrder():
        glyph = ufo.newGlyph(name)
        glyph.width = font["hmtx"][name][0]
        if name in reverse:
            glyph.unicode = reverse[name]
        recorder = RecordingPointPen()
        gs[name].drawPoints(recorder)
        recorder.replay(glyph.getPointPen())

    target = SOURCES / f"Bunamono-{style}.ufo"
    ufo.save(target, overwrite=True)
    print(f"wrote {target} ({len(ufo)} glyphs)")


if __name__ == "__main__":
    SOURCES.mkdir(parents=True, exist_ok=True)
    export(BUILD / "Bunamono-Regular.ttf", "Regular", (1, 0))
    export(BUILD / "Bunamono-Bold.ttf", "Bold", (1, 0))
