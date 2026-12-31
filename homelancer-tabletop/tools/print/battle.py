# The battle rule card and the two status cards. Rules: the owner, Dec 24 to 30, 2026. The dice for the Core cannon are the Mark One, Two and Three ones in play/battle.js
from kit import *
import json
LV = json.load(open(SITE + 'campaign/campaign.json'))['levels']
def rule():
    im, d = new(); title(d, 'SHIP BATTLE', 'Your ship and your mech share one life total. You can transform once a turn.', BLU)
    # your turn
    x, w, y = 44, 500, 176; T(d, x, y, 'YOUR TURN', B(38), GOLD); y += 58
    for i, (h, t) in enumerate((('Repair', 'Use one kit, if you have it.'), ('Choose your shape', 'Ship or mech. One transform a turn, and it uses it up.'), ('Load', 'Say what fires: missiles, disruptor, Super Missile or nuke. Cannons always fire.'), ('Attack', 'Any one ship within 12 squares. Roll it all.'), ('They answer', 'They pick from the chart. If they fire back, you answer once more. That’s the end of it.'), ('Shields up', 'Both get back 5, 6 or 8 shield, by mark.'))):
        k = 46 + height(d, t, w - 78, 27, 34) + 14; rect(d, x, y, w, k); d.ellipse([(x+12)*S, (y+14)*S, (x+54)*S, (y+56)*S], fill=BLU); T(d, x+33, y+35, str(i+1), B(29), (6, 14, 28), 'mm'); T(d, x+68, y+10, h, B(30), INK); P(d, x+68, y+46, t, w-78, 27, (214, 226, 240), 34); y += k + 10
    assert y < 1120, y
    # the choice
    x, w, y = 566, 560, 176; T(d, x, y, 'THE CHOICE', B(38), GOLD); y += 58
    for h, t, p, c, fl in (('MECH: attack', 'Always fires back: 2, 3 or 4d8 by its mark. It can’t boost or maneuver.', 'battle/mech3.webp', RED, 0), ('FLIP TO SHIP: evade', 'Your transform. Now you can boost away or maneuver.', 'battle/unity1.webp', BLU, 0), ('STAY A SHIP: maneuver', 'Keep your transform for later. Maneuver, drop mines, boost.', 'battle/unity3.webp', GRN, 0)):
        k = 278; rect(d, x, y, w, k, line=c); pic(im, p, x + w - 128, y + k/2 + 6, 236, 236); d.rectangle([(x+3)*S, (y+18)*S, (x+10)*S, (y+k-18)*S], fill=c); T(d, x+26, y+18, h, fit(d, h, w-40, 34), c); P(d, x+26, y+70, t, w-290, 29, INK, 38); y += k + 13
    # what stops what
    x, w, y = 1148, 608, 176; T(d, x, y, 'WHAT STOPS WHAT', B(38), GOLD); y += 58
    for a, b_, t, c in (('Missiles', 'Boost', 'You’re gone, and nothing hits. Uses one boost.', BLU), ('Missiles', 'Mines', 'One mine destroys two missiles, or one Super Missile.', PUR), ('Lasers', 'Maneuver', 'Roll 4 or more and every laser misses. Once a turn.', GRN), ('Mines', 'Disruptor', 'It destroys every mine they drop.', ORG), ('Boost', 'Disruptor', 'If they dropped no mine, it knocks out the boost.', ORG), ('Nuke', 'Boost', 'Nothing else. It takes the whole shield, or the ship if the shield’s down.', BLU)):
        k = 58 + height(d, t, w - 40, 27, 34) + 12; rect(d, x, y, w, k); T(d, x+20, y+12, a, B(32), INK); e = x + 20 + wide(d, a, B(32)) + 18; T(d, e, y+18, 'stopped by', M(24), MUT); T(d, x+w-20, y+12, b_, B(32), c, 'ra'); P(d, x+20, y+56, t, w-40, 27, (214, 226, 240), 34); y += k + 10
    T(d, 300, 1142, 'Missiles: 3d6 each, half on a shield, all of it on the hull. Only a ship can boost or maneuver.', M(26), MUT); assert y < 1112, y
    foot(d, 'HL-RUL-07', BLU); return im
def write(d, x, y, w, h=56): rect(d, x, y, w, h, (16, 32, 54), (120, 146, 176), 9, 3)
def tick(d, x, y, n, col, w=44, h=48, gap=8, lab=None, wrap=99):
    for i in range(n):
        a, b_ = x + (i % wrap) * (w + gap), y + (i // wrap) * (h + gap); rect(d, a, b_, w, h, (12, 28, 50), col, 8, 3)
        if lab: T(d, a + w/2, b_ + h/2, lab[i], B(h*.5), INK, 'mm')
def craft():                                                                      # one card for the ship and the mech, because they're one life
    im, d = new(); title(d, 'SHIP AND MECH', 'One life total for both. Write in pencil: this card is your save.', BLU, 66); pic(im, 'battle/unity3.webp', 250, 300, 400, 210); pic(im, 'battle/mech3.webp', 250, 560, 400, 300)
    x, y = 44, 724; T(d, x, y, 'Ship', M(27), BLU); write(d, x, y+34, 412); y += 100; T(d, x, y, 'Mech, from ship level 4', M(27), BLU); write(d, x, y+34, 412); y += 100; T(d, x, y, 'Mech mark', M(27), BLU); tick(d, x, y+34, 3, INK, 64, 48, 8, ['1', '2', '3']); T(d, x+232, y, 'Setup', M(27), BLU)
    for i, n in enumerate(('Fast', 'Even', 'Heavy')): tick(d, x+232+i*62, y+34, 1, INK, 56, 48, 0, [n[0]])
    x, y = 492, 160; c3 = (BLU, GRN, GOLD); T(d, x, y, 'Level', M(27), BLU); T(d, x+1264, y, 'Hull + shield = life', M(25), MUT, 'ra')
    for i, l in enumerate(LV):
        a = x + i*106; c = c3[l['mark']-1]; rect(d, a, y+36, 98, 124, (12, 28, 50), c, 9, 3); T(d, a+49, y+60, str(l['level']), B(34), c, 'mm'); T(d, a+49, y+96, f"{l['hull']}+{l['shield']}", M(24), INK, 'mm'); T(d, a+49, y+134, str(l['hull']+l['shield']), B(34), INK, 'mm')
    y += 178
    for i, n in enumerate(('Mark One: 8 squares, 1 boost', 'Mark Two: 12 squares, 2 boosts', 'Mark Three: 16 squares, 3 boosts')): T(d, x+i*424, y, n, M(24), c3[i])
    y += 46; T(d, x, y, 'Shield left', M(29), BLU); write(d, x, y+38, 400, 84); T(d, x+424, y, 'Hull left', M(29), ORG); write(d, x+424, y+38, 400, 84); T(d, x+848, y, 'Armor, 6 more hull each', M(27), ORG); tick(d, x+848, y+38, 5, ORG, 74, 84, 10)
    y += 142
    for i, n in enumerate(('Left wing', 'Core', 'Right wing')): T(d, x+i*424, y, n + (' weapon' if i != 1 else ' cannon'), M(27), BLU); write(d, x+i*424, y+36, 400, 62)
    T(d, x, y+108, 'At half your hull a wing is gone, at a quarter the other. The mech’s arm goes with it.', M(25), MUT); y += 154
    T(d, x, y, 'Missiles, 30', M(27), BLU); tick(d, x, y+36, 6, (190, 206, 226), 60, 52, 8, ['5']*6); T(d, x+424, y, 'Mines: 10, 12 or 14 by mark', M(27), PUR); tick(d, x+424, y+36, 14, PUR, 50, 52, 9.5); y += 106
    for i, (n, k, c) in enumerate((('Boosts', 3, BLU), ('Repair kits', 3, ORG), ('Shield repairs', 3, BLU), ('Boost batteries', 3, GRN), ('Disruptors', 3, RED))): T(d, x+i*254, y, n, M(27), c); tick(d, x+i*254, y+36, k, c, 66, 52, 8)
    y += 106
    for i, (n, k, c) in enumerate((('Super Missiles', 3, INK), ('Nukes, level 8', 2, GOLD))): T(d, x+i*254, y, n, M(27), c); tick(d, x+i*254, y+36, k, c, 66, 52, 8)
    T(d, x+508, y, 'Abilities: 2, 4 or 6 by mark', M(27), PUR); write(d, x+508, y+36, 756, 52); y += 100; assert y < 1112, y
    foot(d, 'HL-STA-02', BLU); return im
def pilot():
    im, d = new(); title(d, 'PILOT', 'You keep your pilot for good. Ships and mechs can be swapped.', BLU); pic(im, 'tools/bounty/pilot.png', 250, 640, 400, 880); x, w = 500, 1256; y = 168
    T(d, x, y, 'Name', M(29), BLU); write(d, x, y+38, 600, 72); T(d, x+650, y, 'Side', M(29), BLU); write(d, x+650, y+38, 606, 72); y += 134
    T(d, x, y, 'Rank', M(29), BLU)
    for i, r in enumerate('CBAS'): rect(d, x+i*112, y+38, 96, 96, (12, 28, 50), RC[r], 14, 5); T(d, x+i*112+48, y+86, r, B(56), RC[r], 'mm')
    T(d, x+500, y, 'HP: 40, plus 10 for each armor mark after the first', M(27), GRN); tick(d, x+500, y+38, 6, GRN, 116, 96, 12, ['10', '20', '30', '40', '50', '60']); y += 158
    for i, (n, s, l) in enumerate((('Armor', 'Carry in 1, 2 or 3 things', '123'), ('Weapon', 'Laser, Gunnar Rifle, Rail Rifle', '123'), ('Care kits', '10 HP each', None))): T(d, x+i*424, y, n, M(29), BLU); tick(d, x+i*424, y+38, 3, INK, 120, 76, 12, l and list(l)); T(d, x+i*424, y+124, s, M(25), MUT)
    y += 176; T(d, x, y, 'Key cards', M(29), BLU)
    for i, (n, c) in enumerate((('Yellow', (255, 212, 64)), ('Orange', (255, 146, 52)), ('Red', (255, 84, 84)), ('Purple', (190, 120, 255)))): rect(d, x+i*318, y+38, 302, 76, (12, 28, 50), c, 10, 5); T(d, x+i*318+151, y+76, n, B(34), c, 'mm')
    y += 138; T(d, x, y, 'Credits', M(29), BLU); write(d, x, y+38, 600, 72); T(d, x+650, y, 'Your mission', M(29), BLU); write(d, x+650, y+38, 606, 72); y += 134; T(d, x, y, 'In your pack', M(29), BLU); write(d, x, y+38, w, 72); assert y+110 < 1112, y
    foot(d, 'HL-STA-01', BLU); return im
def make():
    ship('battle', 'Battle rules', 'One card with the whole ship battle: your turn, the choice, and what stops what.', [('Ship battle', rule())], g='Rules')
    ship('status', 'Status cards', 'One pilot card and one card for your ship and mech, because they share one life total. Print a set for each player.', [('Pilot', pilot()), ('Ship and mech', craft())], g='Players', per='player')
