#!/usr/bin/env python3
"""aot_profile.py: write aot/overlays.json, the programs the build translates ahead of time. Run with python3 -I.

The load addresses are words of the start program itself (checked below): 0x80010000 the maps, 0x80010004 the engine,
0x80010008 the item texts; 0x80010874 builds the address of the screen programs. Sizes and places on the disc come from
the game's file table (tools/assets/sh_files.py). The two programs of 1ST/ are XORed on the disc: the profile declares
the stream (seed 0, step 0x01309125, multiplier 0x03A452F7) and pins the bytes on both sides."""
import glob
import hashlib
import json
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'assets'))
import sh_files  # noqa: E402

ENGINE, MAPS, ITEMS, SCREENS = 0x80025690, 0x800CB370, 0x800C8B68, 0x801E2600
SILENT_LBA = 65
PLAIN = {'VIN/OPTION.BIN': SCREENS, 'VIN/SAVELOAD.BIN': SCREENS, 'VIN/STF_ROLL.BIN': SCREENS, 'VIN/STREAM.BIN': SCREENS}
# VIN*/ITEM_*.BIN (at ITEMS) hold item names only, no code.
SCRAMBLED = {'1ST/BODYPROG.BIN': ENGINE, '1ST/B_KONAMI.BIN': MAPS}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main(expected):
    disc = sh_files.Disc(glob.glob(os.path.join(ROOT, 'ISO', '*.cue'))[0])
    table = {e[1]: e for e in sh_files.table(disc)}
    program = disc.read(*disc.root()['SLES_015.14'])
    words = {hex(address): hex(struct.unpack_from('<I', program, 0x800 + address - 0x80010000)[0])
             for address in (0x80010000, 0x80010004, 0x80010008, 0x80010874, 0x80010A30)}
    assert [int(words[hex(a)], 16) for a in (0x80010000, 0x80010004, 0x80010008)] == [MAPS, ENGINE, ITEMS]
    with open(os.path.join(ROOT, 'disc-facts.json'), encoding='utf-8') as f:
        track = json.load(f)['tracks'][0]
    digest = hashlib.sha256()
    with open(glob.glob(os.path.join(ROOT, 'ISO', '*.bin'))[0], 'rb') as f:
        while chunk := f.read(1 << 22):
            digest.update(chunk)
    assert track['bytes'] == 634877712
    prepared, extents = [], []

    def extent(file, offset, body, address):
        extents.append(dict(file=file, file_offset=hex(offset), base='0x0', address='0x0', size=hex(len(body)),
                            sha256=sha(body), load_addr=hex(address)))

    for path, address in SCRAMBLED.items():
        _, _, lba, size = table[path]
        raw, plain = disc.read(lba, size), sh_files.read_file(disc, table[path])
        name = 'PREPARED/' + path.split('/')[1]
        offset = (lba - SILENT_LBA) * 2048
        prepared.append(dict(name=name, method='xor_lcg32', source=dict(file='SILENT.', file_offset=hex(offset)),
                             seed='0x0', add='0x01309125', mul='0x03A452F7', consumed=hex(size), source_sha256=sha(raw),
                             size=hex(size), sha256=sha(plain)))
        extent(name, 0, plain, address)
    for path, address in PLAIN.items():
        _, _, lba, size = table[path]
        extent('SILENT.', (lba - SILENT_LBA) * 2048, disc.read(lba, size), address)

    profile = {
        'schema': 'psxrecomp AOT methods v1',
        'game_id': 'SLES-01514',
        '_comment': [
            'Written by tools/aot_profile.py; do not edit by hand. The programs the game loads after its start program,',
            'read from its own archive SILENT. at the addresses the start program holds. The maps (VIN*/MAP*.BIN) are not',
            'listed: see NOTES.md for what was measured.'],
        'disc_hashes': {'sha256': digest.hexdigest()},
        'cross_image_call_roots': True,
        'static_output': 'generated/overlays_static.c',
        'expected_records': expected,
        'checks': [{'method': 'words', 'file': 'SLES_015.14', 'file_offset': '0x800', 'base': '0x80010000', 'values': words}],
        'prepared_files': prepared,
        'images': [{'method': 'fixed_address_extents', 'allow_missing': True, 'extents': extents}],
    }
    os.makedirs(os.path.join(ROOT, 'aot'), exist_ok=True)
    with open(os.path.join(ROOT, 'aot', 'overlays.json'), 'w', encoding='utf-8') as f:
        json.dump(profile, f, indent=1)
        f.write('\n')
    print(f'aot/overlays.json: {len(extents)} programs, expected_records {expected}')


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
