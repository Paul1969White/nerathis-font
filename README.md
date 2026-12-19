# Nerathis

Nerathis is a display typeface drawn from the band lettering on the cover of the
*After the Ashfall* EP by Nerathis, released by Blacktop Embers Records.

It has wide Roman capitals with sharp blade serifs, tapering strokes and small knots
on the stems. The R and K have a long curved leg. The signature A is a tall pointed
arch with no crossbar and a small dagger inside it.

![Nerathis specimen](specimen.png)

## What is in the font

- Capitals A–Z.
- Small capitals on the lowercase keys. The cover lettering is all capitals and has no
  lowercase to work from, so typing in mixed case gives capitals and small capitals,
  in the manner of Roman inscriptions. Use `font-feature-settings: "c2sc"` to turn
  capitals into small capitals as well.
- Lining figures 0–9.
- Punctuation and symbols: `. , : ; ! ? ' " - – — ( ) [ ] { } & @ # % / \ | * + = _ < > ~`,
  curly quotes, low quotes, guillemets, the ellipsis, `£ $ €`.
- Accented letters for Western and Central European names: the Latin-1 set plus
  Polish, Czech, Hungarian, Romanian, Turkish and Lithuanian letters such as
  Ł Ś Ż Č Ř Ő Ű Ș Ț Ğ İ Ā Ė Į Ų.
- A conventional crossbar A as an alternate. Turn it on with stylistic set 1 (`ss01`)
  or stylistic alternates (`salt`).
- Kerning for common pairs such as AV, LT, TA, Ta, PA, Y., quotes and punctuation.

There are 293 glyphs and 261 mapped characters.

## Files

| Folder | Use |
| --- | --- |
| `fonts/otf/Nerathis-Regular.otf` | Desktop apps (CFF outlines). |
| `fonts/ttf/Nerathis-Regular.ttf` | Desktop apps and older software (TrueType outlines). |
| `fonts/webfonts/Nerathis-Regular.woff2` | Websites. |

Install either the OTF or the TTF, not both. They have the same family name.

## Installing

- **Windows:** right-click `Nerathis-Regular.ttf` and choose **Install**. To install for
  the current user from PowerShell, run `.\tools\install_windows.ps1` from the source folder.
- **macOS:** open the file and click **Install Font**.
- **Linux:** copy the file to `~/.local/share/fonts` and run `fc-cache -f`.

## Using it on the web

```css
@font-face {
  font-family: "Nerathis";
  src: url("Nerathis-Regular.woff2") format("woff2");
  font-display: swap;
}
.band-name {
  font-family: "Nerathis", serif;
  text-transform: uppercase;
  letter-spacing: 0.33em;   /* the spacing of the cover lettering */
}
.crossbar-a { font-feature-settings: "ss01" 1; }
```

The dagger A rises above the capitals and drops below the baseline. In tight line
spacing, allow a `line-height` of about 1.3 or more.

## Building from source

The glyphs are drawn in code. `source/glyphs.py` holds the letter designs and
`source/geometry.py` holds the drawing primitives. `build.py` writes the editable
UFO source to `source/Nerathis.ufo` and compiles the OTF, TTF and WOFF2.

```
pip install -r requirements.txt
python build.py
python tools/check_font.py        # every required character is in the cmap
python tools/render_specimen.py   # specimen.html -> specimen.png (needs Chrome or Edge)
python tools/package.py           # release/Nerathis-1.000.zip
```

For checking shapes while drawing, `tools/proof.py out.png "TEXT"` renders text with the
built TTF, and `tools/compare.py out.png 0.33` sets NERATHIS under the reference lettering.

## Licence

Copyright 2026 Blacktop Embers Records. The fonts are licensed under the
[SIL Open Font License 1.1](OFL.txt). You may use, change and share them, including in
commercial work. You may not sell the fonts by themselves.

The OFL covers the font software only. Nerathis is also the name of a band on
Blacktop Embers Records, and the licence grants no rights to the band's name or brand.

`reference/nerathis-lettering.webp` is cut from the After the Ashfall cover. It is
Copyright 2026 Blacktop Embers Records, all rights reserved, and is **not** covered by the
OFL. It is included only so the specimen can show the font next to the original lettering.
