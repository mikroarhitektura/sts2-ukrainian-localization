"""Make the fonts embedded in the mod DLL (mod/fonts/<Family>-Regular|Bold|Italic.ttf) from OFL fonts.
The mod uses Balsamiq Sans 1.020 (Michael Angeles, SIL OFL 1.1, https://github.com/google/fonts/tree/main/ofl/balsamiqsans):
  python tools/make_fonts.py BalsamiqSans-Regular.ttf=BalsamiqSans-Regular.ttf BalsamiqSans-Bold.ttf=BalsamiqSans-Bold.ttf BalsamiqSans-Italic.ttf=BalsamiqSans-Italic.ttf
Another family for a local test: python tools/make_fonts.py ... then dotnet build mod/src -c Release -p:FontFamily=<Family>.
usage: python tools/make_fonts.py <src.ttf>[@<axis>:<value>,...]=<out.ttf> ...
"@axis:value,..." cuts a static instance from a variable font (pin every axis), e.g. "Merriweather[opsz,wdth,wght].ttf@wght:400,wdth:100,opsz:18=Merriweather-Regular.ttf".
Only for fonts whose license allows modified versions (OFL without a Reserved Font Name, or rename the font).
Requires: pip install fonttools skia-pathops

The game renders its fonts as MSDF (copied from Kreon in MainFile.cs). For MSDF the outlines must be clean:
- composite glyphs (й = и + breve, ї = ı + dieresis, ...) are decomposed: Godot's MSDF misplaced offset components;
- overlapping contours are merged: MSDF drew stray dots where contours overlap.
The fonts are subset to the scripts the game text uses."""
import sys, os
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools import subset
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.varLib.instancer import instantiateVariableFont

# Latin, Latin-1/Extended, modifiers & combining marks, Cyrillic, punctuation, currency, letterlike, arrows, math
RANGES = [(0x20, 0x24F), (0x2B0, 0x36F), (0x400, 0x52F), (0x2000, 0x206F), (0x20A0, 0x20CF),
          (0x2100, 0x215F), (0x2190, 0x21FF), (0x2200, 0x22FF), (0x25A0, 0x25FF)]
OUT = os.path.join(os.path.dirname(__file__), '..', 'mod', 'fonts')


def decompose(font):
    gs, glyf = font.getGlyphSet(), font['glyf']
    n = 0
    for name in font.getGlyphOrder():
        if glyf[name].isComposite():
            rec = DecomposingRecordingPen(gs)
            gs[name].draw(rec)
            pen = TTGlyphPen(None)
            rec.replay(pen)
            glyf[name] = pen.glyph()
            n += 1
    return n


def make(arg):
    src, out = arg.rsplit('=', 1)
    src, _, axes = src.partition('@')
    font = TTFont(src)
    if axes:
        loc = {k: float(v) for k, v in (a.split(':') for a in axes.split(','))}
        font = instantiateVariableFont(font, loc)
    opts = subset.Options(); opts.name_IDs = ['*']; opts.notdef_outline = True
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=[u for a, b in RANGES for u in range(a, b + 1)])
    sub.subset(font)
    n = decompose(font)
    removeOverlaps(font)
    font.save(os.path.join(OUT, out))
    print(out, 'decomposed', n)


for src in sys.argv[1:]:
    make(src)
