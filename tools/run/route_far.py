"""route_far.py: past the first save, where route_save.py ends: the things on the cafe's counter, the handgun in hand, the radio and the
first creature, the radio taken from its table, out of the cafe, the health drink, the map, and west along the street to where it stops.
Imported by a script once the player is in play in the cafe (hd_count.py does); it does not start the game itself.
A text or a question is seen by the bright pixels it puts in the lower third of the picture. The points are those of the map programs."""
import math
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import call, fail, frames, press, put, reach, say, shot, u32  # noqa: E402
from walk import INGAME, STATE, face, goto, place, walls  # noqa: E402


def white(path):
    """Bright pixels in the lower third of a picture: the game writes its texts there."""
    d = open(path, 'rb').read()
    i, z = 8, b''
    while i < len(d):
        n, k = struct.unpack('>I4s', d[i:i + 8])
        c = d[i + 8:i + 8 + n]
        i += 12 + n
        if k == b'IHDR':
            w, h, depth, kind = struct.unpack('>IIBB', c[:10])
        elif k == b'IDAT':
            z += c
    q = 4 if kind == 6 else 3
    raw = zlib.decompress(z)
    line = w * q
    old, total = bytearray(line), 0
    for y in range(h):
        t = raw[y * (line + 1)]
        r = bytearray(raw[y * (line + 1) + 1:(y + 1) * (line + 1)])
        if t:
            for x in range(line):
                a = r[x - q] if x >= q else 0
                b = old[x]
                c = old[x - q] if x >= q else 0
                if t == 1:
                    p = a
                elif t == 2:
                    p = b
                elif t == 3:
                    p = (a + b) // 2
                else:
                    p = min((abs(b - c), 0, a), (abs(a - c), 1, b), (abs(a + b - 2 * c), 2, c))[2]
                r[x] = (r[x] + p) & 255
        old = r
        if y > h * 2 // 3:
            total += sum(min(r[x:x + 3]) > 180 for x in range(0, line, q))
    return total


def playing():
    return u32(STATE) == INGAME


def free():
    """The player has Harry: he turns when asked. A scene runs in play too, and then he does not."""
    if not playing():
        return False
    before = place()[2]
    put(1, 'RIGHT')
    frames(20)
    put(1)
    frames(5)
    return playing() and abs((place()[2] - before + 2048) % 4096 - 2048) > 100


def wait_free(what):
    """Press CROSS through the lines of a scene until Harry turns when asked, twice, four seconds apart."""
    for _ in range(80):
        if free():
            frames(200)
            if free():
                return
        press('CROSS', after=100)
    fail(f'{what} never gave Harry back')


def press_here(times):
    """Press CROSS as Harry stands; while a text or a question shows, press again. True when something answered."""
    frames(20)
    dull = white(shot('look'))
    press('CROSS', after=120)
    if playing() and white(shot('look')) < dull + 150:
        return False
    for _ in range(times):
        press('CROSS', after=120)
        if playing() and white(shot('look')) < dull + 150:
            break
    return True


def lean(point, heading):
    """Walk to the point, look this way, walk into what is there."""
    walls.clear()
    goto(*point, budget=500, near=0.35)
    face(heading)
    put(1, 'UP')
    frames(30)
    put(1)
    frames(10)


def close(label):
    reach(f'ingame-after-{label}', playing, keys='SELECT CIRCLE', limit=60)
    frames(100)


def state_line(label):
    x, z, _ = place()
    say(f'{label}: state {u32(STATE)}, at x {x:.1f} z {z:.1f}, sound gaps so far {call("audio_stats").get("out", {}).get("underruns")}')
    shot(label)


frames(300)
for z in (267.5, 268.5, 270.5, 272.2, 272.8, 273.4, 274.0, 274.4):   # all along the counter: the door keeps Harry until he has its things
    lean((4.2, z), 1024)
    for _ in range(4):
        if not press_here(8):
            break
if abs(place()[1] - 274.4) > 1.5:
    fail('Harry did not get along the counter')
state_line('counter')
press('SELECT', after=250)                             # the handgun is the second thing: take it in hand
press('RIGHT', after=150)
press('CROSS', after=150)                              # its commands
press('CROSS', after=150)                              # "Equip"
shot('held')
close('equip')
for n, point in enumerate(((2.4, 270.8), (1.7, 269.5), (1.6, 269.0), (1.6, 270.0))):
    lean(point, 3072)
    if n:
        press_here(2)
        frames(300)                                    # the scene loads first: it may show nothing for a while
        if not free():
            break
else:
    fail('the radio scene did not come')
wait_free('the radio scene')                           # the radio, then the creature: the scene runs while the game says "in play"
state_line('radio-scene')
for n in range(45):                                    # aim at the nearest one and fire
    put(1, 'R2')
    frames(40)
    put(1, 'R2+CROSS')
    frames(10)
    put(1, 'R2')
    frames(20)
    if n % 9 == 8:
        state_line('fight')
    if not playing():
        press('CROSS', after=60)
put(1)
for _ in range(6):                                     # what is left to say
    press('CROSS', after=120)
if not playing():
    fail('not in play after the fight')
taken = False
for point in ((2.6, 273.1), (2.2, 273.4), (2.5, 272.4), (3.0, 272.9), (3.3, 272.3), (2.4, 271.7)):
    walls.clear()                                      # the radio lies on the table where the scene left Harry
    goto(*point, budget=300, near=0.3)
    for heading in (0, 1024, 2048, 3072):
        face(heading)
        frames(10)
        if press_here(6):
            taken = True
            break
    if taken:
        break
if not taken:
    fail('the radio was not found')
state_line('radio-taken')
for point in ((2.6, 273.1), (3.3, 272.5), (3.5, 270.9), (2.6, 270.6), (1.9, 269.9)):
    walls.clear()                                      # out the way the scene came in, round the tables
    goto(*point, budget=400, near=0.3)
for point in ((1.7, 269.5), (1.6, 269.0), (1.6, 270.0), (1.5, 269.7)):
    lean(point, 3072)
    press_here(6)
    if place()[0] > 10:                                # outside, the town counts from another corner
        break
if place()[0] <= 10:
    fail('the door of the cafe did not lead out')
frames(300)
state_line('outside')
press('SELECT', after=250)                             # the health drink is one to the left of the handgun
press('LEFT', after=150)
press('CROSS', after=150)
press('CROSS', after=250)
close('drink')
press('TRIANGLE', after=300)                           # the map
shot('town-map')
reach('ingame-after-map', playing, keys='TRIANGLE CIRCLE', limit=60)
frames(100)
for point in ((10, 56), (-3, 56), (-13, 56)):          # west, towards the school, until the street stops
    walls.clear()
    goto(*point, budget=2500, near=2)
    state_line('town')
say('route past the cafe done, state', u32(STATE))
