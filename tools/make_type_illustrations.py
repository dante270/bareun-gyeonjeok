# -*- coding: utf-8 -*-
"""기준표 12유형 패널용 대표 참고 이미지(일러스트) 생성기.
- 8개 유형(공장·근생·목구조·올수리·리모델링·실내철거·해체신고·해체허가)의 SVG를 만든다.
- 나머지 4개 유형(창고·RC 근생·RC 주택·상가 인테리어)은 기존 assets/ref-*.jpg를 1200x800으로 줄여 쓴다.
- 렌더링: 이 환경엔 libcairo가 없어 CairoSVG 대신 Playwright(Chromium)로 SVG를 1536x1024로
  스크린샷한 뒤 PIL로 1200x800 JPEG(quality=86)로 저장한다 (assets/types/type-XX-*.jpg).
- 실행: python3 tools/make_type_illustrations.py  → assets/types/_svg_src/*.svg 생성
"""
import math

W, H = 1536, 1024

# ---- palette (사이트 팔레트: 아이보리·네이비·골드·웜그레이) ----
NAVY = "#1B2A4A"
NAVY2 = "#2E4057"
SLATE = "#4A5B6E"
STEEL = "#3C4B60"
STEEL_L = "#5A6B80"
CONC = "#CFC9BC"
CONC_D = "#B4AD9E"
CONC_L = "#E4DFD4"
WALL = "#F3F0E9"
WALL_D = "#DED8CB"
LINE = "#26364A"
GLASS = "#B8D0DE"
GLASS_D = "#8FB0C4"
GLASS_L = "#E2EEF4"
GOLD = "#BC9558"
GOLD_L = "#E2C48C"
WOOD = "#C79A64"
WOOD_D = "#A87A48"
WOOD_L = "#E0BE8E"
GREEN = "#7E9478"
GREEN_D = "#5E765C"
GREEN_L = "#A9BC9F"
ROOF = "#45505E"
ROOF_L = "#5E6B7B"
RUBBLE = "#BEB6A6"
RUBBLE_D = "#9C9484"
DUST = "#D9D3C7"
RED = "#C4664B"
AMBER = "#D08B3E"
AMBER_D = "#A9682A"

# 3D -> 2D (oblique/cabinet projection)
class Proj:
    def __init__(self, ox, oy, kx=0.55, ky=0.30):
        self.ox, self.oy, self.kx, self.ky = ox, oy, kx, ky
    def pt(self, x, y, z):
        return (self.ox + x + self.kx * y, self.oy - z - self.ky * y)


def pts(p, tri):
    return " ".join(f"{p.pt(*t)[0]:.1f},{p.pt(*t)[1]:.1f}" for t in tri)


def head(defs=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#DCE7F0"/><stop offset="0.55" stop-color="#EEF2F3"/><stop offset="1" stop-color="#F6F3EC"/>
  </linearGradient>
  <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#E6E0D4"/><stop offset="1" stop-color="#DCD5C7"/>
  </linearGradient>
  <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#D6E7F0"/><stop offset="0.55" stop-color="#A7C4D6"/><stop offset="1" stop-color="#8FB0C4"/>
  </linearGradient>
  <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#E9CFA6"/><stop offset="1" stop-color="#D6B484"/>
  </linearGradient>
  <radialGradient id="glow" cx="0.78" cy="0.12" r="0.5">
    <stop offset="0" stop-color="#FFF6DF" stop-opacity="0.9"/><stop offset="1" stop-color="#FFF6DF" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="haze" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0.55"/>
  </linearGradient>
  {defs}
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<rect width="{W}" height="{H}" fill="url(#glow)"/>
'''


def foot():
    return "</svg>"


def cloud(x, y, s=1.0, op=0.9):
    return (f'<g fill="#FFFFFF" opacity="{op}">'
            f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{90*s:.0f}" ry="{26*s:.0f}"/>'
            f'<ellipse cx="{x-52*s:.0f}" cy="{y+8*s:.0f}" rx="{54*s:.0f}" ry="{18*s:.0f}"/>'
            f'<ellipse cx="{x+40*s:.0f}" cy="{y+4*s:.0f}" rx="{50*s:.0f}" ry="{20*s:.0f}"/>'
            f'</g>')


def horizon(y=735, fade=True):
    # ground
    g = f'<rect x="0" y="{y}" width="{W}" height="{H-y}" fill="url(#ground)"/>'
    g += f'<rect x="0" y="{y}" width="{W}" height="3" fill="#CBC4B5" opacity="0.7"/>'
    return g


def shadow_ellipse(cx, cy, rx, ry, op=0.16):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#1B2A4A" opacity="{op}"/>'


def tree(x, y, s=1.0, c=GREEN, cd=GREEN_D):
    return (f'<g><rect x="{x-4*s:.0f}" y="{y-64*s:.0f}" width="{8*s:.0f}" height="{64*s:.0f}" fill="#7A6247"/>'
            f'<circle cx="{x:.0f}" cy="{y-96*s:.0f}" r="{36*s:.0f}" fill="{cd}"/>'
            f'<circle cx="{x-22*s:.0f}" cy="{y-80*s:.0f}" r="{26*s:.0f}" fill="{c}"/>'
            f'<circle cx="{x+24*s:.0f}" cy="{y-82*s:.0f}" r="{28*s:.0f}" fill="{c}"/>'
            f'<circle cx="{x+4*s:.0f}" cy="{y-112*s:.0f}" r="{24*s:.0f}" fill="{GREEN_L}" opacity="0.75"/></g>')


def bush(x, y, s=1.0, c=GREEN):
    return (f'<g><ellipse cx="{x-26*s:.0f}" cy="{y-10*s:.0f}" rx="{24*s:.0f}" ry="{16*s:.0f}" fill="{c}"/>'
            f'<ellipse cx="{x+22*s:.0f}" cy="{y-8*s:.0f}" rx="{26*s:.0f}" ry="{16*s:.0f}" fill="{GREEN_D}"/>'
            f'<ellipse cx="{x:.0f}" cy="{y-20*s:.0f}" rx="{30*s:.0f}" ry="{20*s:.0f}" fill="{GREEN_L}"/></g>')


def poly(ps, fill, stroke=LINE, sw=2.4, extra=""):
    return f'<polygon points="{ps}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'


def rect(x, y, w, h, fill, stroke=LINE, sw=2.4, rx=0, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def line(x1, y1, x2, y2, stroke=LINE, sw=2, extra=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" {extra}/>'


def window(x, y, w, h, sw=2.2, frame=LINE, mullions=1, sill=True):
    """평면 정면용 창: 유리 + 창틀 + 중간살"""
    s = rect(x, y, w, h, "url(#glass)", frame, sw)
    s += rect(x + w*0.12, y + h*0.10, w*0.30, h*0.26, GLASS_L, "none", 0, extra='opacity="0.65"')
    for i in range(1, mullions + 1):
        mx = x + w * i / (mullions + 1)
        s += line(mx, y, mx, y + h, frame, sw*0.85)
    if sill:
        s += rect(x - 4, y + h, w + 8, 6, WALL_D, frame, sw*0.8)
    return s


def box3d(p, x0, x1, y0, y1, z0, z1, c_front, c_side, c_top=None, sw=2.4, stroke=LINE):
    """직육면체: 보이는 면(윗면·오른쪽면·앞면)을 차례로 그림"""
    out = []
    if c_top is not None:
        out.append(poly(pts(p, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]), c_top, stroke, sw))
    out.append(poly(pts(p, [(x1, y1, z0), (x1, y0, z0), (x1, y0, z1), (x1, y1, z1)]), c_side, stroke, sw))
    out.append(poly(pts(p, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]), c_front, stroke, sw))
    return "".join(out)


def face_lines(p, x0, x1, y, z0, z1, step=46, stroke="#8B96A3", sw=1.2, op=0.55):
    """앞면 세로 줄눈(판넬 이음)"""
    out = []
    x = x0 + step
    while x < x1:
        a, b = p.pt(x, y, z0), p.pt(x, y, z1)
        out.append(line(a[0], a[1], b[0], b[1], stroke, sw, f'opacity="{op}"'))
        x += step
    return "".join(out)


def side_lines(p, x, y0, y1, z0, z1, step=46, stroke="#8B96A3", sw=1.2, op=0.5):
    out = []
    y = y0 + step
    while y < y1:
        a, b = p.pt(x, y, z0), p.pt(x, y, z1)
        out.append(line(a[0], a[1], b[0], b[1], stroke, sw, f'opacity="{op}"'))
        y += step
    return "".join(out)


def quad_face(p, coords, fill, stroke=LINE, sw=2.2):
    return poly(pts(p, coords), fill, stroke, sw)


# =====================================================================
# 02. 철골조 공장
# =====================================================================
def scene_factory():
    p = Proj(ox=95, oy=792)
    s = [head()]
    s.append(f'<rect x="0" y="640" width="{W}" height="120" fill="#F3F0E8" opacity="0.5"/>')
    s.append(cloud(1180, 150, 1.15, 0.85))
    s.append(cloud(320, 110, 0.8, 0.7))
    s.append(horizon(735))
    # 먼 공장 실루엣
    s.append(f'<rect x="0" y="640" width="330" height="95" fill="#DCE2E7" opacity="0.8"/>')
    s.append(f'<rect x="1280" y="620" width="256" height="115" fill="#D8DEE4" opacity="0.8"/>')

    # main hall: front x 90..930, depth 0..330, h 360; gable apex
    x0, x1, y1, h, apex = 90, 930, 330, 360, 520
    # ground shadow
    s.append(shadow_ellipse(560, 806, 560, 46, 0.12))
    # right side wall
    s.append(quad_face(p, [(x1, 0, 0), (x1, y1, 0), (x1, y1, h), (x1, 0, h)], "#D3D8DD", LINE, 2.4))
    s.append(side_lines(p, x1, 0, y1, 10, h - 8, 40, "#9AA5B1", 1.1, 0.55))
    # gable triangle (front)
    s.append(quad_face(p, [(x0, 0, 0), (x1, 0, 0), (x1, 0, h), (x0, 0, h)], "#E8EBEE", LINE, 2.4))
    s.append(poly(pts(p, [(x0, 0, h), (x1, 0, h), ((x0 + x1) / 2, 0, apex)]), "#EEF0F2", LINE, 2.4))
    # panel lines on front wall & gable
    s.append(face_lines(p, x0 + 8, x1 - 8, 0, 6, h, 42, "#A3ADB8", 1.1, 0.5))
    # roof projection (two planes + front roof edge)
    # ridge along depth: ridge from (mid,0,apex) to (mid,y1,apex)
    mid = (x0 + x1) / 2
    eave = 26
    s.append(quad_face(p, [(x0 - eave, 0, h - 6), (mid, 0, apex + 16), (mid, y1, apex + 16), (x0 - eave, y1, h - 6)], ROOF, LINE, 2.4))
    s.append(quad_face(p, [(x1 + eave, 0, h - 6), (mid, 0, apex + 16), (mid, y1, apex + 16), (x1 + eave, y1, h - 6)], ROOF_L, LINE, 2.4))
    # ridge & roof ribs
    a, b = p.pt(mid, 0, apex + 16), p.pt(mid, y1, apex + 16)
    s.append(line(a[0], a[1], b[0], b[1], LINE, 3))
    for i in range(1, 10):
        t = i / 10
        ry = y1 * t
        xa = x0 - eave + (mid - (x0 - eave)) * (t * 0.0)  # eave line is along depth at fixed x
        e1, r1 = p.pt(x0 - eave, ry, h - 6), p.pt(mid, ry, apex + 16)
        s.append(line(e1[0], e1[1], r1[0], r1[1], "#2F3A48", 1.2, 'opacity="0.55"'))
        e2 = p.pt(x1 + eave, ry, h - 6)
        s.append(line(e2[0], e2[1], r1[0], r1[1], "#46525F", 1.2, 'opacity="0.6"'))

    # interior opening: roll-up door (rolled half up)
    # door screen coords (front face): x 330..640, z 0..280
    dx0, dx1, dz1 = 330, 650, 286
    d = pts(p, [(dx0, 0, 0), (dx1, 0, 0), (dx1, 0, dz1), (dx0, 0, dz1)])
    s.append(poly(d, "#2A3747", LINE, 2.8))
    # interior: floor slab, H-beam columns and truss visible
    s.append(poly(pts(p, [(dx0 + 14, 26, 0), (dx1 - 14, 26, 0), (dx1 - 14, 26, dz1 - 8), (dx0 + 14, 26, dz1 - 8)]), "#3B4A5C", "none", 0))
    # inside columns (H beams)
    for cx in (dx0 + 70, dx0 + 190, dx1 - 70):
        a, b = p.pt(cx, 60, 0), p.pt(cx, 60, dz1 - 24)
        s.append(line(a[0], a[1], b[0], b[1], "#8FA3B5", 7))
        s.append(line(a[0], a[1], b[0], b[1], "#CBD8E2", 2))
    # truss line inside top
    t1, t2 = p.pt(dx0 + 20, 50, dz1 - 40), p.pt(dx1 - 20, 50, dz1 - 40)
    s.append(line(t1[0], t1[1], t2[0], t2[1], "#8FA3B5", 5))
    for i in range(1, 8):
        tx = dx0 + 20 + (dx1 - dx0 - 40) * i / 8
        a, b = p.pt(tx, 50, dz1 - 40), p.pt(tx, 50, dz1 - 70)
        s.append(line(a[0], a[1], b[0], b[1], "#8FA3B5", 3))
    # rolled shutter at top of door
    s.append(rect(p.pt(dx0, 0, dz1 - 34)[0], p.pt(dx0, 0, dz1 - 34)[1], p.pt(dx1, 0, 0)[0] - p.pt(dx0, 0, 0)[0], 34, "#C9CFD5", LINE, 2.2))
    for i in range(1, 3):
        yy = p.pt(dx0, 0, dz1 - 34)[1] + i * 11
        s.append(line(p.pt(dx0, 0, 0)[0], yy, p.pt(dx1, 0, 0)[0], yy, "#8B96A3", 1.2))
    # H-beam frame around the door opening: steel columns
    for cx in (dx0 - 12, dx1 + 12):
        a, b = p.pt(cx, 0, 0), p.pt(cx, 0, dz1 + 26)
        s.append(line(a[0], a[1], b[0], b[1], STEEL, 16))
        s.append(line(a[0] + 0, a[1], b[0] + 0, b[1], STEEL_L, 3))
    a, b = p.pt(dx0 - 22, 0, dz1 + 16), p.pt(dx1 + 22, 0, dz1 + 16)
    s.append(line(a[0], a[1], b[0], b[1], STEEL, 14))
    # small windows on front wall
    for wx in (130, 760):
        s.append(window(p.pt(wx, 0, 150)[0], p.pt(wx, 0, 150)[1] - 60, 92, 62, 2.0, mullions=1))
    # canopy over door
    s.append(quad_face(p, [(dx0 - 60, 0, dz1 + 58), (dx1 + 60, 0, dz1 + 58), (dx1 + 60, 70, dz1 + 58), (dx0 - 60, 70, dz1 + 58)], "#B9C0C8", LINE, 2.2))
    # office annex (right, small 2-storey)
    ax0, ax1, ay1 = 965, 1215, 200
    s.append(box3d(p, ax0, ax1, 40, ay1, 0, 190, "#EDEAE2", "#D5D0C4", "#E9E5DC", 2.4))
    s.append(box3d(p, ax0 - 14, ax1 + 14, 30, ay1 + 8, 190, 206, "#C8C2B4", "#ADA695", "#D9D4C8", 2.2))
    # annex windows (front face)
    for row_z in (58, 128):
        for col in range(3):
            wx = p.pt(ax0 + 24 + col * 74, 40, row_z)[0]
            wy = p.pt(ax0 + 24 + col * 74, 40, row_z)[1] - 44
            s.append(window(wx, wy, 56, 44, 1.8, mullions=1))
    # site: concrete apron
    s.append(poly(pts(p, [(20, -260, 0), (1180, -260, 0), (1330, 0, 0), (60, 0, 0)]), "#DCD6CA", "none", 0))
    s.append(poly(pts(p, [(20, -260, 0), (1180, -260, 0), (1330, 0, 0), (60, 0, 0)]), "none", "#C4BDAD", 2.4, 'stroke-dasharray="0"'))
    # expansion joints on apron
    for i in range(1, 6):
        t = i / 6
        a = p.pt(60 + (1330 - 60) * t, 0, 0)
        b = p.pt(20 + (1180 - 20) * t, -260, 0)
        s.append(line(a[0], a[1], b[0], b[1], "#C6BFB0", 1.6))
    # trees
    s.append(tree(58, 800, 1.25))
    s.append(tree(1470, 790, 0.9, GREEN, GREEN_D))
    s.append(bush(1420, 812, 1.0))
    s.append(bush(60, 830, 0.9))
    s.append(foot())
    return "".join(s)


# =====================================================================
# 03. 철골조 근생(상가)
# =====================================================================
def scene_commercial():
    p = Proj(ox=185, oy=800)
    s = [head()]
    s.append(cloud(250, 130, 1.0, 0.85))
    s.append(cloud(1300, 100, 0.8, 0.7))
    s.append(horizon(740))
    # 배경 건물 실루엣
    s.append(f'<rect x="1120" y="470" width="416" height="270" fill="#D7DDE3" opacity="0.85"/>')
    s.append(f'<rect x="0" y="520" width="215" height="220" fill="#D9DFE5" opacity="0.85"/>')

    x0, x1, d = 90, 800, 270
    h1, h2, par = 200, 420, 438
    s.append(shadow_ellipse(560, 806, 520, 40, 0.12))
    # side (right) wall
    s.append(quad_face(p, [(x1, 0, 0), (x1, d, 0), (x1, d, h2), (x1, 0, h2)], "#D8D3C7", LINE, 2.4))
    s.append(side_lines(p, x1, 0, d, 230, h2 - 14, 56, "#A9A293", 1.2, 0.55))
    # side windows (2nd floor)
    for yy in (60, 150):
        s.append(quad_face(p, [(x1, yy, 250), (x1, yy + 64, 250), (x1, yy + 64, 340), (x1, yy, 340)], "url(#glass)", LINE, 2.2))
    # front face
    s.append(quad_face(p, [(x0, 0, 0), (x1, 0, 0), (x1, 0, h2), (x0, 0, h2)], WALL, LINE, 2.4))
    # 2nd floor facade tint & panel lines
    s.append(quad_face(p, [(x0, 0, h1 + 12), (x1, 0, h1 + 12), (x1, 0, h2 - 16), (x0, 0, h2 - 16)], "#EFEAE0", LINE, 2.0))
    s.append(face_lines(p, x0 + 10, x1 - 10, 0, h1 + 24, h2 - 22, 62, "#B6AE9E", 1.2, 0.55))
    # parapet cap
    s.append(quad_face(p, [(x0 - 12, 0, h2 - 16), (x1 + 12, 0, h2 - 16), (x1 + 12, 0, h2), (x0 - 12, 0, h2)], "#C7BFB0", LINE, 2.4))
    # top roof surface
    s.append(quad_face(p, [(x0 - 12, 0, h2), (x1 + 12, 0, h2), (x1 + 12, d, h2), (x0 - 12, d, h2)], "#BEB6A6", LINE, 2.2))
    # steel columns (H-beam) at corners + center
    for cx in (x0, x1, (x0 + x1) // 2):
        a, b = p.pt(cx, 0, 0), p.pt(cx, 0, h2 - 6)
        s.append(line(a[0], a[1], b[0], b[1], STEEL, 14))
        s.append(line(a[0] - 2, a[1], b[0] - 2, b[1], STEEL_L, 3))
    # ground floor shopfront: glass band
    gx0, gx1, gz = x0 + 34, x1 - 34, 168
    s.append(quad_face(p, [(gx0, 0, 0), (gx1, 0, 0), (gx1, 0, gz), (gx0, 0, gz)], "url(#glass)", LINE, 2.6))
    # glass reflections (inside the glass band)
    s.append(quad_face(p, [(gx0 + 24, 0, gz * 0.50), (gx0 + 150, 0, gz * 0.50), (gx0 + 96, 0, gz * 0.92), (gx0 - 20 + 46, 0, gz * 0.92)], GLASS_L, "none", 0)[:-2] + ' opacity="0.5"/>')
    # mullions & door
    for i in range(1, 8):
        mx = gx0 + (gx1 - gx0) * i / 8
        a, b = p.pt(mx, 0, 0), p.pt(mx, 0, gz)
        s.append(line(a[0], a[1], b[0], b[1], LINE, 2.4))
    dxm = gx0 + (gx1 - gx0) * 0.5
    a, b = p.pt(dxm, 0, 0), p.pt(dxm, 0, gz)
    s.append(line(a[0], a[1], b[0], b[1], LINE, 4))
    # awning band (gold/charcoal)
    s.append(quad_face(p, [(x0 + 10, 0, gz + 16), (x1 - 10, 0, gz + 16), (x1 - 10, 0, gz + 54), (x0 + 10, 0, gz + 54)], "#33415A", LINE, 2.2))
    s.append(quad_face(p, [(x0 + 10, 0, gz + 16), (x1 - 10, 0, gz + 16), (x1 - 10, 0, gz + 24), (x0 + 10, 0, gz + 24)], GOLD, "none", 0)[:-2] + ' opacity="0.9"/>')
    # 2nd floor windows (between steel columns)
    for i in range(3):
        wx = x0 + 62 + i * 222
        if i == 1:
            wx += 40
        s.append(window(p.pt(wx, 0, 262)[0], p.pt(wx, 0, 262)[1] - 96, 148, 96, 2.4, mullions=2))
    # entrance step (front slab)
    s.append(quad_face(p, [(dxm - 96, 0, 0), (dxm + 120, 0, 0), (dxm + 120, -55, 0), (dxm - 96, -55, 0)], "#D2CBBD", LINE, 2.0))
    # outdoor AC units on side wall
    for yy in (200, 214):
        pass
    # sidewalk & road
    s.append(f'<rect x="0" y="800" width="{W}" height="70" fill="#D9D3C6"/>')
    s.append(line(0, 800, W, 800, "#C3BCAC", 2))
    s.append(f'<rect x="0" y="870" width="{W}" height="154" fill="#CDC8BC"/>')
    for i in range(1, 7):
        s.append(line(i * 256, 872, i * 256 - 60, 1024, "#C2BBAA", 2))
    # street tree & pole
    s.append(tree(1390, 810, 1.05))
    s.append(tree(60, 820, 0.95, GREEN, GREEN_D))
    s.append(foot())
    return "".join(s)


# =====================================================================
# 06. 경량목구조 단독·전원주택
# =====================================================================
def scene_woodhouse():
    p = Proj(ox=300, oy=800)
    s = [head()]
    s.append(cloud(1150, 140, 1.1, 0.85))
    s.append(cloud(300, 100, 0.8, 0.7))
    s.append(horizon(740))
    s.append(f'<rect x="0" y="600" width="{W}" height="140" fill="#DDE3E7" opacity="0.5"/>')
    s.append(tree(1400, 800, 1.3))
    s.append(tree(150, 812, 1.0, GREEN, GREEN_D))

    x0, x1, d = 110, 630, 290
    h = 310
    apex = 505
    mid = (x0 + x1) / 2
    f1 = 152  # 1층 높이
    s.append(shadow_ellipse(580, 806, 480, 40, 0.12))
    # right side wall (wood)
    s.append(quad_face(p, [(x1, 0, 0), (x1, d, 0), (x1, d, h), (x1, 0, h)], WOOD_D, LINE, 2.4))
    for z in range(30, 300, 30):
        a, b = p.pt(x1, 0, z), p.pt(x1, d, z)
        s.append(line(a[0], a[1], b[0], b[1], "#7E5C36", 1.2, 'opacity="0.45"'))
    # lower floor plaster + upper floor wood
    s.append(quad_face(p, [(x0, 0, 0), (x1, 0, 0), (x1, 0, f1), (x0, 0, f1)], "#EFE9DD", LINE, 2.4))
    s.append(quad_face(p, [(x0, 0, f1), (x1, 0, f1), (x1, 0, h), (x0, 0, h)], WOOD, LINE, 2.4))
    for z in range(f1 + 24, h - 6, 26):
        a, b = p.pt(x0 + 4, 0, z), p.pt(x1 - 4, 0, z)
        s.append(line(a[0], a[1], b[0], b[1], "#9C7342", 1.4, 'opacity="0.6"'))
    # front gable triangle
    s.append(poly(pts(p, [(x0, 0, h), (x1, 0, h), (mid, 0, apex)]), WOOD_L, LINE, 2.4))
    for i in range(1, 5):
        zz = h + (apex - h) * i / 5
        half = (x1 - x0) / 2 * (1 - i / 5)
        a, b = p.pt(mid - half + 6, 0, zz), p.pt(mid + half - 6, 0, zz)
        s.append(line(a[0], a[1], b[0], b[1], "#A9834F", 1.3, 'opacity="0.6"'))
    # roof planes (ridge along depth)
    eave = 34
    s.append(quad_face(p, [(x0 - eave, 0, h - 4), (mid, 0, apex + 10), (mid, d + 20, apex + 10), (x0 - eave, d + 20, h - 4)], ROOF, LINE, 2.6))
    s.append(quad_face(p, [(x1 + eave, 0, h - 4), (mid, 0, apex + 10), (mid, d + 20, apex + 10), (x1 + eave, d + 20, h - 4)], ROOF_L, LINE, 2.6))
    for i in range(1, 7):
        t = i / 7
        ry = (d + 20) * t
        e1, r1 = p.pt(x0 - eave, ry, h - 4), p.pt(mid, ry, apex + 10)
        s.append(line(e1[0], e1[1], r1[0], r1[1], "#2F3A48", 1.1, 'opacity="0.5"'))
        e2 = p.pt(x1 + eave, ry, h - 4)
        s.append(line(e2[0], e2[1], r1[0], r1[1], "#7A8796", 1.1, 'opacity="0.55"'))
    # 1층: 현관문(좌), 큰 창(중), 작은 창(우)
    def fw(rx, z, w, hh, mul=1, sill=True, sw=2.4):
        sx, sy = p.pt(x0 + rx, 0, z)
        return window(sx, sy - hh, w, hh, sw, mullions=mul, sill=sill)
    s.append(fw(46, 0, 104, 140, 0, False, 2.6))
    s.append(fw(206, 44, 260, 88, 2))
    # 2층 창
    s.append(fw(64, 196, 176, 74, 2))
    s.append(fw(288, 196, 170, 74, 2))
    # 현관 앞 계단·경로
    sx, sy = p.pt(x0 + 46, 0, 0)
    s.append(rect(sx - 12, sy, 132, 16, "#D8D1C3", LINE, 2.0, rx=2))
    s.append(poly(pts(p, [(x0 + 60, -110, 0), (x0 + 210, -110, 0), (x0 + 180, 0, 0), (x0 + 40, 0, 0)]), "#DBD4C6", LINE, 1.8))
    # 정원
    s.append(bush(1030, 802, 1.2))
    s.append(bush(1140, 808, 1.0, GREEN_D))
    s.append(bush(950, 814, 0.9, GREEN_L))
    s.append(foot())
    return "".join(s)


# =====================================================================
# 09. 리모델링·대수선·증축
# =====================================================================
def scene_remodel():
    p = Proj(ox=150, oy=800)
    s = [head()]
    s.append(cloud(300, 120, 0.95, 0.85))
    s.append(cloud(1250, 90, 0.8, 0.7))
    s.append(horizon(740))
    # background skyline
    s.append(f'<rect x="1260" y="520" width="276" height="220" fill="#D8DEE4" opacity="0.8"/>')
    s.append(f'<rect x="0" y="560" width="140" height="180" fill="#DAE0E6" opacity="0.8"/>')

    # tower crane (behind)
    mx = 1150
    s.append(rect(mx - 14, 170, 28, 630, "#D9A441", LINE, 2.2))
    for yy in range(200, 790, 46):
        s.append(line(mx - 14, yy, mx + 14, yy + 23, "#8F6A22", 1.6))
        s.append(line(mx + 14, yy, mx - 14, yy + 23, "#8F6A22", 1.6))
    s.append(rect(mx - 190, 120, 480, 22, "#E2B24E", LINE, 2.2))
    s.append(rect(mx - 260, 120, 76, 46, "#8E9AA6", LINE, 2.2))
    s.append(line(mx, 100, mx + 292, 130, LINE, 2.4))
    s.append(line(mx, 100, mx - 250, 130, LINE, 2.4))
    s.append(line(mx, 100, mx, 142, LINE, 4))
    # hanging cable & hook
    s.append(line(mx + 210, 142, mx + 210, 330, "#5F6B78", 2.2))
    s.append(rect(mx + 198, 330, 24, 20, "#D9A441", LINE, 2.0))

    # existing building (left)
    ex0, ex1, ed, eh = 40, 380, 250, 280
    s.append(shadow_ellipse(470, 806, 470, 40, 0.12))
    s.append(quad_face(p, [(ex1, 0, 0), (ex1, ed, 0), (ex1, ed, eh), (ex1, 0, eh)], "#CEC7B8", LINE, 2.4))
    s.append(quad_face(p, [(ex0, 0, 0), (ex1, 0, 0), (ex1, 0, eh), (ex0, 0, eh)], "#E5DFD3", LINE, 2.4))
    s.append(quad_face(p, [(ex0 - 10, 0, eh), (ex1 + 10, 0, eh), (ex1 + 10, ed, eh), (ex0 - 10, ed, eh)], "#BDB6A7", LINE, 2.2))
    for row in (0, 1):
        for col in range(2):
            wx = p.pt(ex0 + 40 + col * 160, 0, 70 + row * 120)[0]
            wy = p.pt(ex0 + 40 + col * 160, 0, 70 + row * 120)[1] - 76
            s.append(window(wx, wy, 100, 76, 2.2, mullions=1))

    # extension (right): steel frame upper, wall lower
    nx0, nx1, nd, nh, midz = 380, 720, 250, 410, 250
    s.append(quad_face(p, [(nx1, 0, 0), (nx1, nd, 0), (nx1, nd, midz), (nx1, 0, midz)], "#D5CFC2", LINE, 2.4))
    # side steel frame (upper)
    for zz in (midz, 330, nh):
        a, b = p.pt(nx1, 0, zz), p.pt(nx1, nd, zz)
        s.append(line(a[0], a[1], b[0], b[1], STEEL, 10))
    for yy in (0, nd // 2, nd):
        a, b = p.pt(nx1, yy, midz), p.pt(nx1, yy, nh)
        s.append(line(a[0], a[1], b[0], b[1], STEEL, 12))
    s.append(quad_face(p, [(nx0, 0, 0), (nx1, 0, 0), (nx1, 0, midz), (nx0, 0, midz)], "#EFEAE0", LINE, 2.4))
    # lower wall windows
    for col in range(2):
        wx = p.pt(nx0 + 46 + col * 160, 0, 70)[0]
        wy = p.pt(nx0 + 46 + col * 160, 0, 70)[1] - 78
        s.append(window(wx, wy, 112, 78, 2.2, mullions=1))
    # steel frame (upper z 250..410)
    zs = [midz, 330, nh]
    for cx in (nx0, nx0 + 113, nx0 + 226, nx1 - 2):
        a, b = p.pt(cx, 0, midz), p.pt(cx, 0, nh)
        s.append(line(a[0], a[1], b[0], b[1], STEEL, 14))
        s.append(line(a[0] - 2, a[1], b[0] - 2, b[1], STEEL_L, 3))
    for zz in zs:
        a, b = p.pt(nx0 - 4, 0, zz), p.pt(nx1 + 4, 0, zz)
        s.append(line(a[0], a[1], b[0], b[1], STEEL, 12))
    # diagonal brace
    a, b = p.pt(nx0 + 6, 0, midz + 8), p.pt(nx0 + 110, 0, 330 - 6)
    s.append(line(a[0], a[1], b[0], b[1], STEEL, 8))
    a, b = p.pt(nx0 + 226, 0, 330 - 6), p.pt(nx0 + 330, 0, midz + 8)
    s.append(line(a[0], a[1], b[0], b[1], STEEL_L, 8))
    # deck / working platform at z=330
    s.append(quad_face(p, [(nx0 - 18, -26, 330), (nx1 + 18, -26, 330), (nx1 + 18, 26, 330), (nx0 - 18, 26, 330)], "#C7A56A", LINE, 2.2))

    # scaffold in front of extension
    sx0, sx1 = nx0 - 26, nx1 + 26
    span = sx1 - sx0
    cols = [sx0 + span * i / 3 for i in range(4)]
    for zz in (84, 168, 252, 336, 420):
        a, b = p.pt(sx0, 0, zz), p.pt(sx1, 0, zz)
        s.append(line(a[0], a[1], b[0], b[1], "#7C8795", 4))
    for cx in cols:
        a, b = p.pt(cx, 0, 0), p.pt(cx, 0, 424)
        s.append(line(a[0], a[1], b[0], b[1], "#7C8795", 5))
    # cross braces per bay
    for i in range(3):
        a, b = p.pt(cols[i], 0, 0), p.pt(cols[i + 1], 0, 252)
        s.append(line(a[0], a[1], b[0], b[1], "#9AA4B0", 2.4, 'opacity="0.8"'))
        a, b = p.pt(cols[i + 1], 0, 168), p.pt(cols[i], 0, 336)
        s.append(line(a[0], a[1], b[0], b[1], "#9AA4B0", 2.4, 'opacity="0.8"'))
    # dust net (translucent green) on partly scaffold
    # material stacks on ground
    s.append(rect(980, 760, 240, 20, "#D8B36B", LINE, 2.2))
    s.append(rect(990, 740, 220, 20, "#E4C27C", LINE, 2.2))
    s.append(rect(1000, 720, 200, 20, "#D8B36B", LINE, 2.2))
    # ground hoarding strip
    s.append(rect(0, 830, W, 22, "#C6BFB0", "none", 0))
    s.append(foot())
    return "".join(s)


# =====================================================================
# 10. 실내철거 (인테리어·원상복구)
# =====================================================================
def scene_demolish_interior():
    s = [head(defs='''<linearGradient id="raw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#CFC8BA"/><stop offset="1" stop-color="#B7B0A1"/></linearGradient>''')]
    # 한점 투시의 방
    vp = (768, 470)
    # ceiling slab
    s.append(poly("0,0 1536,0 1106,250 430,250", "#C6BFB1", LINE, 2.4))
    # exposed beams on ceiling
    for i in range(1, 7):
        t = i / 7
        y = 250 * t
        xl = 430 - 430 * t
        xr = 1106 + (1536 - 1106) * t
        s.append(line(xl, y, xr, y, "#948C7C", 3, 'opacity="0.8"'))
    for i in range(1, 4):
        t = i / 4
        xt = 430 + (1106 - 430) * t
        # beam to front edge
        s.append(line(xt, 250, 0 + (xt / 1106) * 0, 0, "#948C7C", 0, 'opacity="0"'))
    # back wall with stripped plaster patches
    s.append(rect(430, 250, 676, 460, "url(#raw)", LINE, 2.4))
    s.append(rect(520, 330, 150, 190, "#BEB6A6", "none", 0, extra='opacity="0.75"'))
    s.append(rect(800, 400, 210, 150, "#C8C1B2", "none", 0, extra='opacity="0.8"'))
    # stripped window opening (bright)
    s.append(rect(600, 280, 300, 250, "#EEF4F8", LINE, 3.0))
    s.append(rect(600, 280, 300, 250, "url(#glass)", LINE, 2.4))
    s.append(line(750, 280, 750, 530, LINE, 3))
    s.append(line(600, 405, 900, 405, LINE, 3))
    # light shafts
    s.append(poly("600,530 900,530 1120,900 560,900", "#FFFFFF", "none", 0, extra='opacity="0.28"'))
    # left wall
    s.append(poly("0,0 430,250 430,710 0,1024", "#C9C2B4", LINE, 2.4))
    # right wall (partial partition still standing, jagged edge)
    s.append(poly("1536,0 1106,250 1106,710 1536,1024", "#B3AC9D", LINE, 2.4))
    # left wall: stripped patches (벗겨진 마감면)
    s.append(poly("60,470 250,560 250,720 60,700", "#BDB5A5", LINE, 2.0))
    s.append(poly("60,800 200,750 200,860 60,940", "#B5AD9D", LINE, 2.0))
    # half-torn partition wall (free-standing, left)
    s.append(poly("120,540 438,580 452,870 150,1010", "#DDD6C8", LINE, 2.6))
    s.append(poly("372,524 438,580 452,870 396,892", "#ABA392", LINE, 2.2))
    for zz in range(0, 6):
        yy = 585 + zz * 52
        xa = 122 + zz * 4; xb = 390 + zz * 5
        s.append(line(xa, yy - 18, xb, yy + 16, "#B8B0A0", 1.6, 'opacity="0.8"'))
    for (sx, sy, ex, ey) in [(372, 524, 380, 462), (438, 580, 450, 520), (410, 556, 420, 500)]:
        s.append(line(sx, sy, ex, ey, "#7C8795", 5))
    # floor raw concrete
    s.append(poly("0,1024 430,710 1106,710 1536,1024", "#BDB6A7", LINE, 2.4))
    s.append(poly("560,900 1120,900 1320,1024 380,1024", "#FFFFFF", "none", 0, extra='opacity="0.18"'))
    # rubble heap (center-left): 자갈·콘크리트 조각 더미
    s.append(poly("330,952 380,890 470,858 560,848 640,862 716,900 764,952", "#C4BCAA", LINE, 2.4))
    s.append(poly("384,952 430,900 500,880 560,892 610,930 640,952", "#B3AB99", LINE, 2.0))
    s.append(poly("560,952 610,900 680,890 730,920 750,952", "#CFC7B6", LINE, 2.0))
    chunks = [(352, 912, 74, 40, -14, "#DAD3C4"), (444, 870, 86, 42, 8, "#CEC6B4"), (534, 846, 96, 44, -6, "#DDD6C7"),
              (622, 884, 78, 40, 12, "#C9C1AF"), (430, 928, 96, 34, -4, "#D1C9B9"), (556, 918, 104, 36, 3, "#D8D1C1"),
              (668, 928, 72, 30, 16, "#C1B9A7"), (486, 898, 64, 30, -18, "#BFB7A5")]
    for (rx, ry, rw, rh, rot, col) in chunks:
        s.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="4" fill="{col}" stroke="{LINE}" stroke-width="1.9" transform="rotate({rot} {rx+rw/2} {ry+rh/2})"/>')
    # debris sacks (right)
    for (bx, by) in [(1236, 906), (1316, 924), (1276, 858)]:
        s.append(f'<path d="M{bx-46} {by} q2 -40 30 -50 l8 -12 l8 12 l8 -12 l8 12 q28 10 30 50 z" fill="#E7E1D4" stroke="{LINE}" stroke-width="2.2" stroke-linejoin="round"/>')
        s.append(f'<path d="M{bx-24} {by-22} q24 12 48 0" fill="none" stroke="{LINE}" stroke-width="1.8"/>')
    # worker with breaker (silhouette style)
    wx, wy = 900, 850
    s.append(f'<g fill="{NAVY2}" stroke="{LINE}" stroke-width="2">'
             f'<circle cx="{wx}" cy="{wy-150}" r="21"/>'
             f'<path d="M{wx-27} {wy-152} q27 -30 54 0 z" fill="{AMBER}"/>'
             f'<path d="M{wx-26} {wy-126} L{wx+26} {wy-126} L{wx+20} {wy-52} L{wx-20} {wy-52} Z"/>'
             f'<rect x="{wx-22}" y="{wy-52}" width="20" height="52" rx="7"/>'
             f'<rect x="{wx+2}" y="{wy-52}" width="20" height="52" rx="7"/>'
             f'<path d="M{wx+16} {wy-116} L{wx+64} {wy-78} " fill="none" stroke="{LINE}" stroke-width="18" stroke-linecap="round"/>'
             f'<line x1="{wx+76}" y1="{wy-84}" x2="{wx+94}" y2="{wy+2}" stroke="{LINE}" stroke-width="16" stroke-linecap="round"/>'
             f'<line x1="{wx+78}" y1="{wy-84}" x2="{wx+96}" y2="{wy+2}" stroke="{AMBER_D}" stroke-width="6" stroke-linecap="round"/>'
             f'</g>')
    # dust puff near breaker tip
    for (cx, cy, rr, op) in [(wx + 100, wy - 4, 34, .3), (wx + 70, wy + 18, 26, .22)]:
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="#FFFFFF" opacity="{op}"/>')
    # dust haze
    s.append(f'<rect x="0" y="760" width="{W}" height="264" fill="url(#haze)"/>')
    # hanging wires
    s.append(f'<path d="M470 250 q40 90 10 150" fill="none" stroke="{LINE}" stroke-width="2"/>')
    s.append(f'<path d="M1090 250 q-30 70 0 120" fill="none" stroke="{LINE}" stroke-width="2"/>')
    s.append(foot())
    return "".join(s)


# =====================================================================
# 11. 멸실철거·해체신고 대상 (소규모)
# =====================================================================
def scene_demolish_small():
    p = Proj(ox=170, oy=800)
    s = [head()]
    s.append(cloud(1250, 130, 1.0, 0.85))
    s.append(cloud(240, 100, 0.8, 0.7))
    s.append(horizon(720))
    # 임시 가설울타리 (뒤)
    for i in range(12):
        px = i * 132
        s.append(rect(px, 610, 124, 112, "#E7E3DA", LINE, 2.2))
        s.append(rect(px, 610, 124, 16, "#9AAAB8", LINE, 2.0))
    # house: front x 70..480, depth 220, h 170, apex 310
    x0, x1, d, h, apex = 70, 480, 220, 170, 310
    mid = (x0 + x1) / 2
    # intact portion: left of bx
    bx = 330
    s.append(shadow_ellipse(520, 806, 420, 36, 0.12))
    # side wall (right, mostly hidden by rubble) skip; draw front wall left part + broken edge
    s.append(quad_face(p, [(x0, 0, 0), (bx, 0, 0), (bx, 0, h), (x0, 0, h)], "#EFE9DD", LINE, 2.6))
    # wood/plaster lines
    for z in range(30, h, 26):
        a, b = p.pt(x0 + 4, 0, z), p.pt(bx - 4, 0, z)
        s.append(line(a[0], a[1], b[0], b[1], "#B7AE9E", 1.2, 'opacity="0.6"'))
    # broken jagged edge (interior dark)
    s.append(poly(pts(p, [(bx, 0, 0), (x1, 0, 0), (x1, 0, h), (bx, 0, h)]), "#4B5868", LINE, 2.4))
    s.append(poly(pts(p, [(bx, 0, 0), (bx + 26, 0, 44), (bx + 10, 0, 92), (bx + 34, 0, 138), (bx, 0, h)]), "#EFE9DD", LINE, 2.4))
    # intact roof left plane (half) + broken right
    eave = 22
    s.append(quad_face(p, [(x0 - eave, 0, h - 4), (mid, 0, apex), (mid, d, apex), (x0 - eave, d, h - 4)], ROOF, LINE, 2.6))
    s.append(poly(pts(p, [(x0, 0, h), (bx, 0, h), (mid, 0, apex)]), "#F1EDE5", LINE, 2.4))
    # broken roof right: jagged slab piece
    s.append(poly(pts(p, [(mid, 0, apex), (mid + 70, 0, apex - 20), (mid + 40, 0, apex - 52), (mid + 84, 0, apex - 64), (mid + 60, 0, h + 8), (mid, 0, h + 0)]), ROOF_L, LINE, 2.4))
    # windows on intact part
    s.append(window(p.pt(x0 + 30, 0, 96)[0], p.pt(x0 + 30, 0, 96)[1] - 64, 96, 64, 2.2, mullions=1))
    s.append(window(p.pt(x0 + 156, 0, 96)[0], p.pt(x0 + 156, 0, 96)[1] - 64, 84, 64, 2.2, mullions=1))
    # rubble pile
    s.append(poly("430,800 500,700 560,740 620,660 700,720 760,690 830,760 900,800", "#CEC6B5", LINE, 2.6))
    s.append(poly("520,800 560,740 620,770 680,730 740,770 800,800", "#B4AB98", LINE, 2.0))
    for (rx, ry, rw, rh, rot) in [(470, 790, 60, 26, -10), (560, 806, 70, 24, 6), (660, 790, 64, 26, -8), (740, 806, 54, 22, 10), (620, 816, 80, 22, 0)]:
        s.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="3" fill="#D8D1C2" stroke="{LINE}" stroke-width="1.8" transform="rotate({rot} {rx+rw/2} {ry+rh/2})"/>')
    # excavator (right)
    ex, ey = 1180, 742
    s.append(f'<rect x="{ex-128}" y="{ey+12}" width="276" height="46" rx="22" fill="#3E4A5A" stroke="{LINE}" stroke-width="2.6"/>')
    for cx in (ex - 84, ex + 6, ex + 96):
        s.append(f'<circle cx="{cx}" cy="{ey+36}" r="15" fill="#8C97A3" stroke="{LINE}" stroke-width="2"/>')
    s.append(rect(ex - 96, ey - 62, 190, 78, AMBER, LINE, 2.6, rx=10))
    s.append(rect(ex - 70, ey - 112, 90, 58, "#C9D7E1", LINE, 2.4, rx=8))
    s.append(line(ex - 25, ey - 112, ex - 25, ey - 54, LINE, 2))
    # boom (two segments) to bucket
    s.append(f'<path d="M{ex-80} {ey-40} L{ex-230} {ey-196} L{ex-352} {ey-158}" fill="none" stroke="{LINE}" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>')
    s.append(f'<path d="M{ex-80} {ey-40} L{ex-230} {ey-196} L{ex-352} {ey-158}" fill="none" stroke="{AMBER}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>')
    # bucket
    s.append(f'<path d="M{ex-352} {ey-158} l-52 26 l16 44 l62 -22 z" fill="#6B7783" stroke="{LINE}" stroke-width="2.4" stroke-linejoin="round"/>')
    # dust spray mist
    for (cx, cy, rr) in [(830, 600, 60), (880, 640, 46), (790, 640, 40)]:
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="#FFFFFF" opacity="0.35"/>')
    # water spray arcs
    s.append(f'<path d="M735 700 q50 -50 130 -86" fill="none" stroke="#8CBEDC" stroke-width="4" stroke-dasharray="3 10" opacity="0.9"/>')
    s.append(tree(1470, 790, 0.9, GREEN, GREEN_D))
    s.append(bush(140, 812, 1.0))
    s.append(foot())
    return "".join(s)


# =====================================================================
# 12. 멸실철거·해체허가 대상 (대규모)
# =====================================================================
def scene_demolish_big():
    p = Proj(ox=110, oy=800)
    s = [head()]
    s.append(cloud(1100, 120, 1.0, 0.85))
    s.append(cloud(260, 90, 0.8, 0.7))
    s.append(horizon(740))
    # distant low buildings
    s.append(f'<rect x="1000" y="560" width="536" height="180" fill="#D9DFE5" opacity="0.8"/>')
    s.append(f'<rect x="0" y="600" width="150" height="140" fill="#DAE0E6" opacity="0.8"/>')

    x0, x1, d = 60, 560, 260
    fl = 102  # 층고
    hfull = fl * 6  # 612
    hcut = fl * 4   # 408 (깎여 나간 부분)
    xcut = 400      # 이 지점부터 상층부 해체
    s.append(shadow_ellipse(560, 806, 520, 42, 0.12))
    # right side wall (full height intact part + cut part)
    s.append(quad_face(p, [(x1, 0, 0), (x1, d, 0), (x1, d, hcut), (x1, 0, hcut)], "#C9C2B4", LINE, 2.4))
    s.append(quad_face(p, [(xcut, 0, hcut), (x1, 0, hcut), (x1, d, hcut), (xcut, d, hcut)], "#A9A293", LINE, 2.2))
    # main front wall
    s.append(quad_face(p, [(x0, 0, 0), (xcut, 0, 0), (xcut, 0, hfull), (x0, 0, hfull)], "#EAE5DB", LINE, 2.4))
    s.append(quad_face(p, [(xcut, 0, 0), (x1, 0, 0), (x1, 0, hcut), (xcut, 0, hcut)], "#DDD7CA", LINE, 2.4))
    # top roof slab of intact part
    s.append(quad_face(p, [(x0 - 8, 0, hfull), (xcut + 8, 0, hfull), (xcut + 8, d, hfull), (x0 - 8, d, hfull)], "#B8B1A2", LINE, 2.4))
    # slab edges (층 구분)
    for i in range(1, 6):
        zz = fl * i
        a, b = p.pt(x0 - 6, 0, zz), p.pt(xcut + 6, 0, zz)
        s.append(line(a[0], a[1], b[0], b[1], "#9C9585", 2.4))
    for i in range(1, 4):
        zz = fl * i
        a, b = p.pt(xcut, 0, zz), p.pt(x1 + 6, 0, zz)
        s.append(line(a[0], a[1], b[0], b[1], "#9C9585", 2.4))
    # windows grid
    for f in range(6):
        zc = fl * f + 26
        cols = 4 if f < 4 else 3
        for c in range(cols):
            wx = x0 + 34 + c * 102
            if f >= 4 and wx > xcut - 86:
                continue
            sp = p.pt(wx, 0, zc)
            s.append(window(sp[0], sp[1] - 50, 72, 50, 1.9, mullions=1, sill=False))
    # broken edge: jagged on cut part
    s.append(poly(pts(p, [(xcut, 0, hcut), (xcut + 22, 0, hcut + 26), (xcut + 10, 0, hcut + 52), (xcut + 40, 0, hcut + 66), (xcut, 0, hfull - 30)]), "#EAE5DB", LINE, 2.2))
    # exposed column stubs on cut roof
    for cx in (xcut + 60, xcut + 110, xcut + 155):
        a, b = p.pt(cx, 30, hcut), p.pt(cx, 30, hcut + 40)
        s.append(line(a[0], a[1], b[0], b[1], "#8A8578", 10))
    # dust netting on right facade (scaffold sheet)
    s.append(quad_face(p, [(x1, 40, 20), (x1, 230, 20), (x1, 230, 380), (x1, 40, 380)], "#7E9C8C", LINE, 2.0)[:-2] + ' opacity="0.7"/>')
    for z in range(40, 380, 40):
        a, b = p.pt(x1, 46, z), p.pt(x1, 224, z)
        s.append(line(a[0], a[1], b[0], b[1], "#5F7F72", 1.6, 'opacity="0.7"'))

    # rubble mound at base
    s.append(poly("560,800 640,706 700,744 770,670 840,730 890,700 960,770 1010,800", "#CCC4B3", LINE, 2.6))
    s.append(poly("660,800 700,744 760,772 820,730 880,772 930,800", "#B2A996", LINE, 2.0))

    # long-reach excavator (right)
    ex, ey = 1240, 736
    s.append(f'<rect x="{ex-140}" y="{ey+16}" width="292" height="48" rx="23" fill="#3E4A5A" stroke="{LINE}" stroke-width="2.6"/>')
    for cx in (ex - 92, ex + 4, ex + 100):
        s.append(f'<circle cx="{cx}" cy="{ey+40}" r="15" fill="#8C97A3" stroke="{LINE}" stroke-width="2"/>')
    s.append(rect(ex - 104, ey - 64, 200, 80, AMBER, LINE, 2.6, rx=10))
    s.append(rect(ex - 76, ey - 116, 94, 60, "#C9D7E1", LINE, 2.4, rx=8))
    # long boom to building cut edge
    bx, by = 660, 540
    s.append(f'<path d="M{ex-96} {ey-44} L{ex-330} {ey-420} L{bx+40} {by+22}" fill="none" stroke="{LINE}" stroke-width="24" stroke-linecap="round" stroke-linejoin="round"/>')
    s.append(f'<path d="M{ex-96} {ey-44} L{ex-330} {ey-420} L{bx+40} {by+22}" fill="none" stroke="{AMBER}" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/>')
    # bucket at building edge
    s.append(f'<path d="M{bx+40} {by+22} l-54 20 l12 46 l64 -18 z" fill="#6B7783" stroke="{LINE}" stroke-width="2.4" stroke-linejoin="round"/>')
    # dust cloud
    for (cx, cy, rr, op) in [(640, 560, 66, .32), (700, 600, 54, .28), (590, 610, 44, .26), (900, 640, 40, .2)]:
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="#FFFFFF" opacity="{op}"/>')
    # site hoarding (front)
    s.append(rect(0, 850, W, 26, "#C9C2B3", "none", 0))
    s.append(line(0, 850, W, 850, "#B7AF9E", 2.2))
    # trees
    s.append(tree(118, 800, 1.0, GREEN, GREEN_D))
    s.append(tree(1490, 790, 0.9, GREEN, GREEN_D))
    s.append(foot())
    return "".join(s)


# =====================================================================
# 07. 주거 올수리 (인테리어)
# =====================================================================
def scene_reno():
    s = [head()]
    # room shell: back wall 430..1106 x 250..710
    s.append(poly("0,0 1536,0 1106,250 430,250", "#F8F5EF", LINE, 2.4))      # ceiling
    s.append(poly("0,0 430,250 430,710 0,1024", "#F0EBE0", LINE, 2.4))      # left wall
    s.append(poly("1536,0 1106,250 1106,710 1536,1024", "#EBE5D8", LINE, 2.4))  # right wall
    s.append(rect(430, 250, 676, 460, "#F7F3EA", LINE, 2.4))                # back wall
    # floor (light oak laminate)
    s.append(poly("0,1024 430,710 1106,710 1536,1024", "url(#floor)", LINE, 2.4))
    # plank seams
    for i in range(1, 14):
        t = i / 14
        xb = 430 + 676 * t
        xt = 0 + 1536 * t
        s.append(line(xt, 1024, xb, 710, "#C2A374", 1.6, 'opacity="0.8"'))
    for y in (760, 830, 920):
        t = (y - 710) / (1024 - 710)
        xl = 430 - 430 * t; xr = 1106 + 430 * t
        s.append(line(xl, y, xr, y, "#C2A374", 1.5, 'opacity="0.7"'))
    # baseboard along back wall & walls
    s.append(rect(430, 692, 676, 18, "#FFFDF8", LINE, 2.0))
    s.append(poly("0,1012 430,692 430,710 0,1024", "#FFFDF8", LINE, 2.0))
    s.append(poly("1536,1012 1106,692 1106,710 1536,1024", "#FFFDF8", LINE, 2.0))
    # window on back wall
    s.append(rect(540, 288, 470, 300, "url(#glass)", LINE, 3.0))
    s.append(rect(540, 288, 470, 300, "none", "#7E8894", 2.0))
    s.append(line(775, 288, 775, 588, LINE, 3.2))
    s.append(rect(548, 296, 170, 70, GLASS_L, "none", 0, extra='opacity="0.6"'))
    # curtain left
    s.append(poly("528,300 600,300 590,590 520,590", "#E6DED0", LINE, 2.0))
    # window light on floor
    s.append(poly("560,710 980,710 1120,880 620,880", "#FFF6DC", "none", 0, extra='opacity="0.55"'))
    # sliding door on right wall (new white door)
    s.append(poly("1216,300 1370,210 1370,760 1216,650", "#FBF8F2", LINE, 2.4))
    s.append(poly("1232,330 1352,255 1352,720 1232,630", "#EFE9DB", LINE, 1.8))
    s.append(line(1292, 360, 1292, 680, "#C7BFAE", 2.0))
    # wall-mounted kitchen cabinets on left wall (white)
    s.append(poly("110,404 330,326 330,560 110,640", "#FCFAF5", LINE, 2.4))
    s.append(poly("110,404 330,326 330,352 110,432", "#E7E1D4", LINE, 1.8))
    for i in range(1, 4):
        t = i / 4
        x = 110 + 220 * t
        s.append(line(x, 404 + (326-404)*t, x, 640 + (560-640)*t, "#C8C0AE", 1.8))
    # counter/island in middle-right foreground
    s.append(poly("870,800 1080,800 1120,860 850,860", "#F3EFE6", LINE, 2.4))
    s.append(poly("850,860 1120,860 1120,960 850,960", "#E9E3D5", LINE, 2.4))
    s.append(rect(866, 902, 236, 10, "#D4CBB8", "none", 0))
    # recessed ceiling lights
    for (cx, cy, rw, rh) in [(700, 150, 90, 24), (520, 196, 62, 18), (905, 196, 62, 18)]:
        s.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rw/2}" ry="{rh/2}" fill="#FFFDF5" stroke="{LINE}" stroke-width="1.8"/>')
    # small potted plant near window left
    px, py = 500, 660
    s.append(f'<rect x="{px-24}" y="{py-40}" width="48" height="46" rx="6" fill="#E8E2D4" stroke="{LINE}" stroke-width="2.0"/>')
    s.append(f'<path d="M{px} {py-40} q-30 -54 -6 -84 q22 40 6 84 M{px} {py-40} q30 -40 10 -76 q-24 34 -10 76" fill="none" stroke="{GREEN_D}" stroke-width="4" stroke-linecap="round"/>')
    s.append(foot())
    return "".join(s)


if __name__ == "__main__":
    import pathlib
    out = pathlib.Path(__file__).resolve().parent.parent / "assets" / "types" / "_svg_src"
    out.mkdir(parents=True, exist_ok=True)
    scenes = [("factory", scene_factory), ("commercial", scene_commercial), ("woodhouse", scene_woodhouse),
              ("reno", scene_reno), ("remodel", scene_remodel), ("demolish_interior", scene_demolish_interior),
              ("demolish_small", scene_demolish_small), ("demolish_big", scene_demolish_big)]
    for name, fn in scenes:
        svg = fn()
        (out / f"{name}.svg").write_text(svg, encoding="utf-8")
        print("wrote", name)
