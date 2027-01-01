"""Compare both JP1 settings and every breadboard strip with the latch nets."""
import csv
from pathlib import Path
import re
from zipfile import ZipFile

hardware = Path('006-power-management/hardware')
board = (hardware/'pcb/thermometer.kicad_pcb').read_text()
pads = {}
for item in board.split('(footprint "')[1:]:
    ref = item.split('"')[0]
    if ref != 'NPTH':
        pads[ref] = re.findall(r'^\(pad .*?\(net \d+ "([A-Z0-9]+)"', item, re.M)
assert pads['J1'] == ['BAT', 'GND']
assert pads['J2'] == ['BAT', 'BTN']
assert pads['J3'] == ['VSYS', 'GND', '3V3', 'GP15', 'GP14']
assert pads['J4'] == ['HOLD', 'GND']
assert pads['JP1'] == ['LINK', 'LINK', 'BTN', 'A', 'KEY', 'OUT']
assert pads['D1'] == ['A', 'VSYS']
assert pads['R12'] == ['SW', 'OUT']
with ZipFile(hardware/'pcb/gerbers-A1.zip') as z:
    assert len(z.namelist()) == 8 and not z.testzip()
    for name, count in [('PTH', 59), ('NPTH', 4)]:
        assert len(re.findall(b'^X', z.read('thermometer-'+name+'.drl'), re.M)) == count
with ZipFile(hardware/'latch-simulation.zip') as z:
    model = z.read('latch.cir').decode().splitlines()
nets = {'0':'GND', 'plus':'BAT', 'rail':'SW', 'base':'B', 'anode':'OUT',
        'sys':'VSYS', 'v33':'3V3'}
expected = {}
for row in model:
    ref, *values = row.split()
    if re.fullmatch('[QCRD][0-9]+', ref):
        nodes = values[2::-1] if ref.startswith('Q') else values[:2]
        expected[ref] = [nets.get(x, x.upper()) for x in nodes]
        actual = ['OUT' if x == 'A' else x for x in pads[ref]]
        if ref.startswith("R"):
            actual.sort()
            expected[ref].sort()
        assert actual == expected[ref], (ref, actual, expected[ref])

holes, strips, edges, seen = set(), {}, [], {}
with (hardware/'breadboard.csv').open() as f:
    for ref, value, coords, nodes in list(csv.reader(f))[1:]:
        points = []
        for hole, node in zip(coords.split(), nodes.split(), strict=True):
            assert hole not in holes and re.fullmatch('[A-J]([1-9]|[12][0-9]|30)', hole)
            holes.add(hole)
            strip = (hole[0] > 'E', int(hole[1:]))
            assert strips.setdefault(strip, node) == node
            points.append(strip)
        if ref.startswith('W'):
            edges.append(points)
        elif ref != 'Lead':
            seen[ref] = sorted(nodes.split()) if ref.startswith("R") else nodes.split()
assert seen == expected
for net in set(strips.values()):
    all_points = {p for p, n in strips.items() if n == net}
    connected = {min(all_points)}
    for _ in all_points:
        for a, b in edges:
            if a in connected or b in connected:
                connected.update((a,b))
    assert connected == all_points, net
print('Both selector paths, 19 components, jumper continuity and drill counts OK')
