# Bunamono

An Amharic (Ge'ez / Ethiopic) **monospace** font family.

![Specimen](images/specimen-Regular.png)

Bunamono gives every glyph the same 900-unit advance (at 1000 units per em), so
Amharic text, Latin text, code and tabular data align in columns. The Ge'ez
outlines are derived from the OFL-licensed Noto Sans Ethiopic project and
re-metriced into a fixed-width cell; glyphs wider than the cell are uniformly
scaled and centred without distorting their shapes.

## Coverage

- Ethiopic block U+1200–U+137F (358 characters), plus Ethiopic Extended,
  Supplement and Extended-A
- Ethiopic punctuation (፠ ፡ ። ፣ ፤ ፥ ፦ ፧ ፨) and Ethiopic numerals
- Latin core, Latin-1 and Latin Extended (Google Fonts Latin / Latin-ext sets)
- Weights: Regular (400) and Bold (700)

## Files

- `fonts/ttf/Bunamono-Regular.ttf`, `fonts/ttf/Bunamono-Bold.ttf` — built fonts
- `sources/Bunamono-Regular.ufo`, `sources/Bunamono-Bold.ufo` — editable UFO v3 sources
- `build.py` — builds the TTFs from the OFL upstream variable font
- `scripts/export_ufo.py` — exports the UFO sources from the built TTFs
- `OFL.txt` — SIL Open Font License 1.1, no reserved font names

## Build

```sh
pip install fonttools ufoLib2
python3 build.py
python3 scripts/export_ufo.py
```

## License

SIL Open Font License 1.1. The derivative outlines come from
[Noto Sans Ethiopic](https://github.com/notofonts/ethiopic), Copyright 2022
The Noto Project Authors, also under the OFL. No reserved font names are used.
