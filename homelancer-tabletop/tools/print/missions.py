# Mission rule cards. No names on them, so any character slots in (owner, Dec 30, 2026). Payouts are his own mission board's
from kit import *
ESC = (('1', 'Escort supplies', 1, '700'), ('2', 'Escort valuables', 2, '4,000'), ('3', 'Escort military cargo', 3, '10,000'), ('4', 'Intercept supplies', 1, '1,000'), ('5', 'Intercept valuables', 2, '5,000'), ('6', 'Intercept military cargo', 3, '12,000'))
BOU = tuple((str(i+1), 'Capture the target', t, p) for i, (t, p) in enumerate(((1, '2,000'), (1, '4,000'), (2, '8,000'), (2, '15,000'), (3, '25,000'), (3, '50,000'))))
BRD = (('1', 'Save the hostage', 1, '15,000'), ('2', 'Save the hostage', 2, '25,000'), ('3', 'Blow up the generator', 2, '35,000'), ('4', 'Blow up the ship', 3, '60,000'), ('5', 'Capture the target', 2, '50,000'), ('6', 'Capture the target', 3, '100,000'))
TC = {1: GRN, 2: GOLD, 3: RED}
def table(d, x, y, w, L, col, rh=66, fs=30, spot=None, bw=92, pw=170):
    for i, (n, t, k, p) in enumerate(L):
        rect(d, x, y+i*rh, w, rh-6, BOX if i % 2 == 0 else (11, 25, 45), None, 10); die(d, x+10, y+i*rh+(rh-6-46)/2, int(n), 46, col); T(d, x+72, y+i*rh+(rh-6)/2, t, fit(d, t, w-84-bw-pw-(spot and 120 or 0), fs), INK, 'lm')
        if spot: T(d, x+w-bw-pw-10, y+i*rh+(rh-6)/2, spot[i], M(fs-4), MUT, 'rm')
        rect(d, x+w-bw-pw, y+i*rh+9, bw, rh-24, (10, 20, 36), TC[k], 8, 2); T(d, x+w-pw-bw/2, y+i*rh+(rh-6)/2, 'T' + str(k), B(fs-3), TC[k], 'mm'); T(d, x+w-14, y+i*rh+(rh-6)/2, p, B(fs), GOLD, 'rm')
    return y + len(L)*rh
def board():                                                                      # all three tables on one front
    im, d = new(GOLD); title(d, 'MISSION BOARD', 'Dock at your side’s station, pick a board, and roll one die. T is the threat. Pay is in credits.', GOLD, 66); cw = 560
    for i, (n, c, L) in enumerate((('ESCORT / INTERCEPT', BLU, ESC), ('BOUNTY', GOLD, BOU), ('BOARDING', RED, BRD))):
        x = 44 + i*(cw+16); rect(d, x, 156, cw, 842, (9, 20, 38), c, 18, 4); a = ART[i]; cover(im, a, x+14, 170, cw-28, 238, 12, dim=.05, top=(.5, .12, .05)[i]); d.rectangle([(x+14)*S, 352*S, (x+cw-14)*S, 408*S], fill=(6, 14, 28)); T(d, x+cw/2, 380, n, fit(d, n, cw-60, 40), c, 'mm'); y = table(d, x+14, 422, cw-28, L, c, 66, 27, None, 54, 126)
        P(d, x+22, y+14, ('1 to 3 is an escort, 4 to 6 an intercept.' , 'Roll again for the nebula cloud they hide in.', 'Roll again for the cloud their ship is in.')[i], cw-44, 27, INK, 35); P(d, x+22, y+90, ('Take it from A, where you got the job, to B.', 'Every star system has its clouds numbered.', 'Threat picks the ship: small, big or capital.')[i], cw-44, 27, MUT, 35)
    rect(d, 44, 1012, 1390, 116); T(d, 64, 1022, 'To win it', B(28), GOLD); T(d, 64, 1058, 'Fight a ship battle, or make one roll: threat at your mark 4 or more, one above 5 or more, two above only a 6.', M(25), INK); T(d, 64, 1090, 'Miss, and you lose 20 life. Then bring it back to any station of the side that hired you to get paid.', M(25), INK)
    foot(d, 'HL-MIS-01', GOLD); return im
def steps(d, x, y, w, L, col, sz=29):
    for i, (h, t) in enumerate(L):
        k = 50 + height(d, t, w-92, sz, sz*1.28) + 14; rect(d, x, y, w, k); d.ellipse([(x+14)*S, (y+16)*S, (x+60)*S, (y+62)*S], fill=col); T(d, x+37, y+39, str(i+1), B(30), (6, 14, 28), 'mm'); T(d, x+78, y+12, h, B(32), col); P(d, x+78, y+52, t, w-92, sz, INK, sz*1.28); y += k + 10
    return y
def head(im, d, t, sub, col, art, dim=.1, top=.5): cover(im, art, 44, 164, 720, 520, 16, dim=dim, top=top); title(d, t, sub, col)
def lane():
    im, d = new(); head(im, d, 'ESCORT AND INTERCEPT', 'One die does it all: the job, the threat, and where they meet you.', BLU, ART[0]); y = 702; rect(d, 44, y, 720, 404, line=BLU); T(d, 64, y+14, 'Where on the trade lane', B(32), BLU); ly = y+150; d.line([110*S, ly*S, 700*S, ly*S], fill=BLU, width=8*S)
    for n, a, s in (('A', 110, 'Your station'), ('B', 700, 'Where it’s going')): d.ellipse([(a-34)*S, (ly-34)*S, (a+34)*S, (ly+34)*S], fill=BLU); T(d, a, ly, n, B(40), (6, 14, 28), 'mm'); T(d, a-34 if n == 'A' else a+34, ly+44, s, M(25), INK, 'la' if n == 'A' else 'ra')
    for f, p in ((.25, (1, 4)), (.5, (2, 5)), (.75, (3, 6))): a = 110+590*f; d.ellipse([(a-12)*S, (ly-12)*S, (a+12)*S, (ly+12)*S], fill=GOLD); die(d, a-50, ly-84, p[0], 46); die(d, a+4, ly-84, p[1], 46)
    y2 = P(d, 64, ly+92, 'A is where you took the job. B is the nearest friendly station or planet at the other end of a trade lane.', 680, 28, INK, 37); P(d, 64, y2+8, 'Put a token on that spot. That’s where the fight is.', 680, 28, GOLD, 37)
    x, w = 786, 970; T(d, x, 164, 'Roll', B(34), BLU); y = table(d, x, 210, w, ESC, BLU, 62, 30, ['a quarter of the way', 'halfway', 'three quarters'] * 2)
    y += 12; hw = (w-14)/2
    for i, (h, t, c) in enumerate((('1, 2, 3: escort', 'Fly beside the cargo ship from A to B. Raiders hit you on the spot. Beat them, and get it to B. If you blow up, it’s lost.', BLU), ('4, 5, 6: intercept', 'It’s a rival’s cargo. Catch it on the spot, beat its guards, and take the cargo home to A.', RED))): rect(d, x+i*(hw+14), y, hw, 268, line=c); T(d, x+i*(hw+14)+20, y+16, h, B(33), c); P(d, x+i*(hw+14)+20, y+64, t, hw-40, 28, INK, 37)
    y += 282; rect(d, x, y, w, 176); T(d, x+20, y+14, 'Threat', B(32), GOLD)
    for i, t in enumerate(('T1: a Mark One ship', 'T2: a Mark Two ship', 'T3: a Mark Three ship')): T(d, x+20+i*318, y+58, t, M(27), TC[i+1])
    P(d, x+20, y+98, 'An intercept is harder: that ship fires first. The side you hit likes you 1 less, and the side that hired you 1 more.', w-40, 27, INK, 34); assert y+176 < 1112, y
    foot(d, 'HL-MIS-02', BLU); return im
def bounty():
    im, d = new(GOLD); head(im, d, 'BOUNTY', 'Any character can be the target. Draw a character card, or pick one.', GOLD, ART[1]); T(d, 44, 702, 'Roll for the bounty', B(34), GOLD); table(d, 44, 746, 720, BOU, GOLD, 60, 29)
    y = steps(d, 786, 164, 970, (('Roll for the bounty', 'It gives you the threat and the pay. Put the target’s character card beside this one.'), ('Roll for the cloud', 'Every star system map has its nebula clouds numbered 1 to 6. The target hides in that one.'), ('Fly there', 'Go through the first cloud on your way and you may meet pirates. Around it takes longer.'), ('Beat their wing', 'One ship battle at one threat lower. At T1 there’s no wing, so go straight on.'), ('Catch the target', 'They fight at the threat you rolled. At T2 and T3 they fly their mech too. Win, and they’re your prisoner.'), ('Bring them in', 'At T2 and T3 their crew attacks once on the way back, one threat lower. Get to any station of your side and get paid.')), GOLD, 28); rect(d, 786, y, 970, 1108-y, line=GOLD); P(d, 806, y+14, 'They got away? Roll a new cloud. They’re still hurt.', 930, 28, INK, 36); assert y < 1050, y
    foot(d, 'HL-MIS-03', GOLD); return im
def boarding():
    im, d = new(RED); head(im, d, 'BOARDING', 'Get in, do the job, and get back to the green door.', RED, ART[2]); T(d, 44, 702, 'Roll for the objective', B(34), RED); table(d, 44, 746, 720, BRD, RED, 60, 29)
    x, w = 786, 970; y = steps(d, x, 164, w, (('Roll for the objective, then the cloud', 'The ship waits in that numbered nebula cloud. For a facility, use the planet’s map.'), ('Get through its shield', 'T1 and T2: win one ship battle. T3, a capital ship: it takes a nuke, or the Cloak.'), ('Lay the ship card', 'Start in the hangar, the green door. Lay room tiles as you reach them, floor by floor.'), ('Find the key cards', 'Guards carry them. Yellow, orange, red, then purple.')), RED, 28)
    T(d, x, y+4, 'Threat', B(32), GOLD); y += 48
    for i, (a, b_, c) in enumerate((('T1: frigate', 'Stops at the orange door. C rank guards.'), ('T2: destroyer or cruiser', 'Stops at the red door. B and C rank.'), ('T3: capital ship', 'Goes to the purple door. A rank, and a boss.')) and ((('T1: frigate'), 'To the orange door. C rank guards.', GRN), ('T2: destroyer, cruiser', 'To the red door. B and C rank guards.', GOLD), ('T3: capital ship', 'To the purple door. A rank guards, and a boss.', RED))): rect(d, x+i*327, y, 316, 154, line=c); T(d, x+i*327+16, y+14, a, fit(d, a, 286, 28), c); P(d, x+i*327+16, y+54, b_, 286, 25, INK, 32)
    y += 168
    for i, (a, b_) in enumerate((('Save', 'Reach the cells and walk them out.'), ('Generator', 'Set the charge in the reactor. The ship lives.'), ('Blow it up', 'Set the charge. You have 10 turns to get out.'), ('Capture', 'Beat them in the last room, and take them home.'))): rect(d, x+i*245, y, 235, 1108-y); T(d, x+i*245+14, y+12, a, B(28), GOLD); P(d, x+i*245+14, y+50, b_, 210, 25, INK, 32)
    assert y < 960, y; foot(d, 'HL-MIS-04', RED); return im
from PIL import Image as _I
def _cargo():                                                                      # the freighter on his own escort card
    i = _I.open(SITE + 'cards/escort-intercept.webp').convert('RGB'); w, h = i.size; i.crop((int(w*.028), int(h*.185), int(w*.462), int(h*.385))).save('/tmp/_cargo.png'); return '/tmp/_cargo.png'
ART = [_cargo(), 'scenes/capture.webp', 'scenes/charge.webp']
def make():
    ship('missions', 'Mission cards', 'All three mission tables on one card, then a rule card each for escort and intercept, bounty, and boarding. No names on them, so any character fits.', [('Mission board', board()), ('Escort and intercept', lane()), ('Bounty', bounty()), ('Boarding', boarding())], g='Rules')
