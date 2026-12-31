"""Hand-wired keyer on a 4 x 6 cm prototype board: layout data, netlist check and drawings.
Check only: python3 protoboard.py check BOARD.kicad_pcb   (needs KiCad's Python)
Draw:       python3 protoboard.py draw OUT_DIR
Holes use the names printed on the board: letter A to F (depth), number 1 to 14 (width)."""
import os, sys
PARTS = {   # part: (value, {pin: hole})
    'R1': ('10 kΩ', {'1': 'F5', '2': 'C5'}), 'R2': ('10 kΩ', {'1': 'F1', '2': 'C1'}), 'R3': ('470 Ω', {'1': 'E8', '2': 'E11'}),
    'C1': ('100 nF', {'1': 'D4', '2': 'D3'}), 'C2': ('100 nF', {'1': 'B2', '2': 'B3'}),
    'U1': ('PC817', {'1': 'E12', '2': 'E13', '3': 'B13', '4': 'B12'})}
WIRES = {   # off-board wire: (reference and pin on the circuit board, hole)
    'J1 ring': ('J1.R', 'A2'), 'J1 sleeve': ('J1.S', 'A3'), 'J1 tip': ('J1.T', 'A4'), 'J2 tip': ('J2.T', 'A12'), 'J2 sleeve': ('J2.S', 'A13'),
    'P3 IO22': ('J4.2', 'E2'), 'P3 GND': ('J4.4', 'E3'), 'P3 IO35': ('J4.3', 'E4'), 'P3 IO21': ('J4.1', 'D7'),
    'CN1 3.3V': ('J6.1', 'F6'), 'CN1 IO27': ('J6.2', 'F8'), 'CN1 GND': ('J6.4', 'F10'), 'CN1 IO22': ('J6.3', 'F9')}
BARE = [('A2', 'E2'), ('A3', 'E3'), ('A4', 'E4'), ('C1', 'C2'), ('C4', 'C5'), ('F1', 'F6'), ('E8', 'F8'), ('E11', 'E12'), ('F10', 'F13'), ('E13', 'F13'), ('A12', 'B12'), ('A13', 'B13')]
INSUL = ('C3', 'F10')
def rc(h): return ord(h[0])-65, int(h[1:])
def span(a, b):
    (r, c), (s, d) = rc(a), rc(b); assert r == s or c == d, (a, b)
    return [(i, j) for i in range(min(r, s), max(r, s)+1) for j in range(min(c, d), max(c, d)+1)]
def nets():
    up = {}
    def f(x):
        up.setdefault(x, x)
        while up[x] != x: x = up[x]
        return x
    for a, b in BARE:
        s = span(a, b)
        for q in s: up[f(q)] = f(s[0])
    up[f(rc(INSUL[0]))] = f(rc(INSUL[1])); return f
def check(pcb):
    import pcbnew
    f = nets(); mine = {}; holes = {}
    for ref, (_, pins) in PARTS.items():
        for p, h in pins.items(): mine[f'{ref}.{p}'] = f(rc(h)); assert h not in holes, h; holes[h] = ref
    for n, (p, h) in WIRES.items(): mine[p] = f(rc(h)); assert h not in holes, h; holes[h] = n
    want = {}
    for fp in pcbnew.LoadBoard(pcb).GetFootprints():
        for p in fp.Pads(): want[f'{fp.GetReference()}.{p.GetNumber()}'] = p.GetNetname()
    skip = {k for k in want if k.startswith(('J3', 'J5')) or k.endswith(('.RN', '.TN')) or k == 'J2.R'}
    assert set(mine) == set(want)-skip, set(mine) ^ (set(want)-skip)
    k = sorted(mine); bad = [(a, b) for a in k for b in k if a < b and (mine[a] == mine[b]) != (want[a] == want[b])]
    assert not bad, bad
    for pads in ({q for a, b in BARE for q in span(a, b)},): assert all(0 <= r < 6 and 1 <= c <= 14 for r, c in pads)
    # part leads must span the right distance: holes are 2.54 mm apart
    d = lambda ref, a='1', b='2': (abs(rc(PARTS[ref][1][a])[0]-rc(PARTS[ref][1][b])[0]), abs(rc(PARTS[ref][1][a])[1]-rc(PARTS[ref][1][b])[1]))
    assert d('R1') == d('R2') == (3, 0) and d('R3') == (0, 3) and d('C1') == d('C2') == (0, 1) and d('U1') == (0, 1) and d('U1', '1', '4') == (3, 0)
    print(f'{len(mine)} connections match the circuit board, {len(set(mine.values()))} nets, no hole used twice')
COL = {'3V3': '#D23B34', 'GND': '#13202C', 'DIT': '#E39A1C', 'DAH': '#2A66D4', 'IO27': '#23915A', 'KEY': '#8A3FC2', 'NC': '#8A97A4'}
WCOL = {'J1 ring': 'DAH', 'J1 sleeve': 'GND', 'J1 tip': 'DIT', 'J2 tip': 'KEY', 'J2 sleeve': 'KEY', 'P3 IO22': 'DAH', 'P3 GND': 'GND', 'P3 IO35': 'DIT', 'P3 IO21': 'NC', 'CN1 3.3V': '3V3', 'CN1 IO27': 'IO27', 'CN1 GND': 'GND', 'CN1 IO22': 'NC'}
BCOL = ['DAH', 'GND', 'DIT', 'DAH', 'DIT', '3V3', 'IO27', 'IO27', 'GND', 'GND', 'KEY', 'KEY']
P, X0, Y0 = 84, 354, 350             # hole pitch and the place of hole A1, in pixels
W = {n: h for n, (_, h) in WIRES.items()}
def draw(out):
    argv, sys.argv = sys.argv, ['draw.py', '.', '.', out, 'none']; globals()['none'] = lambda: None
    import builtins; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'draw.py')).read().rsplit('which = ', 1)[0]
    g = {'__file__': __file__}; exec(src, g); sys.argv = argv; Sv, INK, SUB, TEAL = g['S'], g['INK'], g['SUB'], g['TEAL']
    def base(d, flip):
        xy = lambda h: (X0+((14-rc(h)[1]) if flip else rc(h)[1]-1)*P, Y0+rc(h)[0]*P)
        x, y = X0-115, Y0-150; d.rect(x, y, 13*P+230, 5*P+150+P*.55, '#1C6B4F', '#0F4634', 3, 8)
        for r in range(6):
            for c in range(1, 15):
                q = xy(f'{chr(65+r)}{c}'); d.circ(*q, 21, '#D9DED8', '#9FB0A6', 1.5); d.circ(*q, 11, '#123F30', '#123F30', 0)
            for sx in (X0-62, X0+13*P+62): d.t(sx, Y0+r*P+9, chr(65+r), 26, '#D5F0E3', 'middle', 700)
        for c in range(1, 15): d.t(xy(f'A{c}')[0]-(0 if flip or c not in (2, 3, 4, 12, 13) else 26), Y0-42, c, 22, '#D5F0E3', 'middle', 700)
        d.t(X0-90, Y0-112, 'jack edge', 20, '#D5F0E3', w=600); d.path(f'M{x} {y+5*P+150+P*.55} h{13*P+230}', '#D23B34', 4, extra='stroke-dasharray="14 9"'); return xy
    def tag(d, x, y, n, up):
        k = WCOL[n]; a, b = n.split(' ', 1); d.t(x, y, b, 20, COL[k], 'middle', 700); d.t(x, y-24 if up else y+24, a, 17, SUB, 'middle', 600)
    # parts side
    d = Sv(1800, 1080).head('Prototype board, parts side', 'Letters and numbers match the print on the board. Parts and wires go in from this side.'); xy = base(d, False)
    for n, h in W.items():
        x, y = xy(h); k = COL[WCOL[n]]; up = n[0] == 'J'; e = Y0-172 if up else Y0+5*P+100
        d.line((x, y), (x, e), c='#fff', sw=13); d.line((x, y), (x, e), c=k, sw=8); d.circ(x, y, 9, k, '#fff', 2); tag(d, x, e-12 if up else e+28, n, up)
    def res(ref, val, bands):
        a, b = xy(PARTS[ref][1]['1']), xy(PARTS[ref][1]['2']); v = a[0] == b[0]; d.line(a, b, c='#fff', sw=11); d.line(a, b, c='#7D8790', sw=6); mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2; L, H = 176, 54
        d.a(f'<g transform="translate({mx} {my}) rotate({90 if v else 0})">'); d.rect(-L/2, -H/2, L, H, '#8FC1DC', INK, 2.5, 20)
        for i, c in enumerate(bands): d.rect(-L/2+22+i*28+(14 if i == 4 else 0), -H/2+1.5, 13, H-3, c, c, 0, 0)
        d.a('</g>'); return mx, my
    BR, BK, R_, Y_, V_ = '#7A4A21', '#15191D', '#C8322B', '#EFCB2A', '#7B3FB0'
    lab = lambda x, y, a, b, an='middle': (d.rect(x-(48 if an == 'middle' else 6), y-24, 96, 52, '#fff', '#13202C', 1.5, 8), d.t(x+(0 if an == 'middle' else 42), y-2, a, 21, INK, 'middle', 700), d.t(x+(0 if an == 'middle' else 42), y+20, b, 17, SUB, 'middle', 600))
    m = res('R2', '', (BR, BK, BK, R_, BR)); lab(m[0], xy('B1')[1], 'R2', '10 kΩ')
    m = res('R1', '', (BR, BK, BK, R_, BR)); lab(m[0]+84, m[1]-60, 'R1', '10 kΩ')
    m = res('R3', '', (Y_, V_, BK, BK, BR)); lab(m[0]-70, m[1]-66, 'R3', '470 Ω')
    for r in ('C1', 'C2'):
        a, b = xy(PARTS[r][1]['1']), xy(PARTS[r][1]['2']); mx, my = (a[0]+b[0])/2, a[1]; d.rect(mx-58, my-24, 116, 48, '#E08A2B', INK, 2.5, 24); d.t(mx, my-1, r, 20, '#fff', 'middle', 700); d.t(mx, my+17, '100 nF', 15, '#fff', 'middle', 700)
    a, b = xy('E12'), xy('B13'); d.rect(a[0]-34, b[1]+26, P+68, a[1]-b[1]-52, '#1B2127', INK, 2.5, 8)
    for h in ('E12', 'E13', 'B12', 'B13'): x, y = xy(h); d.rect(x-13, y-8, 26, 34 if h[0] == 'B' else 16, '#C7CDD3', INK, 1.5, 3) if h[0] == 'B' else d.rect(x-13, y-26, 26, 34, '#C7CDD3', INK, 1.5, 3)
    d.circ(a[0]-10, a[1]-50, 9, '#fff', '#fff', 0); mx, my = a[0]+P/2, (a[1]+b[1])/2; d.t(mx, my-2, 'U1', 26, '#fff', 'middle', 700); d.t(mx, my+22, 'PC817', 18, '#C9D3DB', 'middle', 600)
    d.line((a[0]-24, a[1]-50), (a[0]-96, a[1]-98), c='#fff', sw=2.5); d.rect(a[0]-206, a[1]-126, 118, 34, '#fff', INK, 1.5, 8); d.t(a[0]-147, a[1]-103, 'dot, pin 1', 18, INK, 'middle', 700)
    y = Y0+5*P+190; d.t(60, y, 'Grey wires are spares. They hold the unused cable wires safely in place and connect to nothing.', 21, SUB); d.t(60, y+34, 'IO21 controls the screen backlight. Keep it clear of every other wire.', 21, SUB); d.t(60, y+68, 'The dashed red line is the cut, through row G. The empty holes stay empty.', 21, SUB); d.save('protoboard-parts')
    # solder side
    d = Sv(1800, 1040).head('Prototype board, solder side', 'Board turned over left to right, so number 14 is now on the left. Join the holes along the coloured lines.'); xy = base(d, True)
    for (a, b), k in zip(BARE, BCOL): p, q = xy(a), xy(b); d.line(p, q, c='#fff', sw=22); d.line(p, q, c=COL[k], sw=15)
    p, q = xy(INSUL[0]), xy(INSUL[1]); my = Y0+2.5*P; pts = f'M{p[0]} {p[1]} V{p[1]+20} Q{p[0]} {my} {p[0]-40} {my} H{q[0]+40} Q{q[0]} {my} {q[0]} {my+40} V{q[1]}'
    d.path(pts, '#fff', 18); d.path(pts, COL['GND'], 11); d.path(pts, '#F2C230', 4, extra='stroke-dasharray="16 12"')
    used = {h: None for _, ps in PARTS.values() for h in ps.values()} | {h: None for h in W.values()} | {h: None for h in INSUL}
    for h in used: d.circ(*xy(h), 15, '#EEF1F3', '#6F7C87', 2.5)
    for x, y, s in ((xy('A2')[0], 0, 'DAH'), (xy('A3')[0], 0, 'GND'), (xy('A4')[0], 0, 'DIT')): d.t(x, Y0-84, s, 20, '#fff', 'middle', 700)
    d.t((xy('A12')[0]), Y0-84, 'TIP', 20, '#fff', 'middle', 700); d.t(xy('A13')[0], Y0-84, 'SLV', 20, '#fff', 'middle', 700)
    mx = (p[0]+q[0])/2; d.rect(mx-108, my-66, 216, 42, '#fff', INK, 1.5, 8); d.t(mx, my-38, 'insulated wire C3 to F10', 17, INK, 'middle', 700)
    y = Y0+5*P+100; x = 60
    for k, s in (('3V3', '3.3 V'), ('GND', 'ground'), ('DIT', 'dit'), ('DAH', 'dah'), ('IO27', 'radio keying'), ('KEY', 'to the radio, isolated')): d.line((x, y-7), (x+46, y-7), c=COL[k], sw=13); d.t(x+60, y, s, 21, INK, w=600); x += 118+len(s)*11.5
    d.t(60, y+48, 'Solid lines: bare wire laid flat over the holes and soldered, 12 pieces in all.', 21, SUB); d.t(60, y+82, 'Striped line: one insulated wire. It crosses other wires, so it must not be bare.', 21, SUB); d.t(60, y+116, 'White dots: holes with a part leg or a wire in them. Holes with no line connect to nothing.', 21, SUB); d.save('protoboard-solder')
    # cutting, jacks, position
    d = Sv(1800, 860).head('Cutting, jacks and position in the case', 'Sizes in millimetres. Based on the case file and the jack datasheet drawing.')
    for i, tt in enumerate(('1  Cut the board', '2  Jack pins, seen from below', '3  Place it in the case')): d.rect(60+i*570, 150, 540, 650, '#FFFFFF', '#CBD5DF', 2, 20); d.t(92+i*570, 200, tt, 28, INK, w=700)
    s, x, y = 7.6, 100, 330; d.rect(x, y, 60*s, 40*s, '#1C6B4F', '#0F4634', 2, 4); hx = lambda c: x+(5.87+2.54*c)*s; hy = lambda r: y+(40-3.49-2.54*r)*s
    d.a(f'<rect x="{x}" y="{y}" width="{21.1*s}" height="{40*s}" fill="#fff" opacity=".2"/>')
    for c in range(20):
        for r in range(14): d.circ(hx(c), hy(r), 6, '#D9DED8', '#9FB0A6', .8); d.circ(hx(c), hy(r), 3, '#123F30', '#123F30', 0)
        d.t(hx(c), y+40*s+22, chr(65+c), 15, SUB, 'middle', 700)
    d.line((hx(6), y-16), (hx(6), y+40*s+30), c=COL['3V3'], sw=4, extra='stroke-dasharray="10 7"'); d.t(hx(6)+10, y-22, 'cut through row G', 19, COL['3V3'], w=700); d.t(x, y-50, 'about 21 mm', 19, INK, w=700); d.line((x, y-34), (hx(6), y-34), c=INK, sw=2)
    for j, l in enumerate(('Score both sides with a knife, then snap or saw.', 'File the cut edge until rows A to F are clear', 'and the piece is 20 to 21 mm deep.', 'Wear a mask: the dust is glass fibre.')): d.t(92, 704+j*27, l, 19, SUB)
    s, cx, y = 24, 860, 300        # jack from below: opening up. datasheet y is mirrored in this view
    d.rect(cx-5.75*s, y, 11.5*s, 14.2*s, '#2A333C', INK, 2.5, 8); d.rect(cx-3*s, y-3.55*s+20, 6*s, 3.55*s-20, '#B9C2CA', INK, 2.5, 4); d.t(cx, y-3.55*s+58, 'opening', 17, INK, 'middle', 700)
    for n, px, py, k, tx in (('S', 1.7, 0, 'GND', 'Sleeve'), ('T', 9.6, -5.2, 'DIT', 'Tip'), ('R', 5.9, 4.6, 'DAH', 'Ring'), ('TN', 8.6, -2.6, 'NC', ''), ('RN', 13, 4.1, 'NC', '')):
        # footprint x runs away from the opening; footprint y points left when seen from above with the opening up, right from below
        qx, qy = cx+py*s, y+px*s; d.rect(qx-(17 if n in ('S', 'RN') else 11), qy-(9 if n in ('S', 'RN') else 17), 34 if n in ('S', 'RN') else 22, 18 if n in ('S', 'RN') else 34, COL[k] if n != 'S' else '#fff', '#fff', 2.5, 4)
        if tx: ex = cx+(250 if qx >= cx else -190); 
        if tx: ex = 1040 if qx > cx-1 else 700; d.line((qx, qy), (ex-(12 if ex > cx else -12), qy), c='#fff' if n == 'S' else COL[k], sw=2.5); d.line((cx+(5.75*s if ex > cx else -5.75*s), qy), (ex-(12 if ex > cx else -12), qy), c=INK if n == 'S' else COL[k], sw=2.5); d.t(ex if ex > cx else ex, qy+7, tx, 23, INK, 'start' if ex > cx else 'end', 700)
        else: d.t(qx, qy+(34 if n == 'TN' else -18), 'cut off', 15, '#fff', 'middle', 600)
    for j, l in enumerate(('Paddle: ring A2, sleeve A3, tip A4.', 'Radio: tip A12, sleeve A13, ring not used.')): d.t(662, 700+j*28, l, 19, INK, w=600)
    d.t(662, 762, 'Check every pin with a plug and a meter first.', 19, SUB)
    s, x, y = 5.4, 1240, 290; R = lambda a, b, w, h, f, st=INK, sw=2, r=4, e='': d.rect(x+a*s, y+b*s, w*s, h*s, f, st, sw, r, e)   # looking into the back shell, jacks on the left
    R(0, 0, 90, 56, '#D7DEE4', INK, 2.5, 14); R(2, 2, 86, 52, '#F7F9FA', '#9AA7B2', 1.5, 10)
    d.circ(x+61.5*s, y+28*s, 22.8*s, '#E8C27A', INK, 2); d.circ(x+61.5*s, y+28*s, 18.5*s, '#3B4650', INK, 2); d.t(x+61.5*s, y+28*s+7, 'speaker', 20, '#fff', 'middle', 700)
    for cy, n in ((56-14.9, 'PADDLE'), (56-28.2, 'KEY')):   # y runs up when you look into the shell
        R(-1.4, cy-3, 3.6, 6, '#B9C2CA'); R(2.2, cy-5.75, 14.2, 11.5, '#2A333C'); d.t(x+9.3*s, y+cy*s+5, n, 15, '#fff', 'middle', 700)
    R(17.4, 8, 20.6, 40, '#1C6B4F'); d.a(f'<g transform="translate({x+27.7*s+7} {y+28*s}) rotate(-90)">'); d.t(0, 0, 'prototype board', 19, '#fff', 'middle', 700); d.a('</g>'); d.t(x+27.7*s, y+46.5*s, '1', 19, '#fff', 'middle', 700); d.t(x+27.7*s, y+11.5*s, '14', 19, '#fff', 'middle', 700); d.t(x+19.7*s, y+29*s, 'A', 17, '#fff', 'middle', 700); d.t(x+35.7*s, y+29*s, 'F', 17, '#fff', 'middle', 700)
    for j, l in enumerate(('Seen from above. Row A faces the jacks.', 'Put insulating tape under the board, then foam', 'tape to hold it about 2 mm above the floor.', 'Glue the jacks to the end wall and pack under', 'them. Their height is set by the wall holes.')): d.t(1232, 648+j*28, l, 19, SUB)
    d.save('protoboard-fit')
if __name__ == '__main__' and sys.argv[1] == 'check': check(sys.argv[2])
if __name__ == '__main__' and sys.argv[1] == 'draw': draw(sys.argv[2])
