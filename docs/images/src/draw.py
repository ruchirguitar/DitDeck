"""Line drawings for DitDeck, as SVG. Nets and pad positions follow hardware/pcb/kicad.
Usage: python3 draw.py RENDER_DIR SCREEN_DIR OUT_DIR
RENDER_DIR holds the render_3d.py output, SCREEN_DIR the firmware screens (sTHEME-PAGE.png)."""
import base64, json, os, sys
from html import escape
RD, SD, OUT = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
INK, SUB, BG, CARD, LINE = '#13202C', '#5A6B7B', '#F4F7FA', '#FFFFFF', '#CBD5DF'
TEAL, RED, AMB, GRN, BLU, GRY = '#0B8F9C', '#D23B34', '#D98A10', '#23915A', '#2A66D4', '#8A97A4'
NET = {'3V3': RED, 'GND': '#1B242D', 'DIT': AMB, 'DAH': BLU, 'IO27': GRN, 'KEY': '#8A3FC2', 'NC': GRY}
class S:
    def __init__(s, w, h, bg=BG): s.w, s.h = w, h; s.o = [f'<rect width="{w}" height="{h}" fill="{bg}"/>'] if bg else []
    def a(s, x): s.o.append(x); return s
    def rect(s, x, y, w, h, f=CARD, st=LINE, sw=2, r=10, extra=''): return s.a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{st}" stroke-width="{sw}" {extra}/>')
    def circ(s, x, y, r, f=CARD, st=INK, sw=2): return s.a(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{st}" stroke-width="{sw}"/>')
    def path(s, d, c=INK, sw=3, f='none', extra=''): return s.a(f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>')
    def line(s, *p, c=INK, sw=3, extra=''): return s.path('M' + ' L'.join(f'{x} {y}' for x, y in p), c, sw, extra=extra)
    def t(s, x, y, tx, z=20, c=INK, an='start', w=500, extra=''): return s.a(f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" text-anchor="{an}" font-weight="{w}" {extra}>{escape(str(tx))}</text>')
    def img(s, f, x, y, w, h, extra=''): b = base64.b64encode(open(f, 'rb').read()).decode(); return s.a(f'<image href="data:image/png;base64,{b}" x="{x}" y="{y}" width="{w}" height="{h}" {extra}/>')
    def head(s, title, sub): s.t(60, 74, title, 40, w=700); s.t(60, 110, sub, 21, SUB); return s
    def save(s, n): open(os.path.join(OUT, n+'.svg'), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}" font-family="Avenir Next, Inter, Helvetica, Arial, sans-serif">' + ''.join(s.o) + '</svg>')
def gnd(d, x, y): d.line((x, y), (x, y+16)); [d.line((x-w, y+16+i*8), (x+w, y+16+i*8)) for i, w in enumerate((18, 11, 4))]
def vcc(d, x, y): d.line((x, y), (x, y-22), c=RED); d.line((x-16, y-22), (x+16, y-22), c=RED, sw=4); d.t(x, y-34, '+3V3', 19, RED, 'middle', 700)
def dot(d, x, y, c=INK): d.circ(x, y, 5.5, c, c, 0)
def res_v(d, x, y0, y1, ref, val):
    m = (y0+y1)/2; d.line((x, y0), (x, m-34)); d.line((x, m+34), (x, y1)); d.rect(x-12, m-34, 24, 68, CARD, INK, 3, 2); d.t(x+24, m-4, ref, 21, w=700); d.t(x+24, m+20, val, 19, SUB)
def cap_v(d, x, y0, y1, ref, val):
    m = (y0+y1)/2; d.line((x, y0), (x, m-7)); d.line((x, m+7), (x, y1)); d.line((x-22, m-7), (x+22, m-7), sw=4); d.line((x-22, m+7), (x+22, m+7), sw=4); d.t(x+32, m-2, ref, 21, w=700); d.t(x+32, m+22, val, 19, SUB)
def hop(d, x, y0, y1, yh, c=INK): d.path(f'M{x} {y0} V{yh-9} A9 9 0 0 1 {x} {yh+9} V{y1}', c)
def conn(d, x, y, ref, name, pins, side):   # pins 80 px apart from y
    d.rect(x, y-42, 120, 324, '#EAF6F7', TEAL, 3, 8); d.t(x+60, y-78, ref, 24, INK, 'middle', 700); d.t(x+60, y-54, name, 17, SUB, 'middle')
    for i, p in enumerate(pins):
        px = x if side < 0 else x+120; d.circ(px, y+80*i, 8, CARD, TEAL, 3); d.t(x+60, y+80*i+7, f'{i+1}  {p}' if side < 0 else f'{p}  {i+1}', 19, an='middle', w=600)
def jack(d, x, y, ref, name, side, labels):  # contacts at y, y+80, y+160
    d.rect(x, y-50, 130, 260, CARD, INK, 3, 10); d.t(x+65, y-84, ref, 24, INK, 'middle', 700); d.t(x+65, y-60, name, 17, SUB, 'middle')
    for i, l in enumerate(labels):
        px = x+130 if side > 0 else x; d.circ(px, y+80*i, 8, CARD, INK, 3); d.t(x+65, y+80*i+7, l, 19, an='middle', w=600)
def schematic():
    d = S(1800, 900).head('Keyer board schematic', 'Board v1.0. Same nets as hardware/pcb/kicad/CYD_Keyer.kicad_sch'); Y = 420
    d.rect(900, 230, 420, 520, 'none', TEAL, 2, 18, 'stroke-dasharray="9 8"'); d.t(1110, 222, 'cables to the CYD', 20, TEAL, 'middle', 700)
    jack(d, 80, Y, 'J1  PADDLE', '3.5 mm stereo jack', 1, ['Ring', 'Tip', 'Sleeve'])
    conn(d, 930, Y-80, 'J4', 'to CYD P3', ['IO21', 'DAH', 'DIT', 'GND'], -1); conn(d, 1170, Y-80, 'J6', 'to CYD CN1', ['3V3', 'IO27', 'NC', 'GND'], 1)
    d.line((218, Y), (922, Y), c=BLU, sw=4); d.line((218, Y+80), (922, Y+80), c=AMB, sw=4); d.t(250, Y-12, 'DAH  (IO22)', 19, BLU, w=700); d.t(250, Y+68, 'DIT  (IO35)', 19, AMB, w=700)
    d.line((218, Y+160), (250, Y+160)); gnd(d, 250, Y+160); d.line((922, Y+160), (880, Y+160)); gnd(d, 880, Y+160); d.line((922, Y-80), (880, Y-80), c=GRY); d.t(868, Y-74, 'not used', 17, GRY, 'end')
    vcc(d, 430, 270); res_v(d, 430, 270, Y, 'R2', '10 k'); dot(d, 430, Y, BLU); vcc(d, 540, 270); res_v(d, 540, 270, Y-10, 'R1', '10 k'); hop(d, 540, Y-10, Y+80, Y); dot(d, 540, Y+80, AMB)
    cap_v(d, 610, Y+80, Y+230, 'C1', '100 nF'); dot(d, 610, Y+80, AMB); gnd(d, 610, Y+230); hop(d, 740, Y, Y+90, Y+80); cap_v(d, 740, Y+90, Y+230, 'C2', '100 nF'); dot(d, 740, Y, BLU); gnd(d, 740, Y+230)
    d.line((1298, Y-80), (1362, Y-80), c=RED); vcc(d, 1362, Y-80); d.line((1298, Y+80), (1335, Y+80), c=GRY); d.t(1343, Y+86, 'not used', 17, GRY); d.line((1298, Y+160), (1345, Y+160)); gnd(d, 1345, Y+160)
    d.line((1298, Y), (1350, Y), c=GRN, sw=4); d.rect(1350, Y-12, 68, 24, CARD, INK, 3, 2); d.t(1384, Y-24, 'R3  470 Ω', 20, an='middle', w=700); d.line((1418, Y), (1452, Y), c=GRN, sw=4)
    d.rect(1452, Y-36, 124, 156, CARD, INK, 3, 8); d.t(1514, Y-76, 'U1  PC817', 22, an='middle', w=700); d.t(1514, Y-52, 'optocoupler', 17, SUB, 'middle')
    d.line((1452, Y), (1484, Y), (1484, Y+30)); d.line((1452, Y+80), (1484, Y+80), (1484, Y+52)); d.path(f'M1470 {Y+30} H1498 L1484 {Y+52} Z', INK, 2.5, INK); d.line((1470, Y+52), (1498, Y+52))
    for k in (0, 12): d.path(f'M1504 {Y+34+k} h16 m-6 -4 l6 4 l-6 4', TEAL, 2.5)
    d.line((1534, Y+20), (1534, Y+62), sw=5); d.line((1534, Y+32), (1556, Y+14), (1556, Y), (1576, Y)); d.line((1534, Y+50), (1556, Y+68), (1556, Y+80), (1576, Y+80)); d.path(f'M1556 {Y+68} l-13 -3 l7 -9 Z', INK, 1, INK)
    for px, py, n, an in ((1446, Y-10, 1, 'end'), (1446, Y+72, 2, 'end'), (1582, Y+72, 3, 'start'), (1582, Y-10, 4, 'start')): d.t(px, py, n, 15, SUB, an)
    d.line((1452, Y+80), (1430, Y+80), (1430, Y+160)); gnd(d, 1430, Y+160)
    d.line((1514, Y-116), (1514, Y-100), c=RED, sw=2.5); d.path(f'M1514 {Y+126} V{Y+330}', RED, 2.5, extra='stroke-dasharray="10 8"'); d.t(1500, Y+318, 'CYD side', 18, SUB, 'end'); d.t(1528, Y+318, 'radio side, isolated', 18, SUB)
    d.rect(1650, Y-50, 110, 260, CARD, INK, 3, 10); d.t(1705, Y-84, 'J2  KEY OUT', 24, INK, 'middle', 700); d.t(1705, Y-60, '3.5 mm stereo jack', 17, SUB, 'middle')
    for i, l in enumerate(('Tip', 'Sleeve', 'Ring n/c')): d.circ(1650, Y+80*i, 8, CARD, INK, 3); d.t(1710, Y+80*i+7, l, 19, an='middle', w=600)
    d.line((1576, Y), (1642, Y), c=NET['KEY'], sw=4); d.line((1576, Y+80), (1642, Y+80), c=NET['KEY'], sw=4)
    d.t(60, 800, 'J3 and J5 (small 1.25 mm sockets) connect in parallel with J4 and J6. Fit one pair only.', 20, SUB); d.t(60, 830, 'A small bump where two lines cross means they do not connect. A dot means they do.', 20, SUB); d.t(60, 860, 'The jacks’ internal switch contacts are not connected.', 20, SUB)
    d.save('schematic')
def cyd_back(d, x, y, s, hot=()):            # rear view, USB on the left. positions in mm
    P = lambda u, v: (x+u*s, y+v*s); d.rect(x, y, 86*s, 50*s, '#123A5C', '#0A2740', 3, 14)
    for u, v in ((3.5, 3.5), (82.5, 3.5), (3.5, 46.5), (82.5, 46.5)): d.circ(*P(u, v), 1.6*s, BG, '#C9A24A', 4)
    def part(u, v, w, h, f, tx='', c='#fff', z=15, r=4): X, Y = P(u, v); d.rect(X, Y, w*s, h*s, f, '#00000055', 1.5, r); tx and d.t(X+w*s/2, Y+h*s/2+z*.36, tx, z, c, 'middle', 700)
    part(-1.5, 10, 6, 9, '#E9E7DF', 'P1', INK); part(-1.5, 22, 8, 9.5, '#C9CED3', 'USB-C', INK, 14); part(-1.5, 33.5, 7, 8, '#C9CED3', 'micro', INK, 14)
    part(25, -1, 8, 5.5, '#E9E7DF', 'P4', INK); part(32, 37, 15, 13.5, '#B9C0C7', 'microSD', INK, 17); part(60, 17, 26, 17.5, '#C9CED3', 'ESP32', INK, 24); part(80, 17, 6, 17.5, '#1B242D')
    part(68.5, 4, 4, 5, '#D9DDE1', 'BOOT', INK, 10); part(74.5, 4, 4, 5, '#D9DDE1', 'RST', INK, 10)
    return P
def pins4(d, cx, y, name, pins, cols, below=True):
    d.rect(cx-58, y-22, 116, 44, '#F2F0E8', '#9A9684', 2, 5); d.t(cx, y-84, name, 19, '#fff', 'middle', 700); out = []
    for i, (p, c) in enumerate(zip(pins, cols)): px = cx-39+26*i; d.circ(px, y, 7, c, INK, 1.5); out.append((px, y))
    return out
def board2d(d, x, y, s):
    J = json.load(open(HERE+'/pads.json')); d.rect(x, y, 35*s, 35.5*s, '#0B5F55', '#063C36', 3, 14); q = lambda a, b: (x+(a-108.5)*s, y+(b-100)*s)
    for ref, c in J.items():
        for p in c['pads']:
            X, Y = q(p['x'], p['y']); d.circ(X, Y, (.45 if ref in ('J3', 'J5') else .85)*s, '#E2B84D', '#8F6E1E', 1.2); d.circ(X, Y, (.22 if ref in ('J3', 'J5') else .42)*s, '#0A2A26', 'none', 0)
    def body(ref, w, h, f, tx, c=INK, z=16): X = sum(p['x'] for p in J[ref]['pads'])/len(J[ref]['pads']); Y = sum(p['y'] for p in J[ref]['pads'])/len(J[ref]['pads']); X, Y = q(X, Y); d.rect(X-w*s/2, Y-h*s/2, w*s, h*s, f, '#00000066', 1.5, 6); d.t(X, Y+z*.36, tx, z, c, 'middle', 700)
    body('R1', 2.6, 5.6, '#E3C08F', 'R1'); body('R2', 2.6, 5.6, '#E3C08F', 'R2'); body('R3', 5.6, 2.6, '#E3C08F', 'R3'); body('C1', 3.2, 1.9, '#E07A2A', 'C1', '#fff', 14); body('C2', 3.2, 1.9, '#E07A2A', 'C2', '#fff', 14); body('U1', 4.9, 5.6, '#1B242D', 'U1', '#fff')
    for jx, n in ((6.4, 'J1'), (19.7, 'J2')): d.rect(x+(jx-6)*s, y, 11.5*s, 14.2*s, '#20272E', '#000', 2, 6); d.rect(x+(jx-3)*s, y-3.55*s, 6*s, 3.55*s, '#C9CED3', INK, 2, 3); [d.line((x+(jx-3)*s, y-k*s), (x+(jx+3)*s, y-k*s), c='#8A97A4', sw=2) for k in (.6, 1.2, 1.8, 2.4, 3)]; d.t(x+jx*s, y+5*s, n, 22, '#fff', 'middle', 700)
    return lambda ref: [q(p['x'], p['y']) for p in sorted(J[ref]['pads'], key=lambda p: p['n'])]
def plug(d, x, y, cols, labels, vertical=True):   # 3.5 mm plug pointing down, tip at y
    w = 30; seg = [(0, 30, cols[0]), (36, 26, cols[1]), (68, 40, cols[2])]
    for o, h, c in seg: d.rect(x-w/2, y-o-h, w, h, c, INK, 2, 6)
    d.rect(x-24, y-196, 48, 86, '#2A333C', INK, 2, 10); d.path(f'M{x} {y-196} v-40', '#2A333C', 12)
def wiring():
    d = S(1800, 1240).head('Complete wiring', 'CYD seen from the back, USB sockets on the left. Match the pin names printed on the board, not wire colours.')
    d.circ(350, 210, 52, '#2F8F8A', INK, 4); d.circ(350, 210, 20, '#C9CED3', INK, 2); d.t(420, 200, 'Speaker', 24, w=700); d.t(420, 228, '8 Ω, 40 mm, on P4', 19, SUB); d.line((340, 262), (340, 392), c=RED, sw=4); d.line((360, 262), (360, 392), sw=4)
    P = cyd_back(d, 90, 390, 9); d.t(90+43*9, 390+23*9, 'CYD', 30, '#fff', 'middle', 700); d.t(90+43*9, 390+26.5*9, 'ESP32-2432S028R', 17, '#BFD3E4', 'middle')
    a = pins4(d, 90+55*9, 818, 'CN1', 0 or '1234', [RED, GRN, '#fff', INK]); b = pins4(d, 90+70*9, 818, 'P3', '1234', ['#fff', BLU, AMB, INK])
    for (px, py), n in zip(a+b, ('3V3', 'IO27', 'IO22', 'GND', 'IO21', 'IO22', 'IO35', 'GND')): d.a(f'<text transform="translate({px+5} {py-29}) rotate(-90)" font-size="15" font-weight="700" fill="#fff">{n}</text>')
    bx, by, s = 1130, 400, 15; pad = board2d(d, bx, by, s); j4, j6 = pad('J4'), pad('J6')
    for (px, py), n in zip(j4+j6, ('21', 'DAH', 'DIT', 'GND', '3V3', '27', 'NC', 'GND')): d.t(px, py-22, n, 13, '#fff', 'middle', 700)
    d.t(bx-24, by+260, 'Keyer board', 24, an='end', w=700); d.t(bx-24, by+288, 'parts side up', 19, SUB, 'end')
    lanes = [(a[0], j6[0], RED), (a[1], j6[1], GRN), (a[3], j6[3], NET['GND']), (b[1], j4[1], BLU), (b[2], j4[2], AMB), (b[3], j4[3], NET['GND'])]
    for i, ((x0, y0), (x1, y1), c) in enumerate(lanes):
        L = 1180-26*i; d.path(f'M{x0} {y0+7} V{L-12} Q{x0} {L} {x0+12} {L} H{x1-12} Q{x1} {L} {x1} {L-12} V{y1+10}', CARD, 9); d.path(f'M{x0} {y0+7} V{L-12} Q{x0} {L} {x0+12} {L} H{x1-12} Q{x1} {L} {x1} {L-12} V{y1+10}', c, 5)
    for jx, cols in ((6.4, (AMB, BLU, '#C9CED3')), (19.7, (NET['KEY'], '#E5E9ED', '#C9CED3'))): plug(d, bx+jx*s, by-3.5*s-14, cols, ())
    d.t(bx+6.4*s-40, 190, 'Paddle', 24, an='end', w=700); d.t(bx+6.4*s-40, 218, 'tip dit, ring dah', 19, SUB, 'end'); d.t(bx+6.4*s-40, 243, 'sleeve ground', 19, SUB, 'end')
    d.t(bx+19.7*s+44, 190, 'Radio KEY input', 24, w=700); d.t(bx+19.7*s+44, 218, 'tip key line', 19, SUB); d.t(bx+19.7*s+44, 243, 'sleeve radio ground', 19, SUB)
    for px, py in (a[2], b[0]): d.line((px, py+7), (px, 905), c=CARD, sw=9); d.line((px, py+7), (px, 905), c=GRY, sw=5); d.rect(px-7, 900, 14, 30, GRY, INK, 1.5, 5)
    d.line((60, 954), (100, 954), c=GRY, sw=5); d.rect(98, 947, 28, 14, GRY, INK, 1.5, 5); d.t(140, 961, 'Two spare wires, not used', 20, w=700)
    d.t(60, 994, 'CN1  IO22:  same signal as P3 IO22', 18, SUB); d.t(60, 1020, 'P3  IO21:  screen backlight', 18, SUB); d.t(60, 1046, 'Cut them short and insulate the ends.', 18, SUB)
    d.save('wiring')
def plugs():
    d = S(1800, 760).head('Plugs and keys', '3.5 mm stereo plugs. Swap dit and dah in Settings > Keyer if your paddle feels reversed.')
    for i, (ttl, sub, L) in enumerate((('Iambic paddle', 'PADDLE jack', (('Tip', 'Dit', AMB), ('Ring', 'Dah', BLU), ('Sleeve', 'Ground', '#56636F'))),
        ('Straight key', 'PADDLE jack, keyer mode set to Manual', (('Tip', 'Key', AMB), ('Ring', 'Not used', '#D5DBE1'), ('Sleeve', 'Ground', '#56636F'))),
        ('Radio', 'KEY OUT jack, radio set to straight key', (('Tip', 'Key line', NET['KEY']), ('Ring', 'Not used', '#D5DBE1'), ('Sleeve', 'Radio ground', '#56636F'))))):
        x = 60+i*570; d.rect(x, 150, 540, 550, CARD, LINE, 2, 20); d.t(x+32, 200, ttl, 30, w=700); d.t(x+32, 230, sub, 18, SUB); cx = x+150
        d.path(f'M{cx} 262 v40', '#2A333C', 22); d.rect(cx-46, 296, 92, 150, '#2A333C', INK, 2, 16)
        for (n, w, c), y, h in zip(reversed(L), (450, 536, 588), (80, 46, 56)):
            d.rect(cx-27, y, 54, h, c, INK, 2.5, 8 if n != 'Tip' else 20); my = y+h/2; d.line((cx+36, my), (x+262, my), c=LINE, sw=2.5); d.t(x+274, my-2, w, 25, w=700); d.t(x+274, my+22, n, 17, SUB)
    d.save('plugs')
def rtc():
    d = S(1800, 900).head('Optional DS3231 clock module', 'Keeps UTC with the power off. Needs two parts removed from the CYD, so skip it unless you want it. We have not built this option.')
    d.rect(80, 200, 380, 500, '#1D4E89', '#0D2B4E', 3, 18); d.t(270, 260, 'DS3231 module', 28, '#fff', 'middle', 700); d.circ(270, 340, 48, '#C9CED3', INK, 3); d.t(270, 347, 'backup cell', 15, INK, 'middle', 600)
    d.rect(1120, 200, 600, 500, '#123A5C', '#0A2740', 3, 18); d.t(1420, 260, 'CYD', 28, '#fff', 'middle', 700)
    for i, (n, m, c, w) in enumerate((('VCC', '3.3 V', RED, 'CN1 3V3'), ('GND', 'GND', '#1B242D', 'CN1 GND'), ('SDA', 'IO16', BLU, 'ESP32 module pin 27'), ('SCL', 'IO17', GRN, 'ESP32 module pin 28'))):
        y = 440+i*68; d.circ(460, y, 11, '#E2B84D', INK, 2); d.t(434, y+8, n, 24, '#fff', 'end', 700); d.circ(1120, y, 11, '#E2B84D', INK, 2); d.t(1146, y+8, m, 24, '#fff', w=700); d.t(1240, y+8, w, 20, '#BFD3E4'); d.line((472, y), (1108, y), c=c, sw=6)
    d.rect(560, 170, 460, 210, '#FFF6E3', AMB, 2.5, 14); d.t(590, 212, 'Before you solder', 24, w=700)
    for i, x in enumerate(('Remove R16 and R20 on the CYD.', 'Do not bridge their pads.', 'IO16 and IO17 also drive the RGB LED,', 'so some LED colours stop working.', 'Check every point with a meter.')): d.t(590, 244+i*27, x, 19)
    d.t(80, 770, 'Part positions differ between CYD revisions. Find IO16 and IO17 by continuity to the ESP32 module pins before soldering.', 20, SUB); d.t(80, 800, 'Use a module rated for 3.3 V. Change based on the RTC notes by IW1RMM.', 20, SUB); d.save('rtc')
def battery():
    d = S(1800, 780).head('Battery option: design only, not built', 'Nobody has built or tested this yet. Treat it as a starting point, not as instructions.')
    B = lambda x, w, t1, t2, c: (d.rect(x, 300, w, 210, CARD, c, 4, 18), d.t(x+w/2, 392, t1, 26, an='middle', w=700), d.t(x+w/2, 424, t2, 18, SUB, 'middle'))
    B(80, 280, 'LiPo cell', 'flat, with protection', AMB); B(620, 300, 'Charger + 5 V boost', 'USB-C charging board', TEAL); B(1400, 320, 'CYD', 'VIN and GND on P1', BLU)
    d.line((360, 350), (430, 350), c=RED, sw=6); d.rect(430, 334, 90, 32, CARD, INK, 3, 5); d.t(475, 322, '2 A fuse', 18, an='middle', w=700); d.line((520, 350), (620, 350), c=RED, sw=6); d.line((360, 460), (620, 460), sw=6); d.t(610, 340, 'B+', 18, RED, 'end', 700); d.t(610, 450, 'B−', 18, INK, 'end', 700)
    d.line((920, 350), (1100, 350), c=RED, sw=6); d.circ(1108, 350, 8); d.line((1112, 344), (1186, 312), sw=6); d.circ(1196, 350, 8); d.line((1204, 350), (1400, 350), c=RED, sw=6); d.t(1150, 296, 'on/off switch', 18, an='middle', w=700); d.line((920, 460), (1400, 460), sw=6); d.t(932, 340, '5 V +', 18, RED, w=700); d.t(932, 450, '5 V −', 18, w=700); d.t(1390, 340, 'VIN', 18, RED, 'end', 700); d.t(1390, 450, 'GND', 18, INK, 'end', 700)
    d.rect(80, 570, 1640, 150, '#FDECEB', RED, 2.5, 14)
    for i, x in enumerate(('A LiPo cell can catch fire if it is shorted, squeezed or wired backwards. Never charge an untested build unattended.', 'Do not feed the CYD from the battery board and its own USB socket at the same time until backfeeding has been checked.', 'The matching case is a draft. It has not been printed or fitted.')): d.t(110, 614+i*34, x, 20, w=600 if i == 0 else 500)
    d.save('battery-option')
def callout(n, title, sub, labels, w, h, iw, ih, ix, iy, lx=60, rx=None, top=170, bottom=None):
    """Labels: key -> (side, title, detail). Rows are spread out and sorted to keep leaders from crossing."""
    d = S(w, h).head(title, sub); d.img(f'{RD}/{n}.png', ix, iy, iw, ih); A = json.load(open(f'{RD}/{n}.json')); bottom = bottom or h-60
    fixed = {v[1]: v[3] for v in labels.values() if len(v) > 3}
    for side in 'LR':
        L = sorted(((ix+A[k][0]*iw, iy+A[k][1]*ih, t, s) for k, (sd, t, s, *_) in labels.items() if sd == side), key=lambda q: fixed.get(q[2], q[1]))
        ys = [max(top, min(bottom, fixed.get(q[2], q[1]))) for q in L]
        for _ in range(200):
            for i in range(len(ys)-1):
                g = 82-(ys[i+1]-ys[i])
                if g > 0: ys[i] -= g/2; ys[i+1] += g/2
            ys = [max(top, min(bottom, y)) for y in ys]
        for (ax, ay, t, s), y in zip(L, ys):
            x = lx if side == 'L' else rx; ex = x+250 if side == 'L' else x-14; k = 34 if side == 'L' else -34
            pts = ((ex, y), (ex+k, y), (ax, ay)); d.line(*pts, c='#FFFFFF', sw=6, extra='opacity=".75"'); d.line(*pts, c=TEAL, sw=2.6); d.circ(ax, ay, 7, TEAL, '#fff', 2.5)
            d.t(x if side == 'R' else x+240, y-2, t, 24, an='start' if side == 'R' else 'end', w=700); d.t(x if side == 'R' else x+240, y+24, s, 17, SUB, 'start' if side == 'R' else 'end')
    return d
def renders():
    callout('board', 'Keyer board', 'All parts sit on the side with the white text. Board size 35 x 35.5 mm.', dict(J1=('L', 'J1  PADDLE', 'paddle or straight key'), R2=('L', 'R2  10 k', 'dah pull-up'), C2=('L', 'C2  100 nF', 'dah filter'), C1=('L', 'C1  100 nF', 'dit filter'), J4=('L', 'J4', 'wires to P3, or use J3'), J6=('L', 'J6', 'wires to CN1, or use J5'),
        J2=('R', 'J2  KEY OUT', 'to the radio'), R1=('R', 'R1  10 k', 'dit pull-up'), R3=('R', 'R3  470 Ω', 'optocoupler current'), U1=('R', 'U1  PC817', 'isolates the radio')), 1800, 1180, 1690, 1220, 60, 20, 40, 1520).save('board-3d')
    callout('exploded', 'What goes where', 'Case, screen board, keyer board and speaker, from top to bottom.', dict(front=('R', 'Case front', '3D printed'), screen=('L', 'Touchscreen', '2.8 inch, part of the CYD'), cyd=('R', 'CYD board', 'ESP32-2432S028R'), cap=('R', 'Speaker ring', '3D printed'), spk=('R', 'Speaker', '40 mm, 8 Ω'), board=('L', 'Keyer board', 'DitDeck PCB v1.0'), jacks=('L', 'Paddle and key jacks', 'PJ-324M0'), rear=('R', 'Case back', '3D printed')), 1800, 1270, 1260, 1260, 260, 20, 40, 1530).save('exploded')
    callout('inside', 'Inside the case back', 'The two jacks line up with the holes in the end wall. Cables to the CYD are left out.', dict(paddle=('L', 'PADDLE jack', 'J1'), key=('L', 'KEY OUT jack', 'J2'), board=('R', 'Keyer board', 'text side up', 300), spk=('R', 'Speaker', 'faces the grille', 640), cap=('R', 'Speaker ring', 'holds the speaker', 500)), 1800, 1060, 1440, 960, 180, 100, 40, 1550).save('inside')
def steps():
    d = S(1800, 1240).head('Assembly in five steps', 'Solder the lowest parts first. Parts go on the text side, solder on the other side.')
    for i, (a, b, c) in enumerate((('Resistors', 'R1 and R2 = 10 k, R3 = 470 Ω', 'Either way round is fine.'), ('Capacitors', 'C1, C2 = 100 nF, marked 104', 'Either way round is fine.'), ('Optocoupler', 'U1 = PC817', 'Dot at the square pad, notch towards R3.'), ('Jacks', 'J1, J2 = PJ-324M0', 'Openings face out over the board edge.'), ('Wires', 'J4 to P3, J6 to CN1', 'Match pin names. Check with a meter.'))):
        x, y = 60+(i % 3)*570, 150+(i//3)*530; d.rect(x, y, 540, 500, CARD, LINE, 2, 20); d.img(f'{RD}/step{i+1}.png', x+6, y-32, 529, 414); d.rect(x+2, y+364, 536, 40, CARD, CARD, 0, 0); d.circ(x+46, y+400, 24, TEAL, TEAL, 0); d.t(x+46, y+409, i+1, 26, '#fff', 'middle', 700); d.t(x+86, y+402, a, 27, w=700); d.t(x+86, y+432, b, 19); d.t(x+86, y+460, c, 18, SUB)
    d.rect(1200, 680, 540, 500, '#E9F6F7', TEAL, 2, 20); d.t(1234, 734, 'Before power', 27, w=700)
    for i, x in enumerate(('Use a meter with nothing plugged in.', '', '3V3 to GND:  no beep', 'DIT to GND:  no beep', 'DAH to GND:  no beep', '3V3 to DIT:  about 10 kΩ', '3V3 to DAH:  about 10 kΩ', '', 'If one is wrong, stop and look for', 'a solder bridge or a swapped wire.')): d.t(1234, 778+i*36, x, 21, INK if ':' in x else SUB, w=600 if ':' in x else 500)
    d.save('assembly-steps')
def screen(d, f, x, y, w, r=14):
    i = f'c{len(d.o)}'; h = w*.75; d.a(f'<clipPath id="{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>'); d.img(f'{SD}/{f}.png', x, y, w, h, f'clip-path="url(#{i})" style="image-rendering:auto"')
def screens():
    d = S(1800, 1010).head('The home screen', 'Rendered from the firmware with example text.'); X, Y, W = 460, 180, 880; k = W/320; d.rect(X-22, Y-22, W+44, W*.75+44, '#0A0F14', '#0A0F14', 0, 34); screen(d, 's0-0', X, Y, W, 6)
    k_ = lambda px, py: (X+px*k, Y+py*k)
    L = [('L', 207, 'Status', 'tap for send tools', [k_(5, 14)]), ('L', 318, 'Speed', '− and + change it, tap the number for timing', [k_(9, 50)]), ('L', 482, 'Transcript', 'three lines, tap for history', [k_(5, 110)]), ('L', 636, 'Favourites', 'tap to send, hold to edit', [k_(10, 166)]), ('L', 766, 'Menu', 'all other pages', [k_(8, 213)]),
         ('R', 146, 'Your callsign', 'tap to set it', [(X+160*k, 146), k_(160, 7)]), ('R', 226, 'Clock', 'UTC', [k_(316, 16)]), ('R', 401, 'Mode and pitch', 'tap for keyer settings and volume', [k_(262, 80.4), k_(247, 71)]), ('R', 766, 'STOP', 'stops everything that is sending', [k_(311, 213)]), ('R', 838, 'Log', 'new contact', [k_(180, 239), k_(163, 226)])]
    for side, y, t, s, pts in L:
        x, an = (400, 'end') if side == 'L' else (1400, 'start'); pts = [(x+(14 if side == 'L' else -14), y)]+pts; d.line(*pts, c='#0A0F14', sw=5); d.line(*pts, c='#19B8C6', sw=2.6); d.circ(*pts[-1], 7, '#19B8C6', '#fff', 2.5); d.t(x, y-2, t, 25, an=an, w=700); d.t(x, y+24, s, 17, SUB, an)
    d.save('home-screen')
    d = S(1800, 640).head('Three looks', 'Change them in Settings > Themes.')
    for i, n in enumerate(('Precision Instrument', 'Modern Minimal', 'Field Professional')): x = 60+i*570; d.rect(x-6, 144, 552, 417, '#0A0F14', '#0A0F14', 0, 20); screen(d, f's{i}-31', x, 150, 540); d.t(x+270, 602, n, 24, an='middle', w=700)
    d.save('themes')
    d = S(1800, 1420).head('Main pages', 'Rendered from the firmware with example text.')
    for i, (p, n) in enumerate(((1, 'Menu'), (2, 'Memories'), (8, 'Send tools'), (10, 'Contest'), (17, 'My Fist: touch practice'), (18, 'My Fist: your timing'), (15, 'Station and clock'), (16, 'SD player'), (12, 'Keyer settings'))): x, y = 60+(i % 3)*570, 150+(i//3)*425; d.rect(x+42, y-6, 456, 345, '#0A0F14', '#0A0F14', 0, 18); screen(d, f's0-{p}', x+48, y, 444); d.t(x+270, y+374, n, 23, an='middle', w=700)
    d.save('pages')
def banner():
    for name, w, h in (('banner', 1800, 760), ('social-preview', 1280, 640)):
        d = S(w, h, None); d.a(f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0B151E"/><stop offset="1" stop-color="#12303A"/></linearGradient><radialGradient id="h"><stop offset="0" stop-color="#1FA7B4" stop-opacity=".55"/><stop offset="1" stop-color="#1FA7B4" stop-opacity="0"/></radialGradient></defs><rect width="{w}" height="{h}" fill="url(#g)"/>'); f = h/760
        d.a(f'<ellipse cx="{w*.68}" cy="{h*.5}" rx="{w*.42}" ry="{h*.62}" fill="url(#h)"/>'); iw = 1230*f*(1 if w > 1500 else .92); d.a(f'<linearGradient id="k"><stop offset="0" stop-color="#000"/><stop offset=".16" stop-color="#fff"/></linearGradient><mask id="m" maskContentUnits="userSpaceOnUse"><rect x="{w-iw+20*f}" y="0" width="{iw}" height="{h}" fill="url(#k)"/></mask>'); d.img(f'{RD}/hero.png', w-iw+20*f, h*.5-iw*.3, iw, iw*.6, 'mask="url(#m)"')
        x = 80*f
        u = 11*f; cx = x
        for ch in '-.. .. -':       # DIT in Morse
            if ch == ' ': cx += 2*u; continue
            L = 3*u if ch == '-' else u; d.a(f'<rect x="{cx}" y="{190*f}" width="{L}" height="{u}" rx="{u/2}" fill="#4DE1EC"/>'); cx += L+u
        d.t(x-4*f, 330*f, 'DitDeck', 118*f, '#F4F9FC', w=700); d.t(x, 392*f, 'A touchscreen Morse keyer', 34*f, '#DCE8EF', w=600); d.t(x, 434*f, 'you can build at home', 34*f, '#DCE8EF', w=600); d.t(x, 510*f, 'ESP32 display board, open PCB, printed case', 22*f, '#8FB0BF'); d.t(x, 542*f, 'Based on the CW Encoder by IW1RMM and VK2IDL', 22*f, '#8FB0BF'); d.save(name)
which = sys.argv[4:] or ['schematic', 'wiring', 'plugs', 'rtc', 'battery', 'renders', 'steps', 'screens', 'banner']
for n in which: globals()[n]()
