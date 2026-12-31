# The star systems, four to a card, and the galaxy map, one inch a system. Straight from the digital game's own layout (galaxy/data.js).
# Owner, Dec 30, 2026: four systems on a 4 x 6, quarter-inch squares, dots for suns, lines for trade lanes, move along the lanes. The galaxy: one-inch systems, dots for suns, planets and gates, some with art.
from kit import *
import json, subprocess
MAP = json.loads(subprocess.run(['node', '-e', "global.window={};require('vm').runInThisContext(require('fs').readFileSync(process.argv[1],'utf8'));process.stdout.write(JSON.stringify(window.GALAXY))", SITE + 'galaxy/data.js'], capture_output=True, text=True, check=True).stdout)
hexc = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
COL = {k: hexc(v) for k, v in dict(Unity='#6fb8ff', Imperium='#ff5c56', Liberator='#50d2c8', Savagers='#ff7832', Elyza='#7d9cff', Covenant='#b478ff', Solarion='#ffbe46', Orion='#4fc07a', Neutral='#a9b4c0', Void='#7c8898', Hidden='#d8dee6', Heart='#ffffff', Enemy='#ff4a68').items()}
SUN = (255, 214, 90); LANE = (110, 214, 255); GATE = (120, 255, 214); PLA = (140, 170, 255); STA = INK
cr = lambda k: (ord(MAP[k]['t'][0]) - 65, int(MAP[k]['t'][1:]) - 1); AT = {cr(k): k for k in MAP}
who = lambda s: (short(s['h']) or 'Hostile') if s['f'] == 'Enemy' else {'Void': 'Empty space', 'Heart': 'The Heart', 'Hidden': 'Hidden'}.get(s['f'], s['f'])
Q = 75; NX, NY = 11, 7                                                             # a quarter inch, and how many squares each system gets
def snap(s):                                                                      # every place on its own square, as near as it can be to where it is in the game
    used, out = set(), []; order = {'u': 0, 's': 1, 'g': 2, 'p': 3, 'j': 4, 'b': 5, 'c': 6}
    ref = {i['n'] + str(n): i for n, i in enumerate(s['i'])}; I = sorted(range(len(s['i'])), key=lambda n: order[s['i'][n]['k']])
    for n in I:
        i = s['i'][n]; fx, fy = i['x'] / 10 * NX - .5, i['y'] / 10 * NY - .5; best = None
        for c in range(NX):
            for r in range(NY):
                if (c, r) in used: continue
                near = sum(1 for u in used if abs(u[0]-c) < 2 and abs(u[1]-r) < 1) if i['k'] in 'usgp' else 0; v = (c-fx)**2 + (r-fy)**2 + near * .9
                if best is None or v < best[0]: best = (v, c, r)
        used.add(best[1:]); out.append((i, best[1], best[2]))
    return out
def end(pos, a, b):                                                               # where a lane ends: the place right there, or the nearest one
    k = min(pos, key=lambda q: (q[0]-a)**2 + (q[1]-b)**2); LOOSE.append(((k[0]-a)**2 + (k[1]-b)**2)**.5); return pos[k]
LOOSE = []
def calm(a, r): return a.filter(ImageFilter.GaussianBlur(r))                     # the sky's own little planets would look like places you can fly to
def hides(L):                                                                     # the six nebula clouds a bounty or an enemy ship can be in, numbered from the top left
    C = sorted((x for x in L if x[0]['k'] == 'c'), key=lambda x: (x[2], x[1])); veil = [x for x in C if not x[0].get('o')]; rocks = [x for x in C if x[0].get('o')]
    six = sorted((veil + rocks)[:6], key=lambda x: (x[2], x[1])); return {id(x[0]): n + 1 for n, x in enumerate(six)}
import re
def short(n, s=None): m = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', n); t = m.replace(' Station', '').replace('Space ', ''); return m if s and t != m and any(i['n'] == t for i in s['i']) else t
def board(im, d, k, ox, oy):
    s = MAP[k]; col = COL[s['f']]; rect(d, ox+6, oy+6, 888, 588, (7, 13, 26), col, 12, 3); f = fit(d, s['n'], 470, 34); T(d, ox+24, oy+12, s['n'], f, INK); T(d, ox+30+wide(d, s['n'], f), oy+22, who(s) + (', capital' if s['r'] == 'capital' else ''), M(22), col); T(d, ox+876, oy+18, 'Galaxy ' + s['t'], B(24), MUT, 'ra')
    gx, gy = ox + 37, oy + 58; X = lambda c: gx + (c+.5)*Q; Y = lambda r: gy + (r+.5)*Q
    try:
        a = Image.open(SITE + f'galaxy/sky/{k}.webp').convert('RGB'); a = a.resize((NX*Q*S, NX*Q*S), Image.LANCZOS).crop((0, (NX-NY)*Q*S//2, NX*Q*S, (NX+NY)*Q*S//2)); im.paste(Image.blend(calm(a, 26), Image.new('RGB', a.size, (6, 11, 23)), .62), (gx*S, gy*S))
    except FileNotFoundError: pass
    for c in range(NX+1): d.line([(gx+c*Q)*S, gy*S, (gx+c*Q)*S, (gy+NY*Q)*S], fill=(44, 66, 96), width=2)
    for r in range(NY+1): d.line([gx*S, (gy+r*Q)*S, (gx+NX*Q)*S, (gy+r*Q)*S], fill=(44, 66, 96), width=2)
    L = snap(s); num = hides(L); pos = {(i['x'], i['y']): (c, r) for i, c, r in L if i['k'] in 'sgpj'}
    for a, b_, c, e in s['l']:
        p, q = end(pos, a, b_), end(pos, c, e)
        if p != q: d.line([X(p[0])*S, Y(p[1])*S, X(q[0])*S, Y(q[1])*S], fill=(20, 60, 86), width=14*S); d.line([X(p[0])*S, Y(p[1])*S, X(q[0])*S, Y(q[1])*S], fill=LANE, width=5*S)
    taken = []; dot = lambda x, y, r, c, o=None: d.ellipse([(x-r)*S, (y-r)*S, (x+r)*S, (y+r)*S], fill=c, outline=o, width=3*S)
    for i, c, r in L:
        x, y, t = X(c), Y(r), i['k']; taken.append((x-26, y-26, x+26, y+26))
        if t == 'u': dot(x, y, 34, (120, 84, 20)); dot(x, y, 25, SUN)
        elif t == 'p': dot(x, y, 20, PLA, (220, 230, 255))
        elif t == 's': h = 23; d.polygon([(x*S, (y-h)*S), ((x+h)*S, y*S), (x*S, (y+h)*S), ((x-h)*S, y*S)], fill=(12, 24, 44), outline=COL.get(i['s'].split()[0], STA), width=5*S); dot(x, y, 6, COL.get(i['s'].split()[0], STA))
        elif t == 'g': dot(x, y, 22, (10, 26, 40), GATE if not i.get('w') else PUR); dot(x, y, 8, GATE if not i.get('w') else PUR)
        elif t == 'j': dot(x, y, 9, LANE); taken[-1] = (x-10, y-10, x+10, y+10)
        elif t == 'b': [dot(x+a, y+b_, z, (150, 140, 130)) for a, b_, z in ((-16, -8, 8), (4, -14, 6), (14, 4, 9), (-6, 10, 7), (-20, 14, 5))]
        else:
            rock = i.get('o'); cc = hexc(i['col']); fillc = tuple(int(v*.42) for v in cc); [dot(x+a, y+b_, z, fillc) for a, b_, z in ((-14, 4, 18), (12, 6, 19), (0, -9, 20))]
            if id(i) in num: T(d, x, y, str(num[id(i)]), B(33), INK, 'mm')
            elif rock: [dot(x+a, y+b_, 5, cc) for a, b_ in ((-10, 4), (6, -6), (12, 8))]
    miss = 0
    for i, c, r in sorted(L, key=lambda q: 'ugsp'.find(q[0]['k'])):
        if i['k'] not in 'sgpu': continue
        t = short(i['n'], s) if i['k'] in 'sp' else 'Sun' if i['k'] == 'u' else short(i['s']).replace('To ', ''); ftc = {'g': GATE, 'p': (190, 206, 255), 's': INK, 'u': SUN}[i['k']]
        if i.get('w'): ftc = (216, 176, 255)
        x, y = X(c), Y(r); done_ = False
        for sz in (21, 19, 17):
            ft = B(sz); ws = t.split(); opts = [[t]]
            if len(ws) > 1: k_ = min(range(1, len(ws)), key=lambda q: abs(len(' '.join(ws[:q])) - len(' '.join(ws[q:])))); opts.append([' '.join(ws[:k_]), ' '.join(ws[k_:])])
            for ls in opts:
                w = max(wide(d, l, ft) for l in ls); h = len(ls) * (sz + 1)
                for bx, by in ((x-w/2, y+27), (x-w/2, y-28-h), (x+29, y-h/2), (x-29-w, y-h/2), (x-10, y+27), (x-w+10, y+27), (x-10, y-28-h), (x-w+10, y-28-h)):
                    if bx < gx+2 or bx+w > gx+NX*Q-2 or by < gy+1 or by+h > gy+NY*Q-1: continue
                    if any(bx < q[2]+1 and bx+w > q[0]-1 and by < q[3] and by+h > q[1] for q in taken): continue
                    for n, l in enumerate(ls): d.text(((bx+w/2)*S, (by+n*(sz+1)+h/len(ls)/2)*S), l, font=ft, fill=ftc, anchor='mm', stroke_width=3*S, stroke_fill=(5, 10, 20))
                    taken.append((bx, by, bx+w, by+h)); done_ = True; break
                if done_: break
            if done_: break
        if not done_: miss += 1; print('  no room for', k, t)
    return miss
def order():                                                                      # neighbours stay together: blocks of four, then what's left along the right and the bottom
    B4 = [[(c+a, r+b) for b in (0, 1) for a in (0, 1)] for r in range(0, 10, 2) for c in range(0, 10, 2)]; left = [(10, r) for r in range(11)] + [(c, 10) for c in range(9, -1, -1)]
    return [[AT[p] for p in b_] for b_ in B4] + [[AT[p] for p in left[i:i+4]] for i in range(0, len(left), 4)]
def key(d, x, y, w):                                                               # what the dots mean
    L = [('Sun', SUN), ('Planet', PLA), ('Station', INK), ('Jump gate', GATE), ('Warp gate', PUR), ('Trade lane', LANE)]
    for i, (n, c) in enumerate(L): yy = y + i*44; (d.line([(x-14)*S, yy*S, (x+16)*S, yy*S], fill=c, width=6*S) if n == 'Trade lane' else d.ellipse([(x-11)*S, (yy-11)*S, (x+11)*S, (yy+11)*S], fill=c)); T(d, x+30, yy, n, M(26), INK, 'lm')
def systems():
    out = []
    for g in order():
        im = Image.new('RGB', (W*S, H*S), (4, 8, 16)); d = ImageDraw.Draw(im)
        for n, k in enumerate(g): board(im, d, k, n % 2 * 900, n // 2 * 600)
        if len(g) < 4:                                                            # the last card has room for the key
            title(d, '', '', BLU); y = 640; T(d, 60, y, 'STAR SYSTEMS', B(60)); T(d, 60, y+78, 'Every square is a quarter inch. Fly along the trade lanes.', M(30), BLU); key(d, 80, y+160, 0)
            P(d, 420, y+140, 'On a trade lane three squares count as one. Off the lane every square counts, and rocks and clouds count double.', 640, 30, INK, 40); P(d, 420, y+310, 'The numbered clouds are where bounties and enemy ships hide. Roll one die to see which.', 640, 30, GOLD, 40); foot(d, 'HL-SYS-KEY', BLU)
        out.append((', '.join(MAP[k]['n'] for k in g), done(im)))
    return out
def galaxy():                                                                     # 12 x 12 inches on six cards. No card cuts through a system: the last column and row are the key
    I = 300; im = Image.new('RGB', (3600*S, 3600*S), (4, 8, 16)); d = ImageDraw.Draw(im); XY = {}
    for k in MAP:
        c, r = cr(k); s = MAP[k]; col = COL[s['f']]; x, y = c*I, r*I
        try: a = Image.open(SITE + f'galaxy/sky/{k}.webp').convert('RGB').resize(((I-8)*S, (I-8)*S), Image.LANCZOS); im.paste(Image.blend(calm(a, 26), Image.new('RGB', a.size, (6, 11, 23)), .3 if s['r'] == 'capital' or s['f'] == 'Heart' else .68), ((x+4)*S, (y+4)*S))
        except FileNotFoundError: pass
        if s['r'] == 'capital':
            st = next((i for i in s['i'] if i['k'] == 's' and 'home' in i['s']), None) or next((i for i in s['i'] if i['k'] == 's'), None)
            if st and st.get('art'): pic(im, f"galaxy/st/{st['art']}.webp", x+I/2, y+I/2, 200, 200)
        rect(d, x+4, y+4, I-8, I-8, None, col, 10, 5 if s['r'] == 'capital' else 2)
        for i in s['i']: XY[(k, i['n'], i['x'], i['y'])] = (x + 26 + i['x']/10*(I-52), y + 40 + i['y']/10*(I-96))
    P_ = lambda k, i: XY[(k, i['n'], i['x'], i['y'])]
    for k in MAP:
        for i in MAP[k]['i']:
            if i['k'] == 'g' and i['to'] in MAP and k < i['to']:
                b_ = next((j for j in MAP[i['to']]['i'] if j['k'] == 'g' and j['to'] == k), None)
                if not b_: continue
                p, q = P_(k, i), P_(i['to'], b_); w = i.get('w'); n = max(1, int(((p[0]-q[0])**2+(p[1]-q[1])**2)**.5/18))
                for t in range(n):
                    if w or t % 2 == 0: u, v = t/n, (t+(.35 if w else 1))/n; d.line([(p[0]+(q[0]-p[0])*u)*S, (p[1]+(q[1]-p[1])*u)*S, (p[0]+(q[0]-p[0])*v)*S, (p[1]+(q[1]-p[1])*v)*S], fill=(120, 84, 170) if w else GATE, width=(2 if w else 4)*S)
    for k in MAP:
        s = MAP[k]; c, r = cr(k); x, y = c*I, r*I; pos = {(i['x'], i['y']): P_(k, i) for i in s['i'] if i['k'] in 'sgpj'}
        for a, b_, e, f in s['l']:
            p, q = end(pos, a, b_), end(pos, e, f); d.line([p[0]*S, p[1]*S, q[0]*S, q[1]*S], fill=LANE, width=3*S)
        for i in s['i']:
            if i['k'] in 'cj b'.replace(' ', ''): continue
            p = P_(k, i); q, cc = {'u': (13, SUN), 'p': (8, PLA), 's': (7, INK), 'g': (7, PUR if i.get('w') else GATE)}[i['k']]; d.ellipse([(p[0]-q-2)*S, (p[1]-q-2)*S, (p[0]+q+2)*S, (p[1]+q+2)*S], fill=(5, 10, 20)); d.ellipse([(p[0]-q)*S, (p[1]-q)*S, (p[0]+q)*S, (p[1]+q)*S], fill=cc)
        d.rectangle([(x+8)*S, (y+I-46)*S, (x+I-8)*S, (y+I-10)*S], fill=(6, 12, 24)); T(d, x+I/2, y+I-28, s['n'], fit(d, s['n'], I-26, 27), COL[s['f']], 'mm'); T(d, x+16, y+11, s['t'], B(25), INK)
    x = 11*I + 30; T(d, x, 30, 'THE', B(50)); T(d, x, 84, 'GALAXY', B(56)); T(d, x, 152, 'One inch is', M(28), BLU); T(d, x, 188, 'one star system', M(28), BLU); key(d, x+14, 270, 0)
    y = 560; T(d, x, y, 'Who’s there', B(30), GOLD); y += 48
    for f in ('Unity', 'Liberator', 'Elyza', 'Solarion', 'Imperium', 'Orion', 'Covenant', 'Savagers', 'Neutral', 'Enemy', 'Void'): rect(d, x, y, 26, 26, COL[f], None, 5); T(d, x+38, y+13, {'Enemy': 'Hostile', 'Void': 'Empty'}.get(f, f), M(26), INK, 'lm'); y += 42
    y = 1260; T(d, x, y, 'Travel', B(30), GOLD); P(d, x, y+44, 'One jump gate, one jump. A jump ends your turn.', 240, 27, INK, 36); P(d, x, y+240, 'You only know the systems you’ve been to and the ones next to them. Cover the rest.', 240, 27, INK, 36)
    y = 2460; T(d, x, y, 'Picture systems', B(30), GOLD); P(d, x, y+44, 'The ones with a station and a thick frame are capitals.', 240, 27, INK, 36)
    T(d, 30, 3345, 'Put a token on the system you’re in. When you fly into one, pull out its star system card.', M(34), INK); T(d, 30, 3400, 'Red ones are hostile: a patrol finds you on a 1, 2 or 3. In neutral ones pirates find you on a 1.', M(34), (255, 140, 150)); T(d, 30, 3560, 'HL-GAL', M(26), MUT, 'ls'); T(d, 3570, 3510, 'HOMELANCER', B(50), INK, 'rs'); T(d, 3570, 3556, 'homelancergame.com', M(32), BLU, 'rs')
    im = im.resize((3600, 3600), Image.LANCZOS); im.resize((1200, 1200), Image.LANCZOS).save('/tmp/galaxy.png'); return [(f'Galaxy map {n+1} of 6', im.crop((n % 2*1800, n//2*1200, n % 2*1800+1800, n//2*1200+1200))) for n in range(6)]
def make():
    n = sum(len(MAP[k]['l']) for k in MAP); [end({(i['x'], i['y']): 1 for i in MAP[k]['i'] if i['k'] in 'sgpj'}, *e) for k in MAP for l in MAP[k]['l'] for e in (l[:2], l[2:])]; print(n, 'lanes, the furthest end is', round(max(LOOSE), 2), 'from its place,', sum(v > .01 for v in LOOSE), 'ends moved')
    ship('galaxy', 'Galaxy map', 'Six cards that make a 12 x 12 inch map of all 121 star systems, one inch each. No card cuts through a system.', galaxy(), g='Maps')
    ship('systems', 'Star systems', 'All 121 star systems, four to a card, on quarter-inch squares. Bounties and enemy ships hide in the numbered clouds.', systems(), g='Maps')
