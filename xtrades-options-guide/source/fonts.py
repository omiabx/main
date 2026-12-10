"""Convert Inter (CFF .otf) to TrueType and expose it as @font-face CSS.

Chromium embeds CFF-flavoured OpenType fonts in PDFs as Type 3 fonts, which many
PDF viewers render poorly (uneven weights, wobbly glyphs). TrueType outlines are
embedded as proper font programs, so we convert once and load them via @font-face.
Requires: pip install fonttools
"""
import base64
from pathlib import Path

SRC = Path("/usr/share/fonts/opentype/inter")
CACHE = Path(__file__).parent / "work_fonts"

# (css family, file stem, weight, style)
FACES = [("Inter", f"Inter-{n}", w, "normal") for n, w in
         [("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800), ("Black", 900)]]
FACES += [("Inter", "Inter-Italic", 400, "italic"), ("Inter", "Inter-BoldItalic", 700, "italic")]
FACES += [("Inter Display", f"InterDisplay-{n}", w, "normal") for n, w in
          [("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800)]]


def otf_to_ttf(src, dst):
    from fontTools.ttLib import TTFont, newTable
    from fontTools.pens.cu2quPen import Cu2QuPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    font = TTFont(str(src))
    gs = font.getGlyphSet()
    glyf = newTable("glyf")
    glyf.glyphs, glyf.glyphOrder = {}, font.getGlyphOrder()
    for name in glyf.glyphOrder:
        pen = TTGlyphPen(gs)
        gs[name].draw(Cu2QuPen(pen, max_err=1.0, reverse_direction=True))
        glyf.glyphs[name] = pen.glyph()
    font["glyf"] = glyf
    font["loca"] = newTable("loca")
    del font["CFF "]
    if "VORG" in font:
        del font["VORG"]
    font["maxp"].tableVersion = 0x00010000
    for attr in ("maxZones", "maxTwilightPoints", "maxStorage", "maxFunctionDefs", "maxInstructionDefs",
                 "maxStackElements", "maxSizeOfInstructions", "maxComponentElements", "maxComponentDepth",
                 "maxPoints", "maxContours", "maxCompositePoints", "maxCompositeContours"):
        setattr(font["maxp"], attr, 0)
    font["maxp"].maxZones = 1
    font["head"].indexToLocFormat = 0
    font["head"].glyphDataFormat = 0
    font["post"].formatType = 2.0
    font["post"].extraNames = []
    font["post"].mapping = {}
    font.sfntVersion = "\x00\x01\x00\x00"
    font.save(str(dst))


def font_face_css():
    CACHE.mkdir(exist_ok=True)
    rules = []
    for family, stem, weight, style in FACES:
        ttf = CACHE / f"{stem}.ttf"
        if not ttf.exists():
            otf_to_ttf(SRC / f"{stem}.otf", ttf)
        data = base64.b64encode(ttf.read_bytes()).decode()
        rules.append(f"@font-face{{font-family:'{family}';src:url(data:font/ttf;base64,{data}) format('truetype');"
                     f"font-weight:{weight};font-style:{style};}}")
    return "".join(rules)
