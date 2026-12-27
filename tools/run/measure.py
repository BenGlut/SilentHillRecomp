#!/usr/bin/env python3
"""measure.py: the four figures of a new port, taken while walking in the first street, plus the sound rate and what is interpreted.
  tools/run/build.sh measure
  tools/heavy_lock.sh silenthill-route-measure tools/run/run.sh build-measure tools/run/measure.py
New pictures a second, GTE projections a frame, pad reads a frame, bytes sent to video memory a frame. The GTE and video memory figures are
recorded only by a build with the debug tools (build-measure/); the others are the same on build-release/."""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import call, frame, frames, put, reach, say, shot, u32  # noqa: E402

STATE = 0x800BC2AC                                     # g_GameWork.gameState, see NOTES.md
MENU, INGAME = 7, 11
# Where each program of this disc is loaded (NOTES.md); an address belongs to the last one that starts at or below it.
PROGRAMS = [(0x00000000, 'BIOS in RAM'), (0x80010000, 'start program'), (0x80025690, 'engine (BODYPROG)'), (0x800C8B68, 'item screen'),
            (0x800CB370, 'map'), (0x801E2600, 'menu screens')]
commands = {}


def disc_commands():
    for e in ask('cdrom_command_history', count=2048)['entries']:
        commands[e['seq']] = e['cmd']
TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'logs', 'ring.png')


def ask(cmd, **args):
    r = call(cmd, **args)
    if not r.get('ok'):
        sys.exit(f'FAILED: {cmd}: {r}')
    return r


def pictures():
    """(frames read, pictures that differ from the one before) over the latest scanouts the game still keeps."""
    newest = ask('display_ring_stats')['newest_frame']
    kept = {}
    for f in range(newest, newest - 48, -1):
        if call('display_ring_get', frame=f, path=TMP).get('ok'):
            with open(TMP, 'rb') as h:
                kept[f] = h.read()
    pairs = [f for f in kept if f - 1 in kept]
    return len(pairs), sum(kept[f] != kept[f - 1] for f in pairs)


def uploads(last):
    """Bytes of the CPU-to-video-memory copies in one frame's GPU command history."""
    r = ask('gpu_frame_dump', frame=last, count=65536)
    total = 0
    for e in r['entries']:
        if int(e['op'], 16) & 0xE0 == 0xA0:
            size = int(e['w'][2], 16)
            total += (size & 0xFFFF or 1024) * (size >> 16 or 512) * 2
    return len(r['entries']), total


def state(wanted):
    def there():
        disc_commands()
        return u32(STATE) == wanted
    return there


reach('menu', state(MENU), keys='START', limit=300, patience=600)
reach('ingame', state(INGAME), keys='CROSS CROSS START', limit=420, patience=500)
frames(1200)                                           # the opening walks by itself, then the player has the street
shot('street')
say('state', u32(STATE))

frames0, spu0 = frame(), next(t for t in ask('audio_stats')['taps'] if t['name'] == 'spu_out')['frames']
seen = new = 0
words, copies = [], []
for turn in range(8):
    put(1, 'UP' if turn % 4 < 3 else 'RIGHT')
    frames(60)
    disc_commands()
    a, b = pictures()
    seen, new = seen + a, new + b
    n, size = uploads(frame() - 2)
    words.append(n)
    copies.append(size)
put(1)
disc_commands()
frames1, spu1 = frame(), next(t for t in ask('audio_stats')['taps'] if t['name'] == 'spu_out')['frames']
rate = ask('vblank_rate')
hz = 33868800 / rate['vblank_cycles']

print(f'video: {rate["video_standard"]}, {hz:.2f} frames a second')
print(f'pictures: {new} new in {seen} frames = {new * hz / seen if seen else 0:.1f} new a second')
print(f'sound: {(spu1 - spu0) / (frames1 - frames0):.0f} samples a frame ({44100 / hz:.0f} is normal speed)')
gte = ask('gte_frame_stats', frames=200)['frames']
if gte:
    print(f'GTE: {sum(f["nproj"] for f in gte) / len(gte):.0f} vertices projected a frame over {len(gte)} frames')
else:
    print('GTE: not recorded (build without the debug tools)')
before = ask('sio_trace', count=1)['total']
start = frame()
frames(40)
trace = ask('sio_trace', count=4096)
passed = frame() - start
recent = trace['entries'][-min(len(trace['entries']), trace['total'] - before):]
polls = collections.Counter(e['slot0'] for e in recent if int(e['tx'], 16) == 0x42)
print(f'pads: {sum(polls.values())} read commands in {passed} frames, by slot0 flag {dict(polls)}')
host = next(t for t in ask('audio_stats')['taps'] if t['name'] == 'host')
out = ask('audio_stats')['out']
print(f'sound device: host took {host["frames"] / host["rate"]:.1f} s ({host["audible"]} audible frames), underruns {out.get("underruns")}')
print(f'disc: {len(commands)} commands seen of {max(commands) + 1}, GetlocP (0x11) {list(commands.values()).count("0x11")}')
if any(words):
    print(f'textures: GPU commands a frame {words}; bytes copied to video memory a frame {copies}')
else:
    print('textures: not recorded (build without the debug tools)')
rows, skip = [], 0
while True:                                            # the answer holds one page of addresses at a time
    interp = ask('dirty_ram_stats', skip=skip)
    rows += interp['per_pc']
    skip += len(interp['per_pc'])
    if not interp['per_pc'] or skip >= interp.get('per_pc_matching', 0):
        break
print(f'interpreter: {interp["insns_run"]} instructions in {frame()} frames, at {len(rows)} addresses; busiest:')
for e in sorted(rows, key=lambda e: -e['insns'])[:12]:
    print(f'  {e["pc"]} {e["insns"]} instructions, {e["hits"]} times')
where = collections.Counter()
for e in rows:
    at = int(e['pc'], 16) & 0x1FFFFFFF | 0x80000000
    where[[name for base, name in PROGRAMS if at >= (base | 0x80000000)][-1]] += e['insns']
print('interpreted by program:', ', '.join(f'{name} {n} ({100 * n / sum(where.values()):.1f} %)' for name, n in where.most_common()))
print('MEASURE OK')
