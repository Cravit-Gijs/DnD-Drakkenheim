import cairocffi as cairo, math, sys, random

def ellipse(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()

def draw(S, pad, path):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    c = cairo.Context(s)
    c.scale(S / 512, S / 512)
    k = 1 - pad
    c.translate(256 * (1 - k), 256 * (1 - k)); c.scale(k, k)

    # night sky
    g = cairo.LinearGradient(0, 0, 0, 512)
    g.add_color_stop_rgb(0, 0.05, 0.03, 0.09)
    g.add_color_stop_rgb(0.55, 0.13, 0.06, 0.22)
    g.add_color_stop_rgb(1, 0.06, 0.04, 0.09)
    c.set_source(g); c.rectangle(-200, -200, 912, 912); c.fill()

    cx, cy = 256, 352  # crater centre

    # big purple glow column rising from the crater
    for rad, a in [(330, 0.55), (210, 0.55), (120, 0.6)]:
        r = cairo.RadialGradient(cx, cy - 40, 5, cx, cy - 40, rad)
        r.add_color_stop_rgba(0, 0.85, 0.55, 1.0, a)
        r.add_color_stop_rgba(0.5, 0.55, 0.22, 0.9, a * 0.45)
        r.add_color_stop_rgba(1, 0.3, 0.1, 0.5, 0)
        c.set_source(r); c.rectangle(-200, -200, 912, 912); c.fill()
    # vertical haze plume
    c.save(); c.translate(cx, cy - 120); c.scale(0.55, 1.6)
    p = cairo.RadialGradient(0, 0, 5, 0, 0, 140)
    p.add_color_stop_rgba(0, 0.8, 0.5, 1.0, 0.45)
    p.add_color_stop_rgba(1, 0.5, 0.2, 0.8, 0)
    c.set_source(p); c.arc(0, 0, 140, 0, 2 * math.pi); c.fill(); c.restore()

    # ruined towers left and right (silhouettes)
    c.set_source_rgb(0.04, 0.02, 0.06)
    left = [(-200, 512), (-200, 300), (20, 300), (20, 210), (28, 196), (34, 160), (42, 196), (52, 214), (52, 280), (66, 268), (78, 290),
            (78, 250), (90, 236), (98, 252), (104, 230), (110, 262), (110, 330), (140, 330), (150, 312), (160, 340), (175, 360), (175, 512)]
    right = [(712, 512), (712, 300), (492, 300), (492, 224), (484, 208), (478, 176), (470, 206), (460, 222), (460, 290), (446, 276), (432, 296),
             (432, 240), (424, 226), (418, 244), (410, 220), (402, 254), (402, 334), (372, 334), (362, 316), (352, 344), (337, 362), (337, 512)]
    for poly in (left, right):
        c.move_to(*poly[0])
        for q in poly[1:]: c.line_to(*q)
        c.close_path(); c.fill()
    # windows lit purple
    c.set_source_rgba(0.8, 0.55, 1.0, 0.95)
    for (x, y) in [(33, 230), (33, 255), (93, 270), (478, 232), (478, 258), (420, 262), (150, 345), (356, 348)]:
        c.rectangle(x, y, 5, 9); c.fill()

    # ground
    gr = cairo.LinearGradient(0, 360, 0, 512)
    gr.add_color_stop_rgb(0, 0.10, 0.05, 0.14)
    gr.add_color_stop_rgb(1, 0.03, 0.02, 0.05)
    c.set_source(gr)
    c.move_to(-200, 512); c.line_to(-200, 380)
    c.curve_to(60, 368, 140, 345, cx - 150, cy)
    c.line_to(cx + 150, cy)
    c.curve_to(372, 345, 452, 368, 712, 380)
    c.line_to(712, 712); c.line_to(-200, 712); c.close_path(); c.fill()

    # crater bowl
    bowl = cairo.RadialGradient(cx, cy + 6, 5, cx, cy + 6, 150)
    bowl.add_color_stop_rgb(0, 0.55, 0.25, 0.85)
    bowl.add_color_stop_rgb(0.35, 0.25, 0.10, 0.40)
    bowl.add_color_stop_rgb(1, 0.06, 0.03, 0.09)
    c.set_source(bowl); ellipse(c, cx, cy + 4, 150, 34); c.fill()
    # crater rim, lit from inside
    c.set_line_width(5)
    rim = cairo.LinearGradient(cx - 150, 0, cx + 150, 0)
    rim.add_color_stop_rgba(0, 0.6, 0.35, 0.9, 0.2)
    rim.add_color_stop_rgba(0.5, 0.95, 0.75, 1.0, 0.95)
    rim.add_color_stop_rgba(1, 0.6, 0.35, 0.9, 0.2)
    c.set_source(rim)
    c.save(); c.translate(cx, cy + 4); c.scale(150, 34); c.arc(0, 0, 1, math.pi * 1.05, math.pi * 1.95); c.restore(); c.stroke()
    # rocks thrown up on the rim
    c.set_source_rgb(0.05, 0.03, 0.07)
    for (x, y, w, h) in [(cx - 150, cy - 2, 34, 16), (cx - 120, cy - 12, 22, 14), (cx + 116, cy - 12, 26, 16), (cx + 140, cy - 2, 30, 14),
                         (cx - 70, cy - 26, 16, 10), (cx + 60, cy - 24, 14, 10)]:
        c.move_to(x, y + h); c.line_to(x + w * 0.3, y); c.line_to(x + w * 0.8, y + h * 0.2); c.line_to(x + w, y + h); c.close_path(); c.fill()

    # the meteor in style of variant C: faceted rock, glowing cracks, big crystal cluster
    mx, my = cx, cy + 2
    k = 0.95
    c.save(); c.translate(mx, my); c.scale(k, k)
    def shape(pts, col):
        c.move_to(*pts[0])
        for q in pts[1:]: c.line_to(*q)
        c.close_path(); c.set_source_rgb(*col); c.fill()
    # glow halo behind crystals
    hg = cairo.RadialGradient(0, -80, 5, 0, -80, 150)
    hg.add_color_stop_rgba(0, 0.85, 0.6, 1.0, 0.55); hg.add_color_stop_rgba(1, 0.6, 0.3, 0.9, 0)
    c.set_source(hg); c.arc(0, -80, 150, 0, 2 * math.pi); c.fill()
    # crystals (behind the rock front)
    for (x, y, h, w, ang) in [(-50, -60, 120, 34, -0.35), (45, -52, 138, 38, 0.3), (0, -76, 175, 48, 0.02)]:
        c.save(); c.translate(x, y); c.rotate(ang)
        shape([(-w / 2, 0), (-w / 2, -h * 0.75), (0, -h), (0, 0)], (0.62, 0.32, 0.98))
        shape([(0, 0), (0, -h), (w / 2, -h * 0.75), (w / 2, 0)], (0.90, 0.76, 1.0))
        c.move_to(-w * 0.18, -h * 0.2); c.line_to(-w * 0.18, -h * 0.62); c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(3); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.restore()
    # rock
    shape([(-90, 10), (-100, -36), (-62, -78), (6, -86), (76, -62), (98, -18), (86, 12), (0, 22)], (0.13, 0.09, 0.17))
    shape([(-100, -36), (-62, -78), (6, -86), (-24, -42)], (0.24, 0.17, 0.30))
    shape([(6, -86), (76, -62), (98, -18), (30, -40)], (0.18, 0.12, 0.23))
    # glowing cracks
    for lw, col in [(10, (0.7, 0.35, 1.0, 0.45)), (4, (0.97, 0.88, 1.0, 1))]:
        c.set_line_width(lw); c.set_source_rgba(*col); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(-70, 2); c.line_to(-40, -26); c.line_to(-10, -16); c.line_to(20, -52); c.line_to(62, -34); c.stroke()
        c.move_to(-10, -16); c.line_to(10, 10); c.stroke()
    c.restore()
    # floating motes in the haze
    random.seed(11)
    for _ in range(26):
        x = cx + random.gauss(0, 70); y = cy - 70 - random.random() * 230
        rr = random.uniform(1.5, 3.8)
        c.set_source_rgba(0.9, 0.75, 1.0, random.uniform(0.35, 0.9))
        c.arc(x, y, rr, 0, 2 * math.pi); c.fill()

    # haze over the ground
    h = cairo.LinearGradient(0, 380, 0, 512)
    h.add_color_stop_rgba(0, 0.55, 0.28, 0.85, 0.0)
    h.add_color_stop_rgba(1, 0.40, 0.18, 0.65, 0.45)
    c.set_source(h); c.rectangle(-200, 380, 912, 400); c.fill()

    s.write_to_png(path)

out = sys.argv[1]
draw(512, 0.0, f"{out}/icon-512.png")
draw(192, 0.0, f"{out}/icon-192.png")
draw(180, 0.0, f"{out}/apple-touch-icon.png")
draw(512, 0.18, f"{out}/icon-maskable-512.png")
