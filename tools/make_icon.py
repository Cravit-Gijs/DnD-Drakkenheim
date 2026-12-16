# Isometric walled city with a meteor impact crater and purple delerium glow, painterly film style.
import cairocffi as cairo, numpy as np, cv2, math, random, sys

W = 1024
S = 2.0            # px per icon unit (icon is 512 units)
CX, CY = 256, 292  # screen position of the city centre
K = 18.5           # icon units per world unit
R = 10.2           # wall radius (world)
rnd = random.Random(5)

def P(x, y, z=0.0):
    return (CX + (x - y) * 0.866 * K, CY + (x + y) * 0.5 * K - z * K * 0.95)

def lerp(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
GLOW = (0.80, 0.45, 1.0)
def lit(base, f, x, y, facing):
    d = math.hypot(x, y)
    g = math.exp(-d / 2.6) * (0.15 + 0.85 * max(0.0, facing))
    c = tuple(base[i] * f for i in range(3))
    return tuple(min(1.0, c[i] + GLOW[i] * g * 0.75) for i in range(3))
def face_to_c(nx, ny, x, y):
    d = math.hypot(x, y) or 1
    return (-(x) * nx - (y) * ny) / d

surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, W)
c = cairo.Context(surf); c.scale(S, S)
gsurf = cairo.ImageSurface(cairo.FORMAT_A8, W, W)   # glow sources
g = cairo.Context(gsurf); g.scale(S, S)

def poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path()
def fillpoly(pts, col, stroke=None):
    poly(c, pts); c.set_source_rgb(*col); c.fill_preserve()
    c.set_source_rgba(0.04, 0.02, 0.06, 0.9) if stroke is None else c.set_source_rgba(*stroke)
    c.set_line_width(1.1); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()

# ---------- terrain
bgg = cairo.RadialGradient(256, 270, 20, 256, 270, 380)
bgg.add_color_stop_rgb(0, 0.20, 0.10, 0.30); bgg.add_color_stop_rgb(1, 0.06, 0.03, 0.10)
c.set_source(bgg); c.paint()
# fields/outside ground patches
for i in range(0):
    x, y = rnd.uniform(-22, 22), rnd.uniform(-22, 22)
    if math.hypot(x, y) < R + 0.6: continue
    w, d = rnd.uniform(1.5, 4), rnd.uniform(1.5, 4)
    shade = rnd.uniform(0.75, 1.15)
    col = (0.11 * shade, 0.12 * shade, 0.09 * shade)
    fillpoly([P(x, y), P(x + w, y), P(x + w, y + d), P(x, y + d)], col, (0, 0, 0, 0.15))
# city floor (cobbles)
circ = [P(R * math.cos(a), R * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 90)]
fillpoly(circ, (0.22, 0.19, 0.22))
for i in range(0):
    a, r = rnd.uniform(0, 2 * math.pi), math.sqrt(rnd.random()) * (R - 0.6)
    x, y = r * math.cos(a), r * math.sin(a)
    s = rnd.uniform(0.25, 0.6); t = rnd.uniform(0.8, 1.2)
    fillpoly([P(x, y), P(x + s, y), P(x + s, y + s), P(x, y + s)], (0.13 * t, 0.12 * t, 0.12 * t), (0, 0, 0, 0.1))
# streets
c.set_source_rgba(0.28, 0.25, 0.26, 0.9); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
for ang in []:
    c.move_to(*P(2.8 * math.cos(ang), 2.8 * math.sin(ang))); c.line_to(*P((R - 0.4) * math.cos(ang), (R - 0.4) * math.sin(ang))); c.stroke()

# ---------- crater (depression in the ground)
CR = 2.6
rim = [P(CR * math.cos(a), CR * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 80)]
cxs, cys = P(0, 0)
rg = cairo.RadialGradient(cxs, cys + 4, 2, cxs, cys, CR * K * 1.2)
rg.add_color_stop_rgb(0, 0.85, 0.6, 1.0)
rg.add_color_stop_rgb(0.35, 0.42, 0.15, 0.7)
rg.add_color_stop_rgb(1, 0.10, 0.05, 0.14)
poly(c, rim); c.set_source(rg); c.fill()
poly(g, rim); grg = cairo.RadialGradient(cxs, cys, 2, cxs, cys, CR * K)
grg.add_color_stop_rgba(0, 0, 0, 0, 1); grg.add_color_stop_rgba(1, 0, 0, 0, 0); g.set_source(grg); g.fill()
# scorched ring around the crater
for i in range(0):
    a = rnd.uniform(0, 2 * math.pi); r = CR + rnd.uniform(0.0, 1.6)
    x, y = r * math.cos(a), r * math.sin(a); s = rnd.uniform(0.2, 0.55)
    fillpoly([P(x, y), P(x + s, y), P(x + s, y + s), P(x, y + s)], (0.07, 0.05, 0.08), (0, 0, 0, 0.2))

# ---------- objects (painter's algorithm)
objs = []

def box(x, y, w, d, h, base, roof=None, ridge="x", rh=0.6, ruined=False):
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2
    def draw():
        if ruined:
            # broken top edge
            hs = [h * rnd.uniform(0.45, 1.0) for _ in range(4)]
            fillpoly([P(x0, y1), P(x1, y1), P(x1, y1, hs[1]), P((x0 + x1) / 2, y1, hs[2]), P(x0, y1, hs[0])],
                     lit(base, 0.80, x, y, face_to_c(0, 1, x, y)))
            fillpoly([P(x1, y0), P(x1, y1), P(x1, y1, hs[1]), P(x1, (y0 + y1) / 2, hs[3]), P(x1, y0, hs[2] * 0.8)],
                     lit(base, 0.55, x, y, face_to_c(1, 0, x, y)))
            # dark interior hint
            fillpoly([P(x0 + 0.1, y0 + 0.1, min(hs) * 0.9), P(x1 - 0.1, y0 + 0.1, min(hs) * 0.9), P(x1 - 0.1, y1 - 0.1, min(hs) * 0.9), P(x0 + 0.1, y1 - 0.1, min(hs) * 0.9)], (0.20, 0.11, 0.27))
            return
        fillpoly([P(x0, y1), P(x1, y1), P(x1, y1, h), P(x0, y1, h)], lit(base, 0.80, x, y, face_to_c(0, 1, x, y)))
        fillpoly([P(x1, y0), P(x1, y1), P(x1, y1, h), P(x1, y0, h)], lit(base, 0.55, x, y, face_to_c(1, 0, x, y)))
        if roof is None:
            fillpoly([P(x0, y0, h), P(x1, y0, h), P(x1, y1, h), P(x0, y1, h)], lit(base, 1.0, x, y, 0.3)); return
        if ridge == "x":
            ym = (y0 + y1) / 2
            fillpoly([P(x0, y0, h), P(x1, y0, h), P(x1, ym, h + rh), P(x0, ym, h + rh)], lit(roof, 0.75, x, y, face_to_c(0, -0.7, x, y)))
            fillpoly([P(x1, y0, h), P(x1, y1, h), P(x1, ym, h + rh)], lit(base, 0.5, x, y, face_to_c(1, 0, x, y)))
            fillpoly([P(x0, y1, h), P(x1, y1, h), P(x1, ym, h + rh), P(x0, ym, h + rh)], lit(roof, 1.0, x, y, face_to_c(0, 0.7, x, y)))
        else:
            xm = (x0 + x1) / 2
            fillpoly([P(x0, y0, h), P(x0, y1, h), P(xm, y1, h + rh), P(xm, y0, h + rh)], lit(roof, 0.85, x, y, face_to_c(-0.7, 0, x, y)))
            fillpoly([P(x0, y1, h), P(x1, y1, h), P(xm, y1, h + rh)], lit(base, 0.75, x, y, face_to_c(0, 1, x, y)))
            fillpoly([P(x1, y0, h), P(x1, y1, h), P(xm, y1, h + rh), P(xm, y0, h + rh)], lit(roof, 0.62, x, y, face_to_c(0.7, 0, x, y)))
        # a few windows glowing faint purple on faces toward the crater
        if rnd.random() < 0.0:
            wx = x0 + w * 0.5; c.set_source_rgba(0.85, 0.6, 1.0, 0.8)
            poly(c, [P(wx - 0.1, y1, h * 0.45), P(wx + 0.1, y1, h * 0.45), P(wx + 0.1, y1, h * 0.7), P(wx - 0.1, y1, h * 0.7)]); c.fill()
    objs.append((x1 + y1, draw))

def tower(x, y, rad, h, base, roofc, ruined=False):
    def draw():
        n = 10
        ring = lambda z: [P(x + rad * math.cos(a), y + rad * math.sin(a), z) for a in np.linspace(-math.pi / 4, 3 * math.pi / 4, n)]
        # side as strips
        pts = [(x + rad * math.cos(a), y + rad * math.sin(a)) for a in np.linspace(-math.pi / 4, 3 * math.pi / 4, n)]
        hh = h * (0.7 if ruined else 1.0)
        for i in range(n - 1):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            mx, my = (ax + bx) / 2 - x, (ay + by) / 2 - y
            f = 0.5 + 0.35 * (my - mx) / rad * 0.7
            fillpoly([P(ax, ay), P(bx, by), P(bx, by, hh), P(ax, ay, hh)], lit(base, f, x, y, face_to_c(mx, my, x, y)), (0.04, 0.02, 0.06, 0.0))
        top = [P(x + rad * math.cos(a), y + rad * math.sin(a), hh) for a in np.linspace(0, 2 * math.pi, 24)]
        fillpoly(top, lit(base, 0.95, x, y, 0.2))
        if not ruined:
            apex = P(x, y, hh + rad * 2.2)
            cone = [P(x + rad * 1.15 * math.cos(a), y + rad * 1.15 * math.sin(a), hh) for a in np.linspace(-math.pi / 4, 3 * math.pi / 4, 12)]
            fillpoly([apex] + cone, lit(roofc, 0.8, x, y, face_to_c(1, 1, x, y)))
        else:
            # crenels
            for a in np.linspace(0, 2 * math.pi, 9)[:-1]:
                bx_, by_ = x + rad * 0.85 * math.cos(a), y + rad * 0.85 * math.sin(a)
                q = 0.18
                fillpoly([P(bx_ - q, by_ + q, hh), P(bx_ + q, by_ + q, hh), P(bx_ + q, by_ + q, hh + 0.35), P(bx_ - q, by_ + q, hh + 0.35)], lit(base, 0.75, x, y, 0.2))
    objs.append((x + y + rad, draw))

STONE = (0.50, 0.44, 0.46)
ROOF = (0.26, 0.24, 0.42)

# city wall: segments + towers
N = 16
verts = [(R * math.cos(2 * math.pi * i / N + 0.2), R * math.sin(2 * math.pi * i / N + 0.2)) for i in range(N)]
WH, WT = 1.25, 0.55
for i in range(N):
    (ax, ay), (bx, by) = verts[i], verts[(i + 1) % N]
    mx, my = (ax + bx) / 2, (ay + by) / 2
    nx, ny = mx / R, my / R
    broken = (i == 4)
    def draw(ax=ax, ay=ay, bx=bx, by=by, nx=nx, ny=ny, mx=mx, my=my, broken=broken):
        ia, ib = (ax - nx * WT, ay - ny * WT), (bx - nx * WT, by - ny * WT)
        h = WH
        if nx + ny > 0:   # front half: outer face visible
            fillpoly([P(ax, ay), P(bx, by), P(bx, by, h), P(ax, ay, h)], lit(STONE, 0.55 + 0.25 * (ny - nx) * 0.5, mx, my, -1))
        else:             # back half: inner face visible
            fillpoly([P(*ia), P(*ib), P(ib[0], ib[1], h), P(ia[0], ia[1], h)], lit(STONE, 0.70, mx, my, face_to_c(-nx, -ny, mx, my)))
        fillpoly([P(ax, ay, h), P(bx, by, h), P(ib[0], ib[1], h), P(ia[0], ia[1], h)], lit(STONE, 1.0, mx, my, 0.2))
        # merlons
        for t in np.linspace(0.1, 0.9, 5):
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            q = 0.16
            fillpoly([P(px - q, py + q, h), P(px + q, py + q, h), P(px + q, py + q, h + 0.3), P(px - q, py + q, h + 0.3)], lit(STONE, 0.8, mx, my, 0.1))
    objs.append(((ax + bx) / 2 + (ay + by) / 2, draw))
for i, (vx, vy) in enumerate(verts):
    tower(vx, vy, 0.78, 2.3, STONE, ROOF, ruined=(i % 5 == 2))
# a gate house at the front
tower(verts[2][0] * 1.0, verts[2][1] * 1.0, 0.95, 2.8, STONE, ROOF)

# houses
placed = []
for i in range(900):
    a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(CR + 0.9, R - 1.3)
    x, y = r * math.cos(a), r * math.sin(a)
    w, d = rnd.uniform(1.3, 1.9), rnd.uniform(1.3, 1.9)
    if any(abs(x - px) < (w + pw) / 2 + 0.45 and abs(y - py) < (d + pd) / 2 + 0.45 for px, py, pw, pd in placed): continue
    # keep streets clear
    if any(abs(math.atan2(math.sin(a - s), math.cos(a - s))) * r < 0.55 for s in [0.3, 1.9, 3.5, 5.0]): continue
    placed.append((x, y, w, d))
    ruined = r < CR + 2.4 or rnd.random() < 0.18
    base = rnd.choice([(0.55, 0.47, 0.42), (0.62, 0.53, 0.45)])
    roof = rnd.choice([(0.26, 0.24, 0.42), (0.50, 0.22, 0.24)])
    box(x, y, w, d, rnd.uniform(1.0, 1.6), base, roof, rnd.choice("xy"), rnd.uniform(0.45, 0.8), ruined)
# a cathedral-ish big building
box(-4.6, -3.2, 2.2, 1.3, 2.4, (0.42, 0.38, 0.40), (0.18, 0.18, 0.28), "x", 1.0)
tower(-3.2, -3.2, 0.6, 3.6, (0.42, 0.38, 0.40), (0.18, 0.18, 0.28))

# meteor rock (object at centre)
def meteor():
    mx, my = P(0, 0)
    my -= 6
    for ctx in (c, g): ctx.save(); ctx.translate(mx, my); ctx.scale(1.35, 1.35); ctx.translate(-mx, -my)
    path = [(mx - 24, my + 8), (mx - 30, my - 6), (mx - 18, my - 22), (mx - 2, my - 26), (mx + 16, my - 22), (mx + 27, my - 8), (mx + 24, my + 8)]
    rg = cairo.RadialGradient(mx - 8, my - 16, 2, mx, my, 32)
    rg.add_color_stop_rgb(0, 0.38, 0.28, 0.44); rg.add_color_stop_rgb(1, 0.08, 0.05, 0.11)
    c.move_to(*path[0])
    for p in path[1:]: c.line_to(*p)
    c.curve_to(mx + 10, my + 14, mx - 10, my + 14, *path[0])
    c.set_source(rg); c.fill()
    # cracks + shards (also into glow layer)
    for ctx, col, lw in [(c, (0.98, 0.88, 1.0, 1), 1.3), (g, (0, 0, 0, 1), 2.2)]:
        ctx.set_source_rgba(*col); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for seg in [[(-20, 4), (-12, -6), (-14, -16)], [(-12, -6), (-2, -3), (5, -13), (3, -22)], [(-2, -3), (3, 6)], [(5, -13), (16, -10), (22, -16)]]:
            ctx.move_to(mx + seg[0][0], my + seg[0][1])
            for q in seg[1:]: ctx.line_to(mx + q[0], my + q[1])
            ctx.stroke()
    for (sx, sy, h, w, ang) in [(10, -22, 30, 6.5, 0.3), (-12, -21, 22, 5.5, -0.35), (1, -25, 18, 4.5, 0.03), (22, -10, 14, 4, 0.9)]:
        for ctx, solid in [(c, True), (g, False)]:
            ctx.save(); ctx.translate(mx + sx, my + sy); ctx.rotate(ang)
            pts = [(-w / 2, 2), (-w / 2, -h * 0.72), (0, -h), (w / 2, -h * 0.72), (w / 2, 2)]
            poly(ctx, pts)
            if solid:
                lg = cairo.LinearGradient(0, 0, 0, -h); lg.add_color_stop_rgb(0, 0.55, 0.25, 0.95); lg.add_color_stop_rgb(1, 0.97, 0.9, 1.0)
                ctx.set_source(lg); ctx.fill_preserve(); ctx.set_source_rgba(0.98, 0.9, 1.0, 0.6); ctx.set_line_width(0.5); ctx.stroke()
            else:
                ctx.set_source_rgba(0, 0, 0, 0.8); ctx.fill()
            ctx.restore()
    for ctx in (c, g): ctx.restore()
objs.append((0.5, meteor))

for _, fn in sorted(objs, key=lambda o: o[0]): fn()

# ---------- post: to numpy, glow, mist, motes, grade
def tonp(s, ch):
    a = np.frombuffer(s.get_data(), np.uint8).reshape(W, s.get_stride() // (4 if ch == 3 else 1), *( [4] if ch == 3 else []))
    return a
img = np.frombuffer(surf.get_data(), np.uint8).reshape(W, W, 4)[..., :3][..., ::-1].astype(np.float32) / 255  # BGRA->RGB
gl = np.frombuffer(gsurf.get_data(), np.uint8).reshape(W, gsurf.get_stride())[:, :W].astype(np.float32) / 255

yy, xx = np.mgrid[0:W, 0:W].astype(np.float32) / S
cxs, cys = P(0, 0)
dist = np.sqrt((xx - cxs) ** 2 + ((yy - cys) * 1.6) ** 2)

def noise(scale, octaves, seed):
    r = np.random.default_rng(seed); out = np.zeros((W, W), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        n = max(2, int(W / scale * 2 ** o)); out += cv2.resize(r.random((n, n)).astype(np.float32), (W, W), interpolation=cv2.INTER_CUBIC) * amp
        tot += amp; amp *= 0.5
    out /= tot; return np.clip((out - out.min()) / (out.max() - out.min()), 0, 1)
def add(col, a): img[:] += np.array(col, np.float32) * a[..., None]

# subtle painterly texture
tex = noise(6, 3, 4) - 0.5
pass

# ambient purple wash near crater
add((0.45, 0.20, 0.70), np.exp(-dist / 90) * 0.35)

# bloom
b = cv2.GaussianBlur(gl, (0, 0), 5) * 1.3 + cv2.GaussianBlur(gl, (0, 0), 18) * 1.2 + cv2.GaussianBlur(gl, (0, 0), 55) * 1.6
add((0.75, 0.45, 1.0), b)

# plume of purple light rising
plume = np.exp(-((xx - cxs) / 26) ** 2) * np.clip((cys - yy) / 40, 0, 1) * np.exp(-np.clip(cys - yy, 0, None) / 150)
plume *= 1.0
add((0.55, 0.30, 0.95), plume * 0.85)

# drifting delerium mist over the streets
mist = noise(90, 6, 9)
mm = np.zeros_like(mist)
add((0.42, 0.20, 0.65), mm * (0.10 + 0.5 * np.exp(-dist / 170)))
# dark fog outside the walls
outside = np.clip((dist - 260) / 120, 0, 1)
img *= (1 - outside[..., None] * 0.45)
add((0.12, 0.06, 0.18), outside * mm * 0.8)

# motes
r = random.Random(3); mo = np.zeros((W, W), np.float32)
for _ in range(16):
    x = cxs + r.gauss(0, 24); y = cys - 30 - r.random() * 170
    cv2.circle(mo, (int(x * S), int(y * S)), r.choice([5, 6, 7]), r.uniform(0.4, 1), -1, cv2.LINE_AA)
add((0.95, 0.85, 1.0), mo); add((0.7, 0.4, 1.0), cv2.GaussianBlur(mo, (0, 0), 5) * 1.8)

# vignette + filmic tonemap + slight cool grade
v = np.clip(1 - (np.sqrt((xx - 256) ** 2 + (yy - 270) ** 2) / 400) ** 2, 0.2, 1)
img *= v[..., None]
img = 1 - np.exp(-img * 1.6)
img[..., 2] = np.clip(img[..., 2] * 1.05 + 0.01, 0, 1)
full = (np.clip(img, 0, 1)[..., ::-1] * 255).astype(np.uint8)

out = sys.argv[1]
def save(size, pad, name):
    im = full
    if pad:
        n = int(W * (1 - pad)); small = cv2.resize(full, (n, n), interpolation=cv2.INTER_AREA)
        bg = cv2.resize(cv2.GaussianBlur(full, (0, 0), 40), (W, W)); o = (W - n) // 2; bg[o:o + n, o:o + n] = small; im = bg
    cv2.imwrite(f"{out}/{name}", cv2.resize(im, (size, size), interpolation=cv2.INTER_AREA))
save(512, 0, "icon-512.png"); save(192, 0, "icon-192.png"); save(180, 0, "apple-touch-icon.png"); save(512, 0.16, "icon-maskable-512.png")
