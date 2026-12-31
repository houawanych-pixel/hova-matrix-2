# Flying and fighting aboard, plus the cards the game already had: gear, enemies, reputation, markers and the campaign. One of each: roll a die for the damage and write it down, so nobody needs three of the same guard.
from kit import *
import subprocess, glob, tempfile, sys
def pages(f, keep=None):
    t = tempfile.mkdtemp(); subprocess.run(['pdftoppm', '-r', '300', '-png', f if f.startswith('/') else SITE + f'print/{f}.pdf', t + '/p'], check=True); L = [Image.open(p).convert('RGB') for p in sorted(glob.glob(t + '/p*'))]; out, seen = [], []
    for i in L:                                                                    # leave out copies
        k = list(i.resize((60, 40)).getdata()); same = any(sum(abs(a-b) for p, q in zip(k, o) for a, b in zip(p, q)) < 7200 for o in seen)
        if not same: seen.append(k); out.append(i.resize((W, H), Image.LANCZOS) if i.size != (W, H) else i)
    return out
def cols(d, L, y0=172, w=560, gap=16, sz=28):
    for c, col in enumerate(L):
        x, y = 44 + c*(w+gap), y0
        for h, t, k in col: hh = 58 + height(d, t, w-36, sz, sz*1.3) + 12; rect(d, x, y, w, hh); T(d, x+18, y+13, h, B(32), k); P(d, x+18, y+56, t, w-36, sz, INK, sz*1.3); y += hh + 12
        assert y < 1125, (c, y)
def flying():
    im, d = new(); title(d, 'FLYING', 'Take a mission, fly there, win it, come back and get paid.', BLU)
    cols(d, [[('Your turn', 'Fly, then do one thing: a mission, a fight, or dock.', GOLD), ('How far', 'Mark One 8 squares, Mark Two 12, Mark Three 16.', BLU), ('Trade lanes', 'Three squares count as one, and nobody bothers you.', BLU), ('Clouds and rocks', 'Every square counts double. Before you go in, roll on the Travel card. Or go around.', BLU), ('Jump gates', 'Fly onto one and you’re in the next star system. That ends your turn.', BLU)],
      [('Who finds you', 'Roll one die in every new system. Hostile space: a patrol on 1, 2 or 3. Neutral space: pirates on a 1. Friendly space: nobody.', RED), ('Get away', 'Use a boost. Or run, and take one last shot from their core cannon.', RED), ('You blow up', 'You lose the mission. Start again at the last station you docked at, with half your life.', RED), ('Mining', 'In an asteroid belt, roll once a turn. 1 is pirates, a 6 is 1,000 credits, anything else is the die times 100.', ORG)],
      [('Dock', 'At your own side, its friends, and neutral stations. Your boosts fill up.', GRN), ('Repairs', '50 credits for each point of life. A repair kit gives 20 anywhere.', GRN), ('Reputation', 'A finished mission is 1 up with who hired you, and 1 down with who you hit. At minus 3 they won’t let you dock.', GRN), ('Who sells to you', 'Reputation 1 for Mark One, 4 for Mark Two, 8 for Mark Three.', GRN)]]); foot(d, 'HL-RUL-01', BLU); return im
def aboard():
    im, d = new(RED); title(d, 'FIGHTING ABOARD', 'Ships and facilities, room by room.', RED)
    cols(d, [[('Your turn', 'Walk through any rooms you know, then into one new room. Lay its tile.', GOLD), ('Guards', 'Draw an enemy card of the right rank. C on the first floors, then B, then A. The boss is S.', RED), ('Sneak', 'Guards in a hall: a 4 or more gets you past.', PUR), ('Back out', 'Free, but they heal. A boss takes 2 lives.', PUR)],
      [('Fire', 'Roll the die, times ten. Match their life and they’re down. If not, they hit you for 1 life, and you fire again. The damage stays.', RED), ('Better guns', 'Gunnar Rifle, 10 more. Rail Rifle, 20 more. Lasers never run out.', BLU), ('Your mech', 'Against a mech you’re in yours: the die times 30. What it takes comes off your ship and mech life.', BLU), ('Rockets and grenades', '50 and 30. They always hit, and nothing hits you back.', ORG)],
      [('Your life', '4 lives, 10 HP each. Better armor adds one. A care kit gives one back.', GRN), ('Key cards', 'Yellow, orange, red, purple. One guard on each floor has it.', GOLD), ('Your ship', 'Go back to the green door to heal and restock. It takes your turn.', GRN), ('Out', 'Do the job and get back to the green door. Die, and there’s no pay.', GRN)]]); foot(d, 'HL-RUL-02', RED); return im
def search():
    im, d = new(GRN); title(d, 'SEARCHING', 'Once in every room, never in a hall. Roll one die: a 1 is an alarm, and 2, 3 and 4 find nothing.', GRN); y = 170
    for rooms, five, six_, c in (('Mech Bay, Weapon Control, Vehicle Bay, Machine Shop', 'Stun Grenade', 'Rocket', ORG), ('Cargo Hold, Hangar', 'Stun Grenade', 'Care Kit', BLU), ('Barracks, Lounge', '500 Credits', 'Stun Grenade', GOLD), ('Mess Hall, Galley', 'Nothing', 'Care Kit', GRN), ('Engineering, Power Plant, Coolant Plant, Bio Lab', 'Nothing', '500 Credits', PUR)):
        rect(d, 44, y, 1712, 106); d.rectangle([44*S, (y+12)*S, 52*S, (y+94)*S], fill=c); P(d, 74, y+18 if wide(d, rooms, M(31)) > 830 else y+34, rooms, 830, 31, INK, 38); die(d, 960, y+26, 5, 54, MUT); T(d, 1030, y+53, five, B(32), INK, 'lm'); die(d, 1360, y+26, 6, 54, c); T(d, 1430, y+53, six_, B(32), c, 'lm'); y += 118
    for i, (h, t) in enumerate((('Medbay', 'Heals you up to 75%, one time only. Save it for when you’re hurt.'), ('Armory', 'The Rocket Launcher and two rockets.'), ('Officers’ Quarters', 'The safe. It opens with the triangle and the circle piece.'), ('An alarm', 'One more guard comes in. Fight, or back out.'))): x = 44 + i*431; rect(d, x, y+8, 419, 250); T(d, x+18, y+26, h, B(32), GOLD); P(d, x+18, y+76, t, 385, 29, INK, 38)
    foot(d, 'HL-RUL-06', GRN); return im
def campaign():                                                                   # the campaign page draws its own cards. Print them with a browser, if there is one
    try:
        from playwright.sync_api import sync_playwright
        import http.server, threading, functools
        h = http.server.ThreadingHTTPServer(('127.0.0.1', 0), type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: None, '__init__': lambda s, *a, **k: http.server.SimpleHTTPRequestHandler.__init__(s, *a, directory=SITE + '..', **k)})); threading.Thread(target=h.serve_forever, daemon=True).start()
        with sync_playwright() as p: b = p.chromium.launch(); g = b.new_page(); g.goto(f'http://127.0.0.1:{h.server_port}/homelancer-tabletop/campaign/'); g.wait_for_timeout(2500); g.evaluate('document.fonts.ready'); N = g.evaluate("[...document.querySelectorAll('#cards .c')].map(c=>c.querySelector('b').textContent)"); g.pdf(path='/tmp/_camp.pdf', prefer_css_page_size=True, print_background=True); b.close()
    except Exception as e: print('  the campaign cards were left as they are:', str(e)[:120]); return None, None
    t = tempfile.mkdtemp(); subprocess.run(['pdftoppm', '-r', '300', '-png', '/tmp/_camp.pdf', t + '/p'], check=True); L = [Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS) for p in sorted(glob.glob(t + '/p*'))]; assert len(L) == len(N), (len(L), len(N)); return N, L
def make():
    X = pages('boarding-extras'); U = pages('crew-unity'); O = pages('crew-orion'); print('  one of each:', len(X), len(U), len(O)); t = pages('bounty-hunt')[5]
    ship('flying', 'Flying', 'How to fly, who finds you on the way, and what clouds and asteroids do.', [('Flying', flying()), ('Travel', t)], g='Rules')
    G = ['Laser', 'Gunnar Rifle', 'Rocket Launcher', 'Stealth Gear', 'Care Kit', 'Stun Grenade', 'Rocket', 'Triangle Piece', 'Circle Piece', '500 Credits', 'Rail Rifle', 'Breaching Charge', 'Shield Belt']; E = ['Sergeant', 'Officer', 'Zealot', 'Warlord', 'Imperium Mech 1', 'Imperium Mech 2', 'Imperium Mech 3', 'Captain', 'High Lord', 'Lord Kraeg', 'Vexa Drak', 'Garrik Rend', 'Nyx Dar’Kesh', 'Bio Weapon', 'Bio Weapon, second form', 'Bio Weapon, third form']; assert len(X) == 2 + len(G) + len(E), len(X)
    UN = ['Alliance Trooper', 'Mira Dane', 'Rowan Hale', 'Unity Elite Guard', 'Selene Ward', 'Unity Mech 1', 'Unity Mech 2', 'Unity Mech 3', 'Commander Elara Voss']; ON = ['Orion Survey Trooper', 'Ryan Solace', 'Syra N’Tel', 'Orion Vanguard', 'Korvax', 'Orion Mech 1', 'Orion Mech 2', 'Orion Mech 3', 'Admiral Caleb Rynn']; assert len(U) == 9 and len(O) == 9, (len(U), len(O))
    ship('gear', 'Boarding rules and gear', 'How to fight and search aboard, and everything you can find. One card of each.', [('Fighting aboard', aboard()), ('Searching', search())] + list(zip(G, X[2:15])), g='Boarding')
    ship('enemies', 'Enemies', 'Who’s waiting inside: the Imperium, Unity, Orion and the Bio Weapon. One card of each.', list(zip(E, X[15:])) + list(zip(UN, U)) + list(zip(ON, O)), g='Boarding')
    R = pages('reputation-cards'); ship('reputation', 'Reputation', 'One for each main faction. Mark your place with a token.', list(zip(['Unity', 'Imperium', 'Liberator', 'Savagers', 'Elyza', 'Covenant', 'Solarion', 'Orion'], R)), g='Players')
    ship('markers', 'Markers', 'One-inch markers for all 24 characters and the capital ship. Cut them out.', list(zip(['Markers, one', 'Markers, two'], pages('tokens'))), g='Players')
    N, L = campaign()
    if L: ship('campaign', 'Campaign cards', 'Ship levels, what to do next, the special missions, the eight faction shops, and every ability and artifact.', list(zip(N, L)), g='Campaign'); L[0].save(SITE + 'print/campaign-cards.pdf', save_all=True, append_images=L[1:], resolution=300, quality=86)
