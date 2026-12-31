# The print-and-play kit: one place that draws every 4 x 6 landscape card in the house style. Single-sided, nothing on the backs (owner, Dec 30, 2026).
# Run `python3 tools/print/make.py` to draw them all. Each set becomes print/play/<set>.pdf and one picture a card, and print/play/sets.js lists them for the Print Play page.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.dirname(os.path.dirname(HERE)) + '/'
_p = SITE + 'tools/bounty/cards.py'; _g = {'__file__': _p}; exec(compile(open(_p).read().split('\nLAD=')[0], _p, 'exec'), _g)   # the house style, from the first cards (only its helpers: the rest of that file draws cards)
base, T, P, B, M, INK, MUT, GOLD, RC, Image, ImageDraw, ImageFont, ImageFilter = (_g[k] for k in 'base T P B M INK MUT GOLD RC Image ImageDraw ImageFont ImageFilter'.split())
S = 2; W, H = 1800, 1200                                                          # 300 dpi, drawn double and shrunk
BLU = (95, 190, 255); GRN = (92, 230, 140); ORG = (255, 150, 90); RED = (255, 96, 88); PUR = (200, 140, 255); BOX = (15, 32, 56); LINE = (52, 92, 134)
def new(col=BLU): im = base(col, False); return im, ImageDraw.Draw(im)
def rect(d, x, y, w, h, fill=BOX, line=None, r=14, lw=3): d.rounded_rectangle([x*S, y*S, (x+w)*S, (y+h)*S], r*S, fill=fill, outline=line, width=lw*S if line else 0)
def title(d, t, sub, col, size=76): T(d, 44, 26, t, B(size), INK); T(d, 46, 30 + size * 1.16, sub, M(30), col)
def foot(d, code, col): T(d, 1756, 1140, 'HOMELANCER', B(36), INK, 'rs'); T(d, 1756, 1172, 'homelancergame.com', M(24), col, 'rs'); T(d, 44, 1172, code, M(24), MUT, 'ls')
def pic(im, path, cx, cy, w, h, flip=False):
    a = Image.open(path if path.startswith('/') else SITE + path).convert('RGBA'); a = a.crop(a.getbbox())
    if flip: a = a.transpose(Image.FLIP_LEFT_RIGHT)
    k = min(w*S/a.width, h*S/a.height); a = a.resize((max(1, int(a.width*k)), max(1, int(a.height*k))), Image.LANCZOS); im.paste(a, (int(cx*S-a.width/2), int(cy*S-a.height/2)), a)
def cover(im, path, x, y, w, h, r=14, at=.5, dim=0, top=.5):                       # a picture that fills its box
    a = Image.open(path if path.startswith('/') else SITE + path).convert('RGB'); k = max(w*S/a.width, h*S/a.height); a = a.resize((int(a.width*k)+1, int(a.height*k)+1), Image.LANCZOS); ox = int((a.width-w*S)*at); oy = int((a.height-h*S)*top); a = a.crop((ox, oy, ox+w*S, oy+h*S))
    if dim: a = Image.blend(a, Image.new('RGB', a.size, (5, 9, 20)), dim)
    m = Image.new('L', a.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, a.width-1, a.height-1], r*S, fill=255); im.paste(a, (x*S, y*S), m)
def die(d, x, y, n, s=54, col=GOLD):                                               # a die face with its pips
    rect(d, x, y, s, s, (20, 40, 68), col, s*.18, 3); q = s*.26; c = (x+s/2, y+s/2); r = s*.085
    for a, b in {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)], 5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}[n]:
        d.ellipse([(c[0]+a*q-r)*S, (c[1]+b*q-r)*S, (c[0]+a*q+r)*S, (c[1]+b*q+r)*S], fill=INK)
def wide(d, t, f): return d.textlength(t, font=f) / S
def fit(d, t, w, size, face=B):                                                    # the biggest size that fits
    while size > 16 and wide(d, t, face(size)) > w: size -= 1
    return face(size)
def lines(d, x, y, t, w, sz=28, fill=INK, lh=None): return P(d, x, y, t, w, sz, fill, lh or sz * 1.3)
def height(d, t, w, sz, lh=None):
    n, line = 1, ''
    for q in t.split():
        tr = (line + ' ' + q).strip()
        if wide(d, tr, M(sz)) > w: n += 1; line = q
        else: line = tr
    return n * (lh or sz * 1.3)
SETS = []
def done(im): return im.resize((W, H), Image.LANCZOS)
def ship(key, name, about, cards, out=None, **o):                                   # write a set: a print file, and a picture of every card
    folder = SITE + 'print/play/'; os.makedirs(folder, exist_ok=True); cards = [(c, done(i) if i.width != W else i) for c, i in cards]
    for f in os.listdir(folder):
        if f.startswith(key + '-') and f[len(key)+1:-5].isdigit(): os.remove(folder + f)
    cards[0][1].save(folder + key + '.pdf', save_all=True, append_images=[c[1] for c in cards[1:]], resolution=300, quality=88)
    for i, (n, c) in enumerate(cards): c.save(folder + f'{key}-{i+1}.webp', quality=80, method=6)
    SETS.append({'k': key, 'n': name, 't': about, 'c': [n for n, _ in cards], **o}); print(key, len(cards), 'cards')
