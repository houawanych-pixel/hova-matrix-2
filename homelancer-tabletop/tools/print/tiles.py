# The room tiles, the square tiles, and one map card for every ship, facility and station. The layouts come from tileset.py
from kit import *
import json, subprocess
import tileset as TS
CARDS = {c['id']: c for c in json.loads(subprocess.run(['node', '-e', "global.window={};process.stdout.write(JSON.stringify(require(process.argv[1])))", SITE + 'rooms/cards.js'], capture_output=True, text=True, check=True).stdout)}
U = 150                                                                            # half an inch. A square is 75
WALL = (128, 142, 160); EDGE = (150, 214, 255); LC = {'Y': (255, 212, 64), 'O': (255, 146, 52), 'R': (255, 84, 84), 'P': (190, 120, 255)}
def reachable(g, doors):                                                          # can you walk from every door to every other one, and to most of the room?
    H_, W_ = len(g), len(g[0]); st = [c for d in doors for c in d]
    if any(g[y][x] != '.' for x, y in st): return 0
    seen, Q = {st[0]}, [st[0]]
    for x, y in Q:
        for a, b in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if 0 <= a < W_ and 0 <= b < H_ and g[b][a] == '.' and (a, b) not in seen: seen.add((a, b)); Q.append((a, b))
    return len(seen) if all(c in seen for c in st) else 0
DOORS = {'D': [((5, 7), (6, 7))], 'T': [((5, 7), (6, 7)), ((0, 5), (0, 6)), ((11, 5), (11, 6))], 'S': [((0, 5), (0, 6)), ((11, 5), (11, 6))]}
def crop(src, shape, w=12, h=8):                                                   # the best 3 x 2 inch piece of the room's own picture, at true scale, turned or mirrored if that suits the doors
    C = CARDS[src]['cells']; im = Image.open(SITE + f'rooms/{src}.webp').convert('RGB'); k = im.width / len(C[0]); best = None
    for fx in (0, 1):
        for fy in (0, 1):
            G = [r[::-1] if fx else r for r in (C[::-1] if fy else C)]
            for oy in range(len(G)-h+1):
                for ox in range(len(G[0])-w+1):
                    g = [r[ox:ox+w] for r in G[oy:oy+h]]; void = sum(r.count(' ') for r in g)
                    if void > 6 or any(g[y][x] == ' ' for y in range(h) for x in range(w) if min(x, w-1-x) + min(y, h-1-y) > 1): continue
                    n = reachable(g, DOORS[shape])
                    if not n: continue
                    v = sum(r.count('#') for r in g) * 1.4 + n * .25 - void * 3 - abs(ox + w/2 - len(G[0])/2) * .5
                    if best is None or v > best[0]: best = (v, fx, fy, ox, oy, g)
    if not best: return None, None
    _, fx, fy, ox, oy, g = best
    if fx: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if fy: im = im.transpose(Image.FLIP_TOP_BOTTOM)
    return im.crop((int(ox*k), int(oy*k), int((ox+w)*k), int((oy+h)*k))), g
def frame(im, d, x, y, w, h, doors, lock=None, cut=48):                            # walls all the way round, cut corners, and openings for the doors
    P_ = lambda i, c: [((x+a)*S, (y+b)*S) for a, b in ((c, i), (w-c, i), (w-i, c), (w-i, h-c), (w-c, h-i), (c, h-i), (i, h-c), (i, c))]
    m = Image.new('L', (w*S, h*S), 255); ImageDraw.Draw(m).polygon([(a-x*S, b-y*S) for a, b in P_(9, cut)], fill=0); im.paste((9, 14, 24), (x*S, y*S), m)
    d.line(P_(12, cut) + P_(12, cut)[:2], fill=WALL, width=17*S, joint='curve'); d.line(P_(23, cut+4) + P_(23, cut+4)[:2], fill=EDGE, width=3*S, joint='curve')
    for a, b, e in doors:                                                         # a, b: the inch it's in. e: which side
        cx, cy = x + a*300 + 150, y + b*300 + 150; c = LC.get(lock) or (232, 244, 255)
        if e in (0, 2): yy = y if e == 0 else y+h-28; d.rectangle([(cx-75)*S, yy*S, (cx+75)*S, (yy+28)*S], fill=(56, 66, 80)); d.rectangle([(cx-75)*S, (yy+(0 if e == 0 else 19))*S, (cx+75)*S, (yy+(9 if e == 0 else 28))*S], fill=c); [rect(d, cx+s*84-12, yy, 24, 28, (190, 204, 222), None, 5) for s in (-1, 1)]
        else: xx = x if e == 3 else x+w-28; d.rectangle([xx*S, (cy-75)*S, (xx+28)*S, (cy+75)*S], fill=(56, 66, 80)); d.rectangle([(xx+(0 if e == 3 else 19))*S, (cy-75)*S, (xx+(9 if e == 3 else 28))*S, (cy+75)*S], fill=c); [rect(d, xx, cy+s*84-12, 28, 24, (190, 204, 222), None, 5) for s in (-1, 1)]
def grid(im, x, y, w, h, q=75):
    o = Image.new('RGBA', (w*S, h*S), (0, 0, 0, 0)); g = ImageDraw.Draw(o)
    for a in range(q, w, q): g.line([a*S, 0, a*S, h*S], fill=(200, 226, 255, 46), width=2)
    for b in range(q, h, q): g.line([0, b*S, w*S, b*S], fill=(200, 226, 255, 46), width=2)
    im.paste(o, (x*S, y*S), o)
COLS = {'start': GRN, 'goal': PUR, 'loot': GOLD, 'shop': (110, 200, 255), '': INK}
def kind(r): return 'start' if r['i'] < 3 else 'goal' if r['n'] in TS.GOALS else 'loot' if r['n'] in ('Armory', 'Medbay', 'Officers’ Quarters') else 'shop' if r['src'][0] == 'T' else ''
def room(im, d, r, x, y):
    a, g = crop(r['src'], r['shape'])
    if a is None: a, g = crop(r['src'], r['shape'], 10, 7) if False else (None, None)
    assert a is not None, r
    a = a.resize((900*S, 600*S), Image.LANCZOS); a = Image.eval(a, lambda v: min(255, int(v*1.18))); im.paste(a, (x*S, y*S)); grid(im, x, y, 900, 600); frame(im, d, x, y, 900, 600, TS.SHAPE[r['shape']][2]); c = COLS[kind(r)]
    f = B(33); w = wide(d, r['n'], f); rect(d, x+40, y+34, w+92, 50, (6, 12, 24), c, 25, 3); d.ellipse([(x+44)*S, (y+38)*S, (x+86)*S, (y+80)*S], fill=c); T(d, x+65, y+59, str(r['no']), B(28), (6, 12, 24), 'mm'); T(d, x+100, y+59, r['n'], f, INK, 'lm')
FLOOR = {}
def clean(_, __):                                                                  # the empty half of the game's own hall floor, and the same again mirrored
    h = Image.open(SITE + 'rooms/S21.webp').convert('RGB'); k = h.width/8; a = h.crop((int(2*k), int(3.95*k), int(6*k), int(5.95*k))); o = Image.new('RGB', (a.width, a.height*2)); o.paste(a, (0, 0)); o.paste(a.transpose(Image.FLIP_TOP_BOTTOM), (0, a.height)); return o
def square(im, d, what, x, y):                                                     # one inch: a hall, a turn, a T, an end, a door or an elevator
    sh, lock = {'s': ('s', None), 'c': ('c', None), 't': ('t', None), 'end': ('d', None), 'lift': ('d', None)}.get(what, ('s', what))
    if not FLOOR: h = Image.open(SITE + 'rooms/S23.webp').convert('RGB'); k = h.width/8; FLOOR['a'] = Image.eval(clean(h, k).resize((300*S, 300*S), Image.LANCZOS), lambda v: min(255, int(v*1.15)))
    im.paste(FLOOR['a'], (x*S, y*S)); grid(im, x, y, 300, 300); cx, cy = x+150, y+150
    if what == 'lift': rect(d, x+58, y+50, 184, 170, (14, 40, 34), GRN, 16, 6); [d.polygon([((cx-34)*S, (cy+a*14-15)*S), ((cx+34)*S, (cy+a*14-15)*S), (cx*S, (cy+a*50-15)*S)], fill=GRN) for a in (-1, 1)]
    if what == 'end': [(rect(d, x+a, y+b, 58, 58, (120, 84, 34), (214, 160, 70), 8, 4), d.line([(x+a+10)*S, (y+b+29)*S, (x+a+48)*S, (y+b+29)*S], fill=(214, 160, 70), width=4*S)) for a, b in ((62, 58), (124, 52), (180, 64))]
    if lock: d.rectangle([(cx-13)*S, (y+24)*S, (cx+13)*S, (y+276)*S], fill=(20, 26, 38)); d.rectangle([(cx-7)*S, (y+24)*S, (cx+7)*S, (y+276)*S], fill=LC[lock]); rect(d, cx-30, cy-38, 60, 76, (10, 16, 28), LC[lock], 10, 6); d.ellipse([(cx-10)*S, (cy-18)*S, (cx+10)*S, (cy+2)*S], fill=LC[lock]); d.rectangle([(cx-4)*S, (cy-6)*S, (cx+4)*S, (cy+20)*S], fill=LC[lock])
    frame(im, d, x, y, 300, 300, TS.SHAPE[sh][2], None, 40)
SQ = ['lift', 'lift', 'Y', 'O', 'R', 'P'] + ['P']*3 + ['t']*4 + ['end']*5 + ['c']*3 + ['s']*3; SN = {'lift': 'Elevator', 'end': 'End', 't': 'T', 's': 'Hall', 'c': 'Turn'}
def deck():
    out = []; L = TS.ROOMS
    for i in range(0, len(L), 4):
        im = Image.new('RGB', (W*S, H*S), (9, 14, 24)); d = ImageDraw.Draw(im); [room(im, d, r, n % 2*900, n//2*600) for n, r in enumerate(L[i:i+4])]; out.append(('Rooms: ' + ', '.join(dict.fromkeys(r['n'] for r in L[i:i+4])), done(im)))
    im = Image.new('RGB', (W*S, H*S), (9, 14, 24)); d = ImageDraw.Draw(im); [square(im, d, w, n % 6*300, n//6*300) for n, w in enumerate(SQ)]; out.append(('Halls, doors and elevators', done(im))); return out
def how(lay):
    im, d = new(GRN); title(d, 'BUILD THE SHIP', 'One deck of tiles makes every ship, facility and station in the game.', GRN)
    y = 170; x, w = 44, 860
    for i, (h, t) in enumerate((('Cut the tiles', 'Room cards cut into four 3 x 2 inch rooms, the square card into 24 one-inch squares.'), ('Take one map card', 'It shows every floor. The numbers are the rooms.'), ('Start in the hangar', 'Room 1 on floor 1. That’s the green door. You leave the same way.'), ('Lay what you find', 'When you go through a door, lay the piece the map shows there. Turn it so the doors meet.'), ('Doors', 'A colored door needs its key card. A guard on that floor has it: yellow, orange, red, purple.'), ('Next floor', 'Ride the elevator, pick the floor you left up off the table, and lay the new one with the same tiles.'))):
        k = 50 + height(d, t, w-92, 29, 37) + 14; rect(d, x, y, w, k); d.ellipse([(x+14)*S, (y+16)*S, (x+60)*S, (y+62)*S], fill=GRN); T(d, x+37, y+39, str(i+1), B(30), (6, 14, 28), 'mm'); T(d, x+78, y+12, h, B(32), GRN); P(d, x+78, y+52, t, w-92, 29, INK, 37); y += k + 11
    assert y < 1120, y
    x = 936; T(d, x, 168, 'The doors always line up', B(34), GOLD); P(d, x, 214, 'Every door sits in the middle of an inch, so any two pieces fit, however you turn them.', 820, 28, INK, 36)
    q = Image.new('RGB', (1500*S//2, 600*S//2)); big = Image.new('RGB', (1500*S, 900*S), (5, 9, 20)); bd = ImageDraw.Draw(big); room(big, bd, TS.BY['Cargo Hold'], 300, 0); square(big, bd, 'c', 0, 300); square(big, bd, 'Y', 1200, 300); square(big, bd, 't', 600, 600); big = big.resize((800*S, 480*S), Image.LANCZOS); im.paste(big, (x*S, 316*S))
    y = 820; T(d, x, y, 'On a square', B(34), GOLD); P(d, x, y+46, 'Your token’s arrow points at the quarter-inch square you’re in. Walk into one new room a turn. Crates and machines are cover, and you can’t walk through them.', 820, 28, INK, 36)
    foot(d, 'HL-TIL-01', GRN); return im
SC = {'Imperium': RED, 'Unity': BLU, 'Orion': GRN, 'Facility': ORG, 'City': (125, 156, 255), 'Station': GOLD}; NM = {**{r['n']: r for r in TS.ROOMS[3:]}, 'start': TS.ROOMS[0], 'hangar': TS.ROOMS[2]}
HULL = {'mine': 'fc-elhg', 'shaft': 'fc-elcc', 'cold': 'fc-crystal', 'dome': 'fc-dome', 'shaft2': 'fc-unhg', 'relay': 'fc-uncc', 'city': 'fc-capitol', 'liberty-hub': 'st-customs', 'haven-station': 'st-unitytrade', 'liberator-freeport': 'st-libmil', 'senate-station': 'st-senate', 'fleet-hq': 'st-fleethq', 'customs-station': 'st-customs', 'liberator-relay': 'st-libmil', 'ship': 'imperium-capital', 'unity': 'unity-capital', 'orion': 'orion-capital'}
def floor(im, d, f, x, y, w, h, n, col):
    rect(d, x, y, w, h, (9, 19, 36), (40, 66, 98), 14, 3); T(d, x+16, y+10, f'Floor {n}', B(29), INK); top = 50; k = min((w-36)/f['w'], (h-top-16)/f['h'], 74); ox, oy = x + (w-f['w']*k)/2, y + top + (h-top-10-f['h']*k)/2; R_ = lambda a, b, c, e: [(ox+a*k)*S, (oy+b*k)*S, (ox+c*k)*S, (oy+e*k)*S]
    for sh, name, q, a, b, c in f['t']:
        tw, th, Ds = TS.turn(sh, q); big = sh in 'DTS'; r = NM.get(name); kc = COLS[kind(r)] if big else {'lift': GRN}.get(name, (120, 140, 166)); kc = LC[c] if c else kc; g = 1.5/k
        d.rounded_rectangle(R_(a+g, b+g, a+tw-g, b+th-g), 7*S, fill=(20, 42, 70) if big else (14, 28, 48), outline=kc, width=(5 if big else 4)*S)
    for sh, name, q, a, b, c in f['t']:                                            # the openings
        for i, j, e in TS.turn(sh, q)[2]:
            cx, cy = a+i+.5+TS.DIR[e][0]*.5, b+j+.5+TS.DIR[e][1]*.5; u, v = (.23, .09) if e in (0, 2) else (.09, .23); d.rectangle(R_(cx-u, cy-v, cx+u, cy+v), fill=(232, 244, 255))
    for sh, name, q, a, b, c in f['t']:
        tw, th, _ = TS.turn(sh, q); cx, cy = ox+(a+tw/2)*k, oy+(b+th/2)*k
        if sh in 'DTS': r = NM[name]; col_ = COLS[kind(r)]; s = min(30, k*.62); d.ellipse([(cx-s)*S, (cy-s)*S, (cx+s)*S, (cy+s)*S], fill=col_); T(d, cx, cy, str(r['no']), B(s*1.12), (6, 12, 24), 'mm')
        elif name == 'lift': T(d, cx, cy, 'E', B(k*.5), GRN, 'mm')
        elif c: d.ellipse([(cx-k*.17)*S, (cy-k*.17)*S, (cx+k*.17)*S, (cy+k*.17)*S], fill=LC[c])
def site(k, s):
    col = SC[s['s']]; im, d = new(col); F = s['f']; stat = s['s'] == 'Station'; title(d, s['n'].upper(), (f'{len(F)} floor' + ('s' if len(F) > 1 else '')) + ('. Friendly: nobody shoots here.' if stat else '. Lay one floor at a time.'), col, 60)
    side = 372; n = len(F); cols = 1 if n == 1 else 2 if n < 5 else 3; rows = -(-n//cols); gw, gh = (W-88-side-12 - (cols-1)*12)/cols, (956 - (rows-1)*12)/rows
    for i, f in enumerate(F):
        r = i//cols; last = n - r*cols; c_ = min(cols, last); g2 = (W-88-side-12 - (c_-1)*12)/c_; floor(im, d, f, 44 + (i % cols)*(g2+12), 146 + r*(gh+12), g2, gh, i+1, col)
    x = W-44-side; rect(d, x, 146, side, 956, (9, 19, 36), col, 14, 3); hp = HULL.get(k) or k.replace('ship/', 'imperium-').replace('/', '-'); pic(im, f'rooms/hull/{hp}.webp', x+side/2, 252, side-40, 180)
    names = sorted({NM[t[1]]['no']: NM[t[1]] for f in F for t in f['t'] if t[0] in 'DTS'}.items()); y = 352; lh = min(38, (1096-y-140)/len(names))
    for no, r in names: c = COLS[kind(r)]; e = min(15, lh*.46); d.ellipse([(x+31-e)*S, (y+lh/2-e)*S, (x+31+e)*S, (y+lh/2+e)*S], fill=c); T(d, x+31, y+lh/2, str(no), B(e*1.35), (6, 12, 24), 'mm'); T(d, x+58, y+lh/2, r['n'], M(min(27, lh*.78)), INK, 'lm'); y += lh
    y = 1096-132; T(d, x+16, y, 'E  Elevator', M(25), GRN)
    if stat: P(d, x+16, y+36, 'Dock, take missions, fix your ship and buy.', side-30, 24, MUT, 31)
    else: [(d.ellipse([(x+18+i*88)*S, (y+44)*S, (x+44+i*88)*S, (y+70)*S], fill=LC[c]), T(d, x+50+i*88, y+57, t, M(20), INK, 'lm')) for i, (c, t) in enumerate((('Y', 'Yel'), ('O', 'Ora'), ('R', 'Red'), ('P', 'Pur')))]; T(d, x+16, y+86, 'Doors. A guard has the card', M(23), MUT)
    foot(d, 'HL-MAP-' + k.upper().replace('/', '-').replace('SHIP-', 'IMP-'), col); return im
def make():
    lay = TS.build(); need = TS.deck(lay); have = {}
    for r in TS.ROOMS: key = 'hangar-' + r['shape'] if r['i'] < 3 else r['n']; have[key] = have.get(key, 0) + 1
    for q in SQ: key = {'end': 'd', 'lift': 'lift', 's': 's', 'c': 'c', 't': 't'}.get(q, 's' + q); have[key] = have.get(key, 0) + 1
    short_ = {a: (b, have.get(a, 0)) for a, b in need.items() if b > have.get(a, 0)}; assert not short_, short_; print('  the deck can build every floor')
    ship('tiles', 'Room tiles', 'The shared deck. Thirty-two rooms and twenty-four squares build every ship, facility and station, one floor at a time.', [('Build the ship', how(lay))] + deck(), g='Boarding')
    for key, name, about, sides in (('ships', 'Ship maps', 'One card for each ship, with every floor on it. Imperium, Unity and Orion, from frigate to capital ship.', ('Imperium', 'Unity', 'Orion')), ('facilities', 'Facility maps', 'Six facilities and Port Meridian, one card each.', ('Facility', 'City')), ('stations', 'Station maps', 'Seven space stations, one card each.', ('Station',))):
        ship(key, name, about, [(s['n'], site(k, s)) for k, s in lay.items() if s['s'] in sides], g='Boarding')
