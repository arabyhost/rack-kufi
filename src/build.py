"""Builds Rack Kufi. Needs fontTools only: python3 build.py"""
import os, sys
from fontTools.agl import AGL2UV as AGL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import newTable
import outline

AGL2UV = dict(AGL, onesuperior=0xB9, twosuperior=0xB2, threesuperior=0xB3)

HERE = os.path.dirname(os.path.abspath(__file__))
CELL, UPM, VERSION = 65, 1000, '1.000'
DAY = 3881088000  # a fixed date (seconds since 1904), so that two builds give the same file
BEND, SOFT, INSIDE = 2.0, 0.28, 0.5  # corner radii in cells: a bend, the end of a stroke, the inside of a bend


def strokes(words):
    cells, flags = {}, ''

    def put(x, y, shape):
        cells[(x, y)] = shape if cells.get((x, y), shape) == shape else '#'
    for w in words:
        if w[0] == '!':
            flags += w[1]
            continue
        n = list(map(int, w[1:].split(',')))
        if w[0] == 'T':
            put(n[0], n[1], '#◢◣◤◥'[n[2] + 1])
            continue
        if w[0] in 'VHR':
            x, y, a, b = {'V': lambda: (n[0], n[1], 2, n[2]), 'H': lambda: (n[0], n[1], n[2], 2), 'R': lambda: n}[w[0]]()
            for i in range(a):
                for j in range(b):
                    put(x + i, y + j, '#')
        else:
            x, y, c = n
            up = w[0] in 'Ss'
            for k in range(c):
                row = y + k if up else y - 1 - k
                put(x + k, row, '◢' if up else '◥')
                put(x + k + 1, row, '#')
                put(x + k + 2, row, '#')
                put(x + k + 3, row, '◤' if up else '◣')
            if w[0] in 'sb':
                continue
            for cx, cy, s in ((x + 2, y - 1, '◤'), (x + c, y + c, '◢')) if up else ((x + 2, y, '◣'), (x + c, y - c - 1, '◥')):
                if (cx, cy) not in cells:
                    cells[(cx, cy)] = s
    return cells, flags


ART = {}
for line in open(os.path.join(HERE, 'letters.txt'), encoding='utf-8'):
    if line.strip() and line[0] != '#':
        key, *words = line.split()
        assert key not in ART, key
        ART[key] = strokes(words)

FONT, CMAP, ADV, INFO, JOIN = {}, {}, {}, {}, {}


def box(parts):
    xs = [(x * s + dx, (x + 1) * s + dx) for cells, s, dx, dy, _ in parts for x, _ in cells]
    ys = [(y * s + dy, (y + 1) * s + dy) for cells, s, dx, dy, _ in parts for _, y in cells]
    return min(a for a, _ in xs), min(a for a, _ in ys), max(b for _, b in xs), max(b for _, b in ys)


def add(name, code, parts, left, right, centre=None, join=(False, False)):
    """parts: (cells, scale, dx, dy, flags). The advance runs from left to right."""
    FONT[name] = [(c, s, dx - left, dy, f) for c, s, dx, dy, f in parts]
    ADV[name] = right - left
    JOIN[name] = join
    if centre is not None:
        x0, y0, x1, y1 = box(parts)
        INFO[name] = (centre - left, y1, y0)
    for c in ([code] if isinstance(code, int) else code or []):
        assert c not in CMAP, hex(c)
        CMAP[c] = name


def part(key, scale=1.0, dx=0.0, dy=0.0):
    return (ART[key][0], scale, dx, dy, ART[key][1])


def size(key):
    return box([part(key)])


# ------------------------------------------------------------------ Latin
SIDE = 1.0
OWN = {'dotlessj': 0x237, 'hyphen': (0x2D, 0xAD, 0x2010, 0x2011), 'periodcentered': (0xB7, 0x2219)}
SKIP = {k for k in ART if '.' in k} | {'alef', 'alefshort', 'beh', 'noon', 'yeh', 'hah', 'dal', 'reh', 'seen', 'sad', 'tah', 'ain', 'feh', 'qaf', 'kaf', 'keheh', 'gaf', 'lam', 'meem', 'heh', 'waw',
                                       'lamalef', 'hamza', 'tatweel', 'wasla', 'd1', 'd2', 'd3', 'd3low', 'madda', 'fatha', 'damma', 'shadda', 'sukun', 'alefabove', 'arcomma', 'arsemicolon',
                                       'arquestion'} | {'n%d' % i for i in range(10)}
for key in ART:
    if key not in SKIP:
        x0, _, x1, _ = size(key)
        add(key, OWN.get(key, AGL2UV.get(key)), [part(key)], x0 - SIDE, x1 + SIDE)
add('space', (0x20, 0xA0), [], 0, 5)
for name, code, key, twice in (('guilsinglleft', 0x2039, 'less', 0), ('guilsinglright', 0x203A, 'greater', 0), ('guillemotleft', 0xAB, 'less', 1), ('guillemotright', 0xBB, 'greater', 1)):
    add(name, code, [part(key, .6, 0, 1)] + ([part(key, .6, 3.6, 1)] if twice else []), -SIDE, 4.2 + 3.6 * twice + SIDE)
ART['star'] = strokes(['R3,0,2,9', 's0,2,5', 'b0,7,5'])
add('asterisk', 0x2A, [part('star', .62, 0, 5.4)], -SIDE, 5 + SIDE)
MARK = {'grave': ['b0,2,2'], 'acute': ['s0,0,2'], 'circumflex': ['s0,0,2', 'b3,2,2'], 'caron': ['b0,2,2', 's3,0,2'], 'dieresis': ['R0,0,2,2', 'R4,0,2,2'],
        'tilde': ['R0,1,4,2', 'R4,0,4,2', 'T4,2,1', 'T3,0,3'], 'ring': ['R0,0,5,1', 'R0,4,5,1', 'R0,0,1,5', 'R4,0,1,5']}
MARK = {k: strokes(v)[0] for k, v in MARK.items()}
PAIRS = {'grave': 'AEIOUaeiou', 'acute': 'AEIOUYaeiouy', 'circumflex': 'AEIOUaeiou', 'dieresis': 'AEIOUYaeiouy', 'tilde': 'ANOano', 'ring': 'Aa', 'caron': 'SZsz'}
for accent, letters in PAIRS.items():
    cells = MARK[accent]
    wide = max(x for x, _ in cells) + 1
    for ch in letters:
        base = 'dotlessi' if ch == 'i' else ch
        x0, _, x1, y1 = size(base)
        k = {'tilde': .7, 'circumflex': .75, 'caron': .75, 'ring': .7}.get(accent, .85)
        dx = (x0 + x1 - wide * k) / 2
        lo, hi = min(x0, dx + .4), max(x1, dx + wide * k - .4)
        add(ch + accent, AGL2UV[ch + accent], [part(base), (cells, k, dx, y1 + 1, 'A' if accent in ('acute', 'grave', 'circumflex', 'caron', 'tilde') else '')], lo - SIDE, hi + SIDE)
CEDILLA = strokes(['R1,2,2,1', 'R1,1,3,1', 'R2,0,2,1', 'R0,-1,4,1'])[0]
for ch in 'Cc':
    x0, _, x1, _ = size(ch)
    add(ch + 'cedilla', AGL2UV[ch + 'cedilla'], [part(ch), (CEDILLA, .8, (x0 + x1) / 2 - 1.8, -2.4, 'A')], x0 - SIDE, x1 + SIDE)
for ch in 'Oo':
    x0, _, x1, y1 = size(ch)
    slash = {}
    if ch == 'O':
        slash = strokes(['V0,0,11', 'V6,0,11', 'H0,9,8', 'H0,0,8', 'S0,3,5'])[0]
    else:
        slash = strokes(['V0,0,8', 'V5,0,8', 'H0,6,7', 'H0,0,7', 'S0,2,4'])[0]
    add(ch + 'slash', AGL2UV[ch + 'slash'], [(slash, 1.0, 0, 0, '')], x0 - SIDE, x1 + SIDE)

SMALL = .56
for name, key in (('onesuperior', 'one'), ('twosuperior', 'two'), ('threesuperior', 'three')):
    add(name, AGL2UV[name], [part(key, SMALL, 0, 11 - 11 * SMALL)], -SIDE * .7, size(key)[2] * SMALL + SIDE * .7)
for name, key in (('ordfeminine', 'a'), ('ordmasculine', 'o')):
    add(name, AGL2UV[name], [part(key, .6, 0, 6.2), (strokes(['R0,0,4,1'])[0], 1.0, .1, 4.4, 'A')], -SIDE * .7, 4.2 + SIDE * .7)
for name, a, b in (('onequarter', 'one', 'four'), ('onehalf', 'one', 'two'), ('threequarters', 'three', 'four')):
    wide = size(a)[2] * SMALL
    add(name, AGL2UV[name], [part(a, SMALL, 0, 11 - 11 * SMALL), (strokes(['s0,0,11'])[0], 1.0, wide - 4.6, 0, 'A'), part(b, SMALL, wide + 5.2, 0)], -SIDE, wide + 5.2 + size(b)[2] * SMALL + SIDE)
for name, key in (('trademark', 'TM'), ('copyright', 'C'), ('registered', 'R')):
    if name == 'trademark':
        add(name, AGL2UV[name], [part('T', .5, 0, 5.5), part('M', .5, 4.8, 5.5)], -SIDE, 9.8 + SIDE)
    else:
        ring = strokes(['R0,0,13,1', 'R0,10,13,1', 'R0,0,1,11', 'R12,0,1,11'])[0]
        add(name, AGL2UV[name], [(ring, 1.0, 0, 0, ''), part(key, .55, 4.3, 2.5)], -SIDE, 13 + SIDE)
for name, key, dy in (('dieresis', 'dieresis', 9), ('acute', 'acute', 9)):
    add(name, AGL2UV[name], [(MARK[key], .85, 0, dy, '')], -SIDE, (max(x for x, _ in MARK[key]) + 1) * .85 + SIDE)
add('cedilla', 0xB8, [(CEDILLA, .8, 0, -2.4, 'A')], -SIDE, 4 + SIDE)

# ------------------------------------------------------------------ Arabic
# where the dots go: above (middle, lower edge), below (middle, upper edge)
SPOT = {'beh': ((8, 4), (8, -1)), 'beh.i': ((4, 7), (4, -1)), 'beh.m': ((3, 7), (3, -1)), 'behwide.m': ((4, 7), (4, -1)), 'beh.f': ((8, 4), (8, -1)),
        'noon': ((5, 1), None), 'noon.f': ((5, 1), None), 'yeh': ((6, 7), (5, -5)), 'yeh.f': ((5, 3), (5, -5)),
        'hah': ((4, 7), (6, -1)), 'hah.f': ((4, 7), (6, -1)), 'hah.i': ((4, 7), (5, -1)), 'hah.m': ((4, 7), (5, -1)),
        'dal': ((4, 8), None), 'dal.f': ((4, 8), None), 'reh': ((6, 6), None), 'reh.f': ((6, 3), None),
        'seen': ((13, 6), None), 'seen.i': ((7, 6), None), 'seen.m': ((7, 6), None), 'seen.f': ((13, 6), None),
        'sad': ((17, 7), None), 'sad.i': ((11, 7), None), 'sad.m': ((11, 7), None), 'sad.f': ((17, 7), None),
        'tah': ((8, 7), None), 'tah.i': ((8, 7), None), 'tah.m': ((8, 7), None), 'tah.f': ((8, 7), None),
        'ain': ((5, 9), None), 'ain.i': ((6, 7), None), 'ain.m': ((6, 8), None), 'ain.f': ((6, 8), None),
        'feh': ((13, 10), None), 'feh.i': ((5, 10), None), 'feh.m': ((5, 7), None), 'feh.f': ((13, 7), None),
        'qaf': ((9, 7), None), 'qaf.f': ((9, 7), None), 'heh': ((4, 8), None), 'heh.f': ((4, 9), None), 'waw': ((4, 7), None), 'waw.f': ((4, 7), None),
        'alefshort': ((1, 10), (1, -1)), 'alefshort.f': ((1, 10), (1, -1)), 'alef': ((1, 12), None), 'alef.f': ((1, 12), None),
        'lamalef': ((1, 12), (6, -1)), 'lamalef.f': ((1, 12), (6, -1)), 'kaf': ((7, 4), None), 'kaf.f': ((7, 4), None)}
DEEP = {'hah': (5, -7), 'hah.f': (5, -7)}
SCALE = {'d1': 1.0, 'd2': 1.0, 'd3': 1.0, 'd3low': 1.0, 'hamza': .6, 'madda': .7, 'wasla': .55, 's': .6}
L = {}


def letter(name, code, skel, mark=None, side=0, dual=True, inner=None):
    L[name] = (code, skel, mark, side, dual, inner or skel)


letter('hamza-ar', 0x621, 'hamza', dual=None)
letter('alefMadda-ar', 0x622, 'alefshort', 'madda', 0, False)
letter('alefHamzaabove-ar', 0x623, 'alefshort', 'hamza', 0, False)
letter('wawHamzaabove-ar', 0x624, 'waw', 'hamza', 0, False)
letter('alefHamzabelow-ar', 0x625, 'alefshort', 'hamza', 1, False)
letter('yehHamzaabove-ar', 0x626, 'yeh', 'hamza', 0, True, 'beh')
letter('alef-ar', 0x627, 'alef', dual=False)
letter('beh-ar', 0x628, 'beh', 'd1', 1)
letter('tehMarbuta-ar', 0x629, 'heh', 'd2', 0, False)
letter('teh-ar', 0x62A, 'beh', 'd2')
letter('theh-ar', 0x62B, 'beh', 'd3')
letter('jeem-ar', 0x62C, 'hah', 'd1', 1)
letter('hah-ar', 0x62D, 'hah')
letter('khah-ar', 0x62E, 'hah', 'd1')
letter('dal-ar', 0x62F, 'dal', dual=False)
letter('thal-ar', 0x630, 'dal', 'd1', 0, False)
letter('reh-ar', 0x631, 'reh', dual=False)
letter('zain-ar', 0x632, 'reh', 'd1', 0, False)
letter('seen-ar', 0x633, 'seen')
letter('sheen-ar', 0x634, 'seen', 'd3')
letter('sad-ar', 0x635, 'sad')
letter('dad-ar', 0x636, 'sad', 'd1')
letter('tah-ar', 0x637, 'tah')
letter('zah-ar', 0x638, 'tah', 'd1')
letter('ain-ar', 0x639, 'ain')
letter('ghain-ar', 0x63A, 'ain', 'd1')
letter('feh-ar', 0x641, 'feh', 'd1')
letter('qaf-ar', 0x642, 'qaf', 'd2', 0, True, 'feh')
letter('kaf-ar', 0x643, 'kaf', 's')
letter('lam-ar', 0x644, 'lam')
letter('meem-ar', 0x645, 'meem')
letter('noon-ar', 0x646, 'noon', 'd1', 0, True, 'beh')
letter('heh-ar', 0x647, 'heh')
letter('waw-ar', 0x648, 'waw', dual=False)
letter('alefMaksura-ar', 0x649, 'yeh', None, 0, True, 'beh')
letter('yeh-ar', 0x64A, 'yeh', 'd2', 1, True, 'beh')
letter('alefWasla-ar', 0x671, 'alefshort', 'wasla', 0, False)
letter('peh-ar', 0x67E, 'beh', 'd3', 1)
letter('tcheh-ar', 0x686, 'hah', 'd3', 1)
letter('jeh-ar', 0x698, 'reh', 'd3', 0, False)
letter('veh-ar', 0x6A4, 'feh', 'd3')
letter('keheh-ar', 0x6A9, 'keheh', None, 0, True, 'kaf')
letter('gaf-ar', 0x6AF, 'gaf', None, 0, True, 'gaf')
letter('yehFarsi-ar', 0x6CC, 'yeh', None, 0, True, 'beh')


def arabic(name, code, skel, form, mark, side):
    key = skel + form
    parts = [part(key)]
    joined = form in ('.i', '.m'), form in ('.m', '.f')
    left, _, right, _ = size(key)
    centre = (left + right) / 2
    if mark == 's' and key not in SPOT:
        mark = None
    if mark:
        x, y = SPOT[key][side]
        if mark == 'd3' and side == 1:
            mark = 'd3low'
            x, y = DEEP.get(key, (x, y))
        k = SCALE[mark]
        x0, y0, x1, y1 = (v * k for v in size(mark))
        dy = y - y0 if side == 0 else y - y1
        dx = x - (x0 + x1) / 2
        parts.append(part(mark, k, dx, dy))
        if dy < 9:
            if not joined[0]:
                left = min(left, dx + x0)
            if not joined[1]:
                right = max(right, dx + x1)
        centre = x if side == 0 else centre
    add(name + {'': '', '.i': '.init', '.m': '.medi', '.f': '.fina'}[form], code, parts, left - (0 if joined[0] else SIDE), right + (0 if joined[1] else SIDE), centre, joined)


for name, (code, skel, mark, side, dual, inner) in L.items():
    arabic(name, code, skel, '', mark, side)
    if dual is not None:
        arabic(name, None, skel, '.f', mark, side)
    if dual:
        arabic(name, None, inner, '.i', mark, side)
        arabic(name, None, 'behwide' if inner == 'beh' and mark in ('d2', 'd3') else inner, '.m', mark, side)
LAMALEF = {'alef-ar': (None, 0), 'alefMadda-ar': ('madda', 0), 'alefHamzaabove-ar': ('hamza', 0), 'alefHamzabelow-ar': ('hamza', 1), 'alefWasla-ar': ('wasla', 0)}
for a, (mark, side) in LAMALEF.items():
    for form in ('', '.f'):
        arabic('lam_' + a, None, 'lamalef', form, mark, side)
add('tatweel-ar', 0x640, [part('tatweel')], 0, 6, 3, (True, True))
for i in range(10):
    x0, _, x1, _ = size('n%d' % i)
    add('n%d-ar' % i, 0x660 + i, [part('n%d' % i)], x0 - SIDE, x1 + SIDE)
for n, c in (('comma', 0x60C), ('semicolon', 0x61B), ('question', 0x61F)):
    x0, _, x1, _ = size('ar' + n)
    add(n + '-ar', c, [part('ar' + n)], x0 - SIDE, x1 + SIDE)
CMAP[0x66A] = 'percent'
K = .5
MARKS = {'fatha': (0x64E, 0, ['fatha']), 'damma': (0x64F, 0, ['damma']), 'kasra': (0x650, 1, ['fatha']), 'fathatan': (0x64B, 0, ['fatha', 'fatha']),
         'dammatan': (0x64C, 0, ['damma', 'damma']), 'kasratan': (0x64D, 1, ['fatha', 'fatha']), 'shadda': (0x651, 0, ['shadda']), 'sukun': (0x652, 0, ['sukun']), 'alefabove': (0x670, 0, ['alefabove'])}
for n, (c, side, arts) in MARKS.items():
    parts = []
    for i, a in enumerate(arts):
        x0, y0, x1, y1 = (v * K for v in size(a))
        parts.append(part(a, K, -x0 + (i * (x1 - x0 + .6) if a == 'damma' else 0), -y0 + (i * 2.0 if a == 'fatha' else 0)))
    add(n + '-ar', c, parts, 0, 0)
    x0, y0, x1, y1 = box(parts)
    INFO[n + '-ar'] = ((x0 + x1) / 2, y1, y0)
for c, n in ((0x200C, 'zwnj'), (0x200D, 'zwj'), (0x200E, 'lrm'), (0x200F, 'rlm')):
    add(n, c, [], 0, 0)
add('.notdef', None, [(strokes(['V0,0,11', 'V6,0,11', 'H0,9,8', 'H0,0,8', '!A'])[0], 1.0, 0, 0, 'A')], -SIDE, 8 + SIDE)

# ------------------------------------------------------------------ kerning, measured on the drawings
UP, LOW = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'


def profile(name):
    lo, hi = {}, {}
    cells, s, dx, dy, _ = FONT[name][0]
    for (x, y), shape in cells.items():
        lo[y] = min(lo.get(y, 99), x + dx + (.5 if shape in '◢◥' else 0))
        hi[y] = max(hi.get(y, -99), x + 1 + dx - (.5 if shape in '◤◣' else 0))
    return lo, hi


PROFILE = {n: profile(n) for n in list(UP + LOW) + ['period', 'comma']}
KERN = []
for a in UP + LOW:
    for b in list(UP + LOW) + ['period', 'comma']:
        if a in UP or b in LOW or len(b) > 1:
            g = min(PROFILE[b][0][v] + ADV[a] - PROFILE[a][1][y] for y in PROFILE[a][1] for v in PROFILE[b][0] if abs(y - v) <= 1) if any(
                abs(y - v) <= 1 for y in PROFILE[a][1] for v in PROFILE[b][0]) else 5
            if g >= 2.5:
                KERN.append((a, b, -round(min(g - 2, 1.7) * CELL * .9)))

# ------------------------------------------------------------------ features
fea = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;', 'languagesystem arab dflt;']
for tag in ('init', 'medi', 'fina'):
    fea.append('feature %s {\n%s\n} %s;' % (tag, '\n'.join('  sub %s by %s.%s;' % (n, n, tag) for n in L if n + '.' + tag in FONT), tag))
fea.append('feature rlig {\n  lookupflag IgnoreMarks;\n%s\n} rlig;' % '\n'.join(
    '  sub lam-ar.init %s.fina by lam_%s;\n  sub lam-ar.medi %s.fina by lam_%s.fina;' % (a, a, a, a) for a in LAMALEF))
fea.append('feature kern {\n%s\n} kern;' % '\n'.join('  pos %s %s %d;' % k for k in KERN))


def anchor(x, y):
    return '<anchor %d %d>' % (round(x * CELL), round(y * CELL))


above = [n + '-ar' for n, m in MARKS.items() if m[1] == 0]
below = [n + '-ar' for n, m in MARKS.items() if m[1] == 1]
fea += ['markClass %s %s @ABOVE;' % (n, anchor(INFO[n][0], 0)) for n in above] + ['markClass %s %s @BELOW;' % (n, anchor(INFO[n][0], INFO[n][1])) for n in below]
bases = [n for n in INFO if n not in above + below]
fea.append('feature mark {\n%s\n} mark;' % '\n'.join('  pos base %s %s mark @ABOVE %s mark @BELOW;' % (n, anchor(INFO[n][0], INFO[n][1] + 1), anchor(INFO[n][0], INFO[n][2] - 1)) for n in bases))
fea.append('feature mkmk {\n%s\n} mkmk;' % '\n'.join('  pos mark %s %s mark @ABOVE;' % (n, anchor(INFO[n][0], INFO[n][1] + .7)) for n in above))
fea.append('table GDEF {\n  GlyphClassDef [%s], [%s], [%s], ;\n} GDEF;' % (' '.join(n for n in FONT if n not in above + below and not n.startswith('lam_') and n != '.notdef'),
                                                                          ' '.join(n for n in FONT if n.startswith('lam_')), ' '.join(above + below)))
FEA = '\n'.join(fea)


def outlines(name):
    pen = TTGlyphPen(None)
    left, right = JOIN[name]
    for cells, scale, dx, dy, flags in FONT[name]:
        wide = max(x for x, _ in cells) + 1
        first = min(x for x, _ in cells)

        def edge(p):  # the side where a letter joins its neighbour stays square
            return scale == 1.0 and p[1] in (0, 2) and ((left and p[0] == first) or (right and p[0] == wide))

        def radius(p, outside, shortest):
            if edge(p):
                return 0
            if not outside:
                return INSIDE
            if 'A' in flags or ('L' in flags and p[0] == first) or (shortest <= 2.01 and 'R' not in flags):
                return SOFT
            return BEND

        def place(x, y):
            extra = 0
            if edge((x, y)):  # and runs a little into it
                extra = -6 if left and x == first else 6
            return round((x * scale + dx) * CELL) + extra, round((y * scale + dy) * CELL)
        outline.draw(pen, cells, radius, place)
    return pen.glyph()


def main(out):
    order = ['.notdef', 'space'] + sorted(n for n in FONT if n not in ('.notdef', 'space'))
    glyphs = {n: outlines(n) for n in order}
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(CMAP)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({n: (round(ADV[n] * CELL), getattr(glyphs[n], 'xMin', 0) or 0) for n in order})
    fb.setupHorizontalHeader(ascent=1050, descent=-520)
    fb.updateHead(fontRevision=float(VERSION), created=DAY, modified=DAY, lowestRecPPEM=14)
    fb.setupNameTable({'copyright': 'Copyright 2026 ArabyHost (https://arabyhost.com)', 'familyName': 'Rack Kufi', 'styleName': 'Regular',
                       'uniqueFontIdentifier': VERSION + ';ARHO;RackKufi-Regular', 'fullName': 'Rack Kufi Regular', 'version': 'Version ' + VERSION,
                       'psName': 'RackKufi-Regular', 'manufacturer': 'ArabyHost', 'designer': 'ArabyHost Team', 'description':
                       'A heavy square Kufi for Arabic with a Latin of the same build. Every stroke and every gap is two cells of one grid, like units in a server rack.',
                       'vendorURL': 'https://arabyhost.com', 'designerURL': 'https://arabyhost.com', 'licenseDescription':
                       'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org',
                       'licenseInfoURL': 'https://openfontlicense.org', 'sampleText': 'خادم واحد Rack 42U'}, mac=False)
    fb.setupOS2(version=4, sTypoAscender=1050, sTypoDescender=-520, sTypoLineGap=0, usWinAscent=1320, usWinDescent=780, sxHeight=8 * CELL, sCapHeight=11 * CELL,
                achVendID='ARHO', fsType=0, fsSelection=0x40 | 0x80, usWeightClass=400, usWidthClass=5,
                ulUnicodeRange1=(1 << 0) | (1 << 1) | (1 << 13) | (1 << 31), ulCodePageRange1=(1 << 0) | (1 << 6))
    fb.setupPost(underlinePosition=-160, underlineThickness=2 * CELL)
    addOpenTypeFeaturesFromString(fb.font, FEA)
    fb.font['gasp'] = gasp = newTable('gasp')
    gasp.version, gasp.gaspRange = 1, {0xFFFF: 0x000A}  # smooth edges, no grid fitting
    fb.font.recalcTimestamp = False
    os.makedirs(out, exist_ok=True)
    fb.save(os.path.join(out, 'RackKufi-Regular.ttf'))
    fb.font.flavor = 'woff2'
    try:
        fb.save(os.path.join(out, 'RackKufi-Regular.woff2'))
    except ImportError:
        print('no brotli module: woff2 skipped')
    print(len(order), 'glyphs', len(CMAP), 'characters', len(KERN), 'kerning pairs')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'fonts'))
