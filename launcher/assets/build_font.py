import sys, os, gzip, shutil
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
from fontTools.merge import Merger
from fontTools.ttLib import newTable

src, out = sys.argv[1], sys.argv[2]
LATIN = list(range(0x20, 0x7F)) + list(range(0xA0, 0x180)) + list(range(0x2010, 0x2028)) + list(range(0x2030, 0x203B)) \
    + [0x20A9, 0x2122, 0x2190, 0x2191, 0x2192, 0x2193, 0x00D7, 0x25A0, 0x25A1, 0x25CF, 0x2022, 0x2026]
KOREAN = list(range(0xAC00, 0xD7A4)) + list(range(0x1100, 0x1200)) + list(range(0x3130, 0x3190)) \
    + list(range(0x3000, 0x3040)) + list(range(0xFF01, 0xFF5F)) + [0x25B6, 0x25C0, 0x2605, 0x2606]

def sub(font, unicodes, layout):
    o = subset.Options()
    o.layout_features = ['kern', 'liga', 'calt', 'ccmp', 'locl', 'mark', 'mkmk'] if layout else []
    o.name_IDs = ['*']; o.notdef_outline = True; o.glyph_names = False; o.hinting = False
    s = subset.Subsetter(o); s.populate(unicodes=unicodes); s.subset(font)
    return font

def build(style, gs_loc, kr_loc):
    gs = instancer.instantiateVariableFont(TTFont(os.path.join(src, 'GoogleSans.ttf')), gs_loc)
    kr = instancer.instantiateVariableFont(TTFont(os.path.join(src, 'NotoSansKR.ttf')), kr_loc)
    sub(gs, LATIN, True); sub(kr, KOREAN, False)
    for t in ('GSUB', 'GPOS', 'GDEF', 'BASE', 'STAT', 'vhea', 'vmtx', 'gasp'):
        if t in kr: del kr[t]
    for t in ('BASE', 'STAT', 'gasp'):
        if t in gs: del gs[t]
    for f in (gs, kr):
        mp = f['maxp']
        for k in ('maxZones', 'maxTwilightPoints', 'maxStorage', 'maxFunctionDefs', 'maxInstructionDefs', 'maxStackElements', 'maxSizeOfInstructions'):
            if not hasattr(mp, k): setattr(mp, k, 0)
        os2 = f['OS/2']
        print('  os2 attrs', sorted(k for k in vars(os2) if not k.startswith('_'))[:0])
    a = os.path.join(out, 'gs.ttf'); b = os.path.join(out, 'kr.ttf')
    gs.save(a); kr.save(b)
    m = Merger().merge([a, b])
    asc, desc = 1160, 288
    m['hhea'].ascent, m['hhea'].descent, m['hhea'].lineGap = asc, -desc, 0
    os2 = m['OS/2']
    os2.usWinAscent, os2.usWinDescent = asc, desc
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = 880, -120, 0
    bold = style == 'Bold'
    os2.usWeightClass = 700 if bold else 400
    os2.fsSelection = (os2.fsSelection & ~0b1100001) | (0b100000 if bold else 0b1000000)
    m['head'].macStyle = 1 if bold else 0
    name = m['name']
    for rec in list(name.names):
        if rec.nameID in (1, 2, 3, 4, 6, 16, 17, 21, 22, 25):
            name.removeNames(nameID=rec.nameID)
    for nid, val in {1: 'COSMOS Sans', 2: style, 3: 'COSMOS Sans ' + style + ' 1.0', 4: 'COSMOS Sans ' + style, 6: 'COSMOSSans-' + style}.items():
        name.setName(val, nid, 3, 1, 0x409); name.setName(val, nid, 1, 0, 0)
    name.setName('Based on Google Sans (OFL-1.1) and Noto Sans KR (OFL-1.1). Merged and subset for the COSMOS launcher.', 10, 3, 1, 0x409)
    for t in ('STAT', 'MVAR', 'HVAR'):
        if t in m: del m[t]
    gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x000F}
    m['gasp'] = gasp
    path = os.path.join(out, 'CosmosSans-%s.ttf' % style)
    m.save(path)
    with open(path, 'rb') as f, gzip.open(path + '.gz', 'wb', 9) as g: shutil.copyfileobj(f, g)
    cm = TTFont(path).getBestCmap()
    print(style, 'glyphs', len(TTFont(path).getGlyphOrder()), 'hangul', sum(1 for c in range(0xAC00, 0xD7A4) if c in cm),
          'A', 0x41 in cm, 'size', os.path.getsize(path), 'gz', os.path.getsize(path + '.gz'))

build('Regular', {'opsz': 17, 'wght': 400, 'GRAD': 40}, {'wght': 450})
build('Bold', {'opsz': 17, 'wght': 700, 'GRAD': 0}, {'wght': 700})
