# The planet maps on 4 x 6 landscape cards. New Terra and Veranthos Prime are 12 x 12 inches on six cards that butt together, plus an overview card each. The art is the finished maps in print/, quarter-inch squares and all.
from kit import *
import subprocess, glob, tempfile
def pages(f): t = tempfile.mkdtemp(); subprocess.run(['pdfimages', '-all', SITE + f'print/{f}-map.pdf', t + '/p'], check=True); return [Image.open(p).convert('RGB') for p in sorted(glob.glob(t + '/p*'))]
SIDE = {'Unity': (96, 190, 255), 'Elyza': (255, 166, 60)}
# name, whose, what, which of the nine sectors
NT = ('New Terra', 'NT', [('Port Meridian', 'Unity', 'Dock and city', 'B2'), ('Research Dome', 'Unity', 'Facility, level 1', 'B2'), ('Foundry Shaft B', 'Unity', 'Facility, level 2', 'B3'), ('Relay Bunker', 'Unity', 'Facility, level 3', 'C1'), ('Iron Foundry', 'Elyza', 'Dock', 'C2'), ('Old Mine', 'Elyza', 'Facility, level 1', 'A1'), ('Foundry Shaft A', 'Elyza', 'Facility, level 2', 'A2'), ('Cold Store', 'Elyza', 'Facility, level 3', 'A3')], 'Solara’s big world. A Low mission goes to a level 1 facility, Medium to level 2, High to level 3.')
VP = ('Veranthos Prime', 'VP', [('Harmonyville', 'Unity', 'Capital city', 'A1'), ('Unity Sky Port', 'Unity', 'Dock', 'A1'), ('Justice Bay', 'Unity', 'Town', 'A3'), ('Haven Gate', 'Unity', 'Town', 'B2'), ('Veranthos Capitol', 'Unity', 'Facility', 'B2'), ('Sump Bunker', 'Unity', 'Facility', 'B3'), ('Sovereign Landing', 'Unity', 'City', 'C3'), ('Elyza Air Dock', 'Elyza', 'Dock', 'C3')], 'Unity’s capital world, four cities and two docks.')
def over(big, name, code, L, about):
    im, d = new(); a = big.resize((1080*S, 1080*S), Image.LANCZOS); im.paste(a, (44*S, 60*S)); 
    d.line([584*S, 60*S, 584*S, 1140*S], fill=INK, width=5*S); [d.line([44*S, (60+360*i)*S, 1124*S, (60+360*i)*S], fill=INK, width=5*S) for i in (1, 2)]; rect(d, 44, 60, 1080, 1080, None, BLU, 4, 5)
    for n in range(6): x, y = 44 + n % 2*540 + 496, 60 + n//2*360 + 44; d.ellipse([(x-32)*S, (y-32)*S, (x+32)*S, (y+32)*S], fill=GOLD); T(d, x, y, str(n+1), B(40), (6, 12, 24), 'mm')
    x, w = 1164, 592; T(d, x, 52, name.upper(), fit(d, name.upper(), w, 62), INK); y = P(d, x, 134, about, w, 28, BLU, 36) + 10
    for n, s, t, sec in L: rect(d, x, y, w, 78, line=SIDE[s]); T(d, x+18, y+10, n, B(29), INK); T(d, x+18, y+46, f'{s}. {t}', M(24), SIDE[s]); T(d, x+w-18, y+40, sec, B(36), INK, 'rm'); y += 85
    y += 6; y = P(d, x, y, 'Lay the six cards edge to edge, two across and three down. The yellow numbers are the cards. Every square is a quarter inch.', w, 26, INK, 34); assert y < 1090, y
    foot(d, '', BLU); T(d, 1164, 1172, f'HL-{code}-0', M(24), MUT, 'ls'); return im
def six(f, info):
    C = pages(f); big = Image.new('RGB', (3600, 3600)); [big.paste(c.crop((0, 0, 1200, 1200)), (i % 3*1200, i//3*1200)) for i, c in enumerate(C)]; n = info[0]
    return [(f'{n}, overview', done(over(big, *info)))] + [(f'{n}, {i+1} of 6', big.crop((i % 2*1800, i//2*1200, i % 2*1800+1800, i//2*1200+1200))) for i in range(6)]
def haven():                                                                      # the moon, 6 x 6 inches: one whole card, and one with the key under it
    a, b_ = pages('haven'); m = Image.new('RGB', (1800, 1800)); m.paste(a.crop((300, 0, 1200, 1800)), (0, 0)); m.paste(b_.crop((0, 0, 900, 1800)), (900, 0)); two = Image.new('RGB', (W*S, H*S), (9, 20, 38)); two.paste(m.crop((0, 1200, 1800, 1800)).resize((W*S, 600*S), Image.LANCZOS), (0, 0)); d = ImageDraw.Draw(two); d.rectangle([0, 600*S, W*S, 606*S], fill=BLU)
    T(d, 44, 636, 'HAVEN', B(76)); T(d, 46, 726, 'New Terra’s moon. Two cards, one under the other.', M(30), BLU)
    for i, (n, t) in enumerate((('Haven Landing', 'Unity dock. Land here.'), ('Selene Habitat', 'Unity facility, level 1'), ('Regolith Mine', 'Unity facility, level 2'))): rect(d, 44+i*576, 800, 560, 118, line=BLU); T(d, 66+i*576, 818, n, B(36)); T(d, 66+i*576, 868, t, M(28), BLU)
    P(d, 44, 950, 'Every square is a quarter inch. Rival bases stay hidden until somebody finds them.', 1200, 30, INK, 40); foot(d, 'HL-HAV-2', BLU); return [('Haven, top', m.crop((0, 0, 1800, 1200))), ('Haven, bottom', done(two))]
def make():
    C = six('new-terra', NT) + haven() + six('veranthos-prime', VP) + [(f'Concord, {i+1} of 4', p) for i, p in enumerate(pages('concord'))] + [('Bastion', pages('bastion')[0])]
    ship('planets', 'Planet maps', 'New Terra and Veranthos Prime, 12 x 12 inches each with an overview card, the moon Haven, and the small worlds Concord and Bastion.', C, g='Maps')
