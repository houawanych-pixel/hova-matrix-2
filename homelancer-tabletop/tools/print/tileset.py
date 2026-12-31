# The shared room tiles, and how every ship, facility and station is laid out with them (owner, Dec 30, 2026).
# Rooms are 3 x 2 inches, four to a card. Halls, turns, doors and elevators are 1 x 1. Main rooms have one door (a dead end) or three (a T). Only the hangar can also be straight.
# Every door sits in the middle of an inch: at the middle of the long side, and three quarters down the short sides. So any two pieces line up on a one-inch grid, however you turn them.
import json, random, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.dirname(os.path.dirname(HERE)) + '/'
R = [('Hangar', 'S01', 'D'), ('Hangar', 'S04', 'S'), ('Hangar', 'S04', 'T'),       # number 1, three ways
     ('Cargo Hold', 'S05', 'T'), ('Engineering', 'S07', 'T'), ('Mech Bay', 'S03', 'T'), ('Mess Hall', 'S02', 'T'), ('Barracks', 'S09', 'T'), ('Weapon Control', 'S11', 'T'), ('Vehicle Bay', 'S08', 'T'), ('Power Plant', 'F07', 'T'), ('Machine Shop', 'F05', 'T'),
     ('Medbay', 'S10', 'D'), ('Armory', 'S15', 'D'), ('Officers’ Quarters', 'S16', 'D'), ('Galley', 'S13', 'D'), ('Coolant Plant', 'S14', 'D'), ('Bio Lab', 'S30', 'D'),
     ('Detention Cells', 'S18', 'D'), ('Reactor Core', 'S19', 'D'), ('Command Center', 'S20', 'D'), ('Bridge', 'S17', 'D'),
     ('Mission Center', 'T02', 'T'), ('Shipyard', 'T05', 'T'), ('Mech Dealer', 'T06', 'T'), ('Lounge', 'T08', 'T'), ('Market', 'T09', 'T'), ('Supplies', 'T03', 'D'), ('Weapons', 'T04', 'D'), ('Security', 'T10', 'D'), ('Customs', 'T11', 'D'), ('Cavern', 'F20', 'D')]
ROOMS = [{'i': i, 'n': n, 'src': s, 'shape': sh, 'no': max(1, i - 1)} for i, (n, s, sh) in enumerate(R)]; BY = {r['n']: r for r in ROOMS[3:]}
SHIP = {'02': 'Mess Hall', '03': 'Mech Bay', '04': 'Vehicle Bay', '05': 'Cargo Hold', '06': 'Mech Bay', '07': 'Engineering', '08': 'Vehicle Bay', '09': 'Barracks', '10': 'Medbay', '11': 'Weapon Control', '13': 'Galley', '14': 'Coolant Plant', '15': 'Armory', '16': 'Officers’ Quarters', '17': 'Bridge', '18': 'Detention Cells', '19': 'Reactor Core', '20': 'Command Center', '30': 'Bio Lab'}
BASE = {**SHIP, '02': 'Mess Hall', '03': 'Cargo Hold', '04': 'Vehicle Bay', '05': 'Machine Shop', '07': 'Power Plant', '08': 'Mess Hall', '09': 'Weapon Control', '11': 'Barracks', '13': 'Galley', '14': 'Lounge', '20': 'Cavern', '06': 'Engineering'}
STAT = {'02': 'Mission Center', '03': 'Supplies', '04': 'Weapons', '05': 'Shipyard', '06': 'Mech Dealer', '07': 'Medbay', '08': 'Lounge', '09': 'Market', '10': 'Security', '11': 'Customs', '12': 'Vehicle Bay'}
GOALS = ('Detention Cells', 'Reactor Core', 'Command Center', 'Bridge', 'Cavern'); LOCK = 'YORP'
SITES = [(k, n, s) for k, n, s in [('ship/frigate', 'Imperium Frigate', 'Imperium'), ('ship/destroyer', 'Imperium Destroyer', 'Imperium'), ('ship/cruiser', 'Imperium Cruiser', 'Imperium'), ('ship', 'Imperium Capital Ship', 'Imperium'), ('ship/carrier', 'Imperium Carrier', 'Imperium'),
  ('unity/frigate', 'Unity Frigate', 'Unity'), ('unity/destroyer', 'Unity Destroyer', 'Unity'), ('unity/cruiser', 'Unity Cruiser', 'Unity'), ('unity', 'Unity Capital Ship', 'Unity'), ('unity/carrier', 'Unity Carrier', 'Unity'),
  ('orion/frigate', 'Orion Frigate', 'Orion'), ('orion/destroyer', 'Orion Destroyer', 'Orion'), ('orion/cruiser', 'Orion Cruiser', 'Orion'), ('orion', 'Orion Capital Ship', 'Orion'), ('orion/carrier', 'Orion Carrier', 'Orion'),
  ('mine', 'Old Mine', 'Facility'), ('shaft', 'Foundry Shaft A', 'Facility'), ('shaft2', 'Foundry Shaft B', 'Facility'), ('cold', 'Cold Store', 'Facility'), ('dome', 'Research Dome', 'Facility'), ('relay', 'Relay Bunker', 'Facility'), ('city', 'Port Meridian', 'City'),
  ('liberty-hub', 'Liberty Hub', 'Station'), ('haven-station', 'Haven Station', 'Station'), ('liberator-freeport', 'Liberator Freeport', 'Station'), ('senate-station', 'Senate Station', 'Station'), ('fleet-hq', 'Fleet Headquarters', 'Station'), ('customs-station', 'Customs Station', 'Station'), ('liberator-relay', 'Liberator Relay', 'Station')]]
DIR = [(0, -1), (1, 0), (0, 1), (-1, 0)]                                           # N E S W
SHAPE = {'D': (3, 2, [(1, 1, 2)]), 'T': (3, 2, [(0, 1, 3), (2, 1, 1), (1, 1, 2)]), 'S': (3, 2, [(0, 1, 3), (2, 1, 1)]), 'd': (1, 1, [(0, 0, 2)]), 's': (1, 1, [(0, 0, 3), (0, 0, 1)]), 'c': (1, 1, [(0, 0, 2), (0, 0, 1)]), 't': (1, 1, [(0, 0, 3), (0, 0, 1), (0, 0, 2)])}
def turn(sh, q):                                                                   # a shape turned q quarter turns: its size and its doors
    w, h, D = SHAPE[sh]
    for _ in range(q): D = [(h-1-y, x, (d+1) % 4) for x, y, d in D]; w, h = h, w
    return w, h, D
def rooms_of(maps, k):                                                             # the floors, with the rooms the ship already has
    P = maps[k]; P = P['p'] if isinstance(P, dict) else P; F = {}
    for p in P: F.setdefault(p[4] if len(p) > 4 else 0, []).append(p[0].split('#')[0])
    base = k in ('mine', 'shaft', 'shaft2', 'cold', 'dome', 'relay', 'city'); stat = '-' in k; out = []
    for f in sorted(F):
        L = []
        for c in F[f]:
            pre, c2 = (c[0], c[1:]) if c[0] in 'TF' else ('', c); n = (STAT if pre == 'T' or stat and pre != 'F' else BASE if base or pre == 'F' else SHIP).get(c2)
            if n and n not in L: L.append(n)
        out.append(L)
    return out
def split(F, cap):                                                                 # a floor on the table: at most `cap` rooms, so one deck of tiles is enough. A bigger floor becomes two
    out = []
    for L in F:
        if len(L) <= cap: out.append(L); continue
        n = -(-len(L)//cap); T = [r for r in L if BY[r]['shape'] == 'T']; D = [r for r in L if BY[r]['shape'] != 'T']; G = [[] for _ in range(n)]
        for i, r in enumerate(T): G[i % n].append(r)
        for i, r in enumerate(D): G[(n-1-i) % n if r in GOALS else i % n].append(r)
        out += G
    return out
def plan(rnd, first, last, L, lock, start, tries=700):
    T = [r for r in L if BY[r]['shape'] == 'T']; D = [r for r in L if BY[r]['shape'] == 'D']; need = [('T', r, None) for r in T] + [('D', r, lock if last and r in GOALS else None) for r in D] + ([] if last else [('d', 'lift', lock)])
    if start == 'capital' and first: need.append(('T', 'hangar', None))
    leaves = 1 + sum(1 for n in need if n[0] in 'Dd'); tees = sum(1 for n in need if n[0] == 'T'); two = start == 'straight' and first
    if two: leaves += 0
    want = tees + 2 - leaves + (1 if two else 0); need += [('t', 'hall', None)] * max(0, -want) + [('d', 'end', None)] * max(0, want); best = None
    for t in range(tries):
        occ, tiles, left = set(), [], need[:]; rnd.shuffle(left); left.sort(key=lambda n: (n[0] in 'Dd') + rnd.random()*1.1)
        def put(sh, name, door=None, col=None):                                    # lay a piece on an open door (or as the first one)
            opts = []
            for q in range(4):
                w, h, Ds = turn(sh, q)
                for x, y, d in (Ds if door else [(0, 0, 0)]):
                    if door:
                        if (d + 2) % 4 != door[2]: continue
                        ox, oy = door[0] + DIR[door[2]][0] - x, door[1] + DIR[door[2]][1] - y
                    else: ox = oy = 0
                    cells = {(ox+a, oy+b) for a in range(w) for b in range(h)}
                    if cells & occ: continue
                    rest = [(ox+a, oy+b, e) for a, b, e in Ds if not (door and (a, b, e) == (x, y, d))]
                    if any((a+DIR[e][0], b+DIR[e][1]) in occ or (a+DIR[e][0], b+DIR[e][1]) in cells for a, b, e in rest): continue
                    if any((a+DIR[e][0], b+DIR[e][1]) in cells for a, b, e in open_ if (a, b, e) != door): continue
                    if door or q == 0: opts.append((cells, rest, (sh, name, q, ox, oy, col)))
            if not opts: return False
            c, rest, tile = rnd.choice(opts); occ.update(c); tiles.append(tile)
            if door: open_.remove(door)
            open_.extend(rest); return True
        open_ = []; put('S' if two else 'D' if first else 'd', 'start' if first else 'lift', None); fail = 0; links = 0
        while left and fail < 14:
            i = next((i for i, n in enumerate(left) if len(open_) > 1 or n[0] in 'Tt' or len(left) == 1), 0); sh, name, col = left[i]; o = rnd.choice(open_)
            if col:                                                                # a locked door first, then what it guards
                w = {(o[0]+DIR[o[2]][0]*a, o[1]+DIR[o[2]][1]*a) for a in (1, 2)}
                if w & occ or not put('s', 'door', o, col): fail += 1; continue
                o2 = open_[-1]
                if not put(sh, name, o2, None): fail = 99; break
            elif not put(sh, name, o, None):
                fail += 1
                if fail > 5 and links < 5 and put(rnd.choice('sc'), 'hall', o): links += 1
                continue
            left.pop(i); fail = 0
        if left or open_: continue
        X = [c[0] for c in occ]; Y = [c[1] for c in occ]; w, h = max(X)-min(X)+1, max(Y)-min(Y)+1; sq = sum(1 for t in tiles if t[0] in 'sct' and t[1] == 'hall'); score = w*h + sq*4 + max(w*.8, h)*2 + (30 if h > 9 or w > 12 else 0)
        if best is None or score < best[0]: best = (score, w, h, [(a, b, q, x-min(X), y-min(Y), c) for a, b, q, x, y, c in tiles])
    return best
def check(w, h, tiles):                                                            # walk it: every piece reached, every door meets a door
    D, own = {}, {}
    for n, (sh, name, q, x, y, c) in enumerate(tiles):
        a, b, Ds = turn(sh, q)
        for i in range(a):
            for j in range(b): assert (x+i, y+j) not in own, 'overlap'; own[(x+i, y+j)] = n
        for i, j, d in Ds: D[(x+i, y+j, d)] = n
    link = {n: set() for n in range(len(tiles))}
    for (x, y, d), n in D.items(): m = D.get((x+DIR[d][0], y+DIR[d][1], (d+2) % 4)); assert m is not None, 'a door to nowhere'; link[n].add(m)
    seen, Q = {0}, [0]
    for n in Q: [(seen.add(m), Q.append(m)) for m in link[n] if m not in seen]
    assert len(seen) == len(tiles), 'cut off'; return True
def build():
    import subprocess
    maps = json.loads(subprocess.run(['node', '-e', "global.window={};process.stdout.write(JSON.stringify(require(process.argv[1])))", SITE + 'rooms/maps.js'], capture_output=True, text=True, check=True).stdout); out = {}
    for k, name, side in SITES:
        rnd = random.Random(k); stat = side == 'Station'; F = split(rooms_of(maps, k), 7); start = 'capital' if k in ('ship', 'unity', 'orion', 'ship/carrier', 'unity/carrier', 'orion/carrier', 'city') else 'straight' if k.endswith('cruiser') or stat else 'dead'; fl = []
        for i, L in enumerate(F):
            last = i == len(F)-1; b = plan(rnd, i == 0, last, L, None if stat else LOCK[min(3, i if not last else 3)], start)
            assert b, (k, i, L); check(*b[1:]); fl.append({'w': b[1], 'h': b[2], 't': b[3]})
        out[k] = {'n': name, 's': side, 'f': fl}
    json.dump(out, open(HERE + '/layouts.json', 'w'), ensure_ascii=False, separators=(',', ':')); return out
def deck(lay):                                                                     # the most of each piece any one floor needs
    m = {}
    for k in lay:
        for f in lay[k]['f']:
            c = {}
            for sh, n, q, x, y, col in f['t']:
                key = n if sh in 'DTS' and n not in ('start', 'hangar') else 'hangar-' + sh if sh in 'DTS' else sh + (col or '') if n != 'lift' else 'lift'; c[key] = c.get(key, 0) + 1
            for a in c: m[a] = max(m.get(a, 0), c[a])
    return m
if __name__ == '__main__':
    lay = build()
    for k in lay: print(k, [(f['w'], f['h'], len(f['t']), sum(1 for t in f['t'] if t[1] == 'hall')) for f in lay[k]['f']])
    print(deck(lay))
