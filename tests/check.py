"""Checks the built font: python3 tests/check.py fonts/RackKufi-Regular.ttf (needs fonttools and uharfbuzz)."""
import sys
import uharfbuzz as hb
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

path = sys.argv[1]
font, bad = TTFont(path), []
cmap, glyphs = font.getBestCmap(), font.getGlyphSet()

latin = set(range(0x20, 0x7F)) | set(range(0xA0, 0x100)) - {0xAD} | set(map(ord, 'ŒœŠšŽžŸ–—‘’‚“”„•…‹›€™'))
arabic = set(range(0x621, 0x63B)) | set(range(0x640, 0x653)) | set(range(0x660, 0x66A)) | set(map(ord, '،؛؟پچژڤگ'))
bad += ['no glyph for ' + chr(c) for c in sorted(latin | arabic) if c not in cmap]

for name in font.getGlyphOrder():
    bounds, area = BoundsPen(glyphs), AreaPen(glyphs)
    glyphs[name].draw(bounds)
    glyphs[name].draw(area)
    if bounds.bounds and area.value >= 0:
        bad.append(name + ' is drawn the wrong way round')
    if bounds.bounds and not -font['OS/2'].usWinDescent <= bounds.bounds[1] <= bounds.bounds[3] <= font['OS/2'].usWinAscent:
        bad.append(name + ' is taller than the line')

face = hb.Face(hb.Blob.from_file_path(path))
shaper, order = hb.Font(face), font.getGlyphOrder()


def shape(text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(shaper, buf)
    return [order[i.codepoint] for i in buf.glyph_infos][::-1], buf.glyph_positions[::-1]


names, _ = shape('ببب')
if [n.split('.')[-1] for n in names] != ['init', 'medi', 'fina']:
    bad.append('three behs do not join: %s' % names)
for word in 'لا', 'لأ', 'لإ', 'لآ', 'بلا':
    names, _ = shape(word)
    if len(names) != len(word) - 1:
        bad.append(word + ' has no lam-alef: %s' % names)
names, places = shape('بَّ')
if len(names) != 3 or not (places[1].y_offset or places[1].x_offset) or places[2].y_offset <= places[1].y_offset:
    bad.append('shadda and fatha are not stacked: %s' % [(n, p.x_offset, p.y_offset) for n, p in zip(names, places)])

print('\n'.join(bad) or '%d characters, %d glyphs: ok' % (len(cmap), len(order)))
sys.exit(bool(bad))
