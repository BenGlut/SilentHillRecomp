#!/usr/bin/env python3
"""walk.py: how a route of this game walks. The player's place is read from memory; goto() turns, walks round the walls it finds and answers
the texts that hold the player; door() stands before a door and presses. Metres and angles are those of the map programs
(shdecompilations/silent-hill-decomp gives the layout of the records, not their European addresses)."""
import heapq
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import call, fail, frame, frames, press, put, ram, reach, say, shot, u32  # noqa: E402

STATE = 0x800BC2AC                                     # g_GameWork.gameState, see NOTES.md
MENU, INGAME = 7, 11


def menu():
    reach('menu', lambda: u32(STATE) == MENU, keys='START', limit=300, patience=600)


def boot():
    menu()
    reach('ingame', lambda: u32(STATE) == INGAME, keys='CROSS CROSS START', limit=420, patience=500)
    frames(1200)


# The player's record (shdecompilations/silent-hill-decomp gives the layout, not the European address): position x, y, z in 1/4096 m, then the
# angles as half words, 4096 a full turn; the second angle is the way the player faces.
LOW, SIZE = 0x800A0000, 0x60000
# Found by 'locate' on this disc (twice, after free walks): the record at 0x800B9614, RIGHT adds to the angle, and the player walks toward
# (sin, cos) of it in (x, z). 'locate' against a wall can answer something else, so it is only a check.
who = (0x800B9614, 1, 0)                               # (address, sign of RIGHT, offset of the facing angle from atan2(x, z))


def signed(a):
    return (a + 2048) % 4096 - 2048


def place():
    x, _, z, _, ry = struct.unpack('<iiihh', ram(who[0], 16))
    return x / 4096, z / 4096, ry % 4096


def locate():
    """Turn once, walk once; the record is the one whose facing turned and whose position then moved that way."""
    global who
    for attempt in range(6):
        a = ram(LOW, SIZE)
        put(1, 'RIGHT'); frames(16); put(1); frames(20)
        b = ram(LOW, SIZE)
        put(1, 'UP'); frames(50); put(1); frames(20)
        c = ram(LOW, SIZE)
        found = []
        for o in range(0, SIZE - 16, 4):
            xa, xb, xc = (struct.unpack_from('<i', m, o)[0] for m in (a, b, c))
            za, zb, zc = (struct.unpack_from('<i', m, o + 8)[0] for m in (a, b, c))
            ha, hb, hc = (struct.unpack_from('<h', m, o + 14)[0] for m in (a, b, c))
            dist = math.hypot(xc - xb, zc - zb)
            if not (2000 < dist < 40000 and abs(xb - xa) < 1500 and abs(zb - za) < 1500 and abs(xa) < 0x200000 and abs(za) < 0x200000):
                continue
            turn = signed(hb - ha)
            if not (80 < abs(turn) < 1500 and abs(signed(hc - hb)) < 40):
                continue
            off = signed(hc - round(math.atan2(xc - xb, zc - zb) * 2048 / math.pi))
            found.append((abs(abs(off) - round(abs(off) / 1024) * 1024), LOW + o, 1 if turn > 0 else -1, off, dist / 4096))
        if found:
            found.sort()
            for f in found[:6]:
                say(f'  record 0x{f[1]:08X} RIGHT turns {f[2]:+d}, facing offset {f[3]:5d}, walked {f[4]:.2f} m')
            who = (found[0][1], found[0][2], found[0][3])
            return
        press('CROSS', after=60)                       # a scene or a text still holds Harry
    fail('the player was not found')


CELL = 0.5                                             # small enough to pass between the tables of a room
walls = set()                                          # steps between two cells that Harry could not make


def cell(x, z):
    return (math.floor(x / CELL), math.floor(z / CELL))


def centre(c):
    return ((c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL)


def path(start, goal):
    """A* over the cells, eight ways, round the steps known to be walls."""
    todo, came, cost = [(0.0, start)], {start: None}, {start: 0.0}
    while todo and len(came) < 20000:
        _, c = heapq.heappop(todo)
        if c == goal:
            out = [c]
            while came[c] is not None:
                c = came[c]
                out.append(c)
            return out[::-1]
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            n = (c[0] + dx, c[1] + dz)
            g = cost[c] + math.hypot(dx, dz)
            if (c, n) not in walls and g < cost.get(n, 1e9):
                cost[n], came[n] = g, c
                heapq.heappush(todo, (g + math.hypot(goal[0] - n[0], goal[1] - n[1]), n))
    return None


def turn_to(x, z, h, tx, tz):
    """Half words still to turn, positive = hold RIGHT."""
    return signed(round(math.atan2(tx - x, tz - z) * 2048 / math.pi) + who[2] - h) * who[1]


def goto(tx, tz, budget=4000, near=1.3):
    end, shots, tapped, was, moved, last = frame() + budget, frame(), False, None, frame(), None
    while frame() < end:
        if u32(STATE) != INGAME:
            put(1)
            press('CROSS', after=30)
            continue
        x, z, h = place()
        if last is not None and math.hypot(x - last[0], z - last[1]) > 20:      # a door opened on the way: stop on its other side
            put(1)
            say(f'  through, now at x {x:.1f} z {z:.1f}')
            return 'through'
        last = (x, z)
        if was is None or math.hypot(x - was[0], z - was[1]) > 0.25:
            was, moved, tapped = (x, z), frame(), False
        if math.hypot(tx - x, tz - z) < near:
            put(1)
            d = turn_to(x, z, h, tx, tz)
            if abs(d) > 200 and math.hypot(tx - x, tz - z) > 0.3:     # face the point: a door asks for it
                put(1, 'RIGHT' if d > 0 else 'LEFT')
                frames(min(12, abs(d) // 60))
                put(1)
            frames(10)
            say(f'  there: x {x:.1f} z {z:.1f}')
            return True
        here = cell(x, z)
        way = path(here, cell(tx, tz))
        if way is None:
            say('  no way left, forgetting the walls')
            walls.clear()
            continue
        nxt = way[1] if len(way) > 1 else cell(tx, tz)
        if frame() - moved > 80:                        # not a step for a while
            put(1)
            if not tapped:                              # a text or a scene may be holding him: one press, then try again
                press('CROSS', after=40)
                tapped, moved = True, frame()
            else:
                walls.add((here, nxt))
                walls.add((nxt, here))
                moved = frame() - 40
            continue
        ax, az = centre(way[2]) if len(way) > 3 else (tx, tz)
        d = turn_to(x, z, h, ax, az)
        side = 'RIGHT' if d > 0 else 'LEFT'
        if abs(d) > 300:
            put(1, side)
            frames(max(2, min(8, abs(d) // 70)))
        else:
            put(1, 'UP' + (f'+{side}' if abs(d) > 80 else ''))
            frames(6)
        if frame() - shots > 500:
            say(f'  at x {x:.1f} z {z:.1f} facing {h}, {len(walls) // 2} walls found')
            shot('way')
            shots = frame()
    put(1)
    x, z, _ = place()
    say(f'  not reached, at x {x:.1f} z {z:.1f}, {len(walls) // 2} walls found')
    return False


def face(angle):
    """Turn on the spot until the player looks this way (4096 is a full turn, 0 toward +z, 1024 toward +x)."""
    for _ in range(60):
        d = signed(angle - place()[2]) * who[1]
        if abs(d) < 100:
            break
        put(1, 'RIGHT' if d > 0 else 'LEFT')
        frames(max(1, min(8, abs(d) // 90)))
        put(1)
        frames(4)


def door(x, z, angle):
    """Stand before the door at (x, z), look this way and press; a door that opened moves the player far."""
    a = angle * math.pi / 2048
    if goto(x - math.sin(a) * 0.8, z - math.cos(a) * 0.8, budget=2000, near=0.6) == 'through':
        return True
    for attempt in range(4):
        face(angle + (0, 0, 250, -250)[attempt])
        before = place()
        press('CROSS', after=250)
        now = place()
        if math.hypot(now[0] - before[0], now[1] - before[1]) > 5:
            say(f'  through, now at x {now[0]:.1f} z {now[1]:.1f}')
            return True
        press('CROSS', after=40)                       # close the text, if it was one
        put(1, 'UP')
        frames(12)
        put(1)
        frames(10)
    say(f'  the door at {x}, {z} did not open')
    return False


def walk_into(tries, back, there, angle):
    """For a door that opens only to a press while Harry leans on it: walk at points just past it (goto presses when he stops), push and
    press, step back and try the next point. there(x, z) says the other side."""
    for x, z in tries:
        walls.clear()
        goto(x, z, budget=600, near=0.2)
        for turn in (0, 400, -400):
            if there(*place()[:2]):
                return True
            face(angle + turn)
            put(1, 'UP')
            frames(30)
            put(1, 'UP+CROSS')
            frames(6)
            put(1)
            frames(250)
        if there(*place()[:2]):
            return True
        walls.clear()
        goto(*back, budget=400, near=0.5)
    return False
