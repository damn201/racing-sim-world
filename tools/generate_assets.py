#!/usr/bin/env python3
"""
Racing Sim World - procedural asset generator (raw/source assets).
Generates, from the traced reference-map road network:
  assets/data/road-network.json   traced roads + zones (source of truth)
  src/world-data.js               same data for the playable game
  assets/models/*.obj + .mtl      terrain, roads, car, city, village, props
  assets/textures/*.png           procedural PBR-ish albedo textures
  assets/data/heightmap.png       16-bit-ish grayscale heightmap (8-bit PNG)
Run:  python3 tools/generate_assets.py
No third-party assets. Deterministic (seeded).
"""
import json, math, os, random
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
random.seed(201)
W, D = 2800, 1700          # world size in metres (x, z). North = -z.

# ---------------------------------------------------------------- road trace
# Hand-traced from assets/reference/map-referensi.png, then smoothed in-game
# with Catmull-Rom splines. Coordinates are metres, origin at map centre.
ROUTES = [
    # name, type, width, closed, points
    ("Tol Pesisir Selatan", "toll", 22, False,
     [(-1280, 420), (-1050, 520), (-760, 560), (-430, 520), (-80, 560),
      (300, 520), (650, 560), (980, 500), (1240, 380)]),
    ("Jalan Kota Barat", "asphalt", 16, True,
     [(-1240, -60), (-1120, -260), (-940, -300), (-860, -90), (-900, 170),
      (-1060, 330), (-1240, 260), (-1300, 60)]),
    ("Ring Kota Tengah", "asphalt", 16, True,
     [(-620, -190), (-430, -300), (-230, -210), (-210, 30), (-360, 210),
      (-590, 190), (-700, 10)]),
    ("Jalan Pegunungan Utara", "asphalt", 13, False,
     [(-940, -300), (-760, -520), (-560, -430), (-430, -640), (-210, -560),
      (-60, -720), (180, -610), (330, -430), (560, -500), (760, -330),
      (980, -430), (1180, -620), (1320, -560)]),
    ("Jalan Lintas Tengah", "asphalt", 15, False,
     [(-1240, 60), (-900, -20), (-620, -60), (-360, 40), (-60, -40),
      (260, 60), (560, -20), (840, 90), (1080, 20), (1260, 180)]),
    ("Jalan Pantai Timur", "asphalt", 13, False,
     [(1260, 180), (1160, 360), (980, 500), (1080, 300), (1240, 380)]),
    ("Jalan Desa Sawah", "dirt", 9, False,
     [(-1060, 330), (-820, 430), (-560, 350), (-300, 450), (-40, 360),
      (240, 440), (520, 350), (760, 430)]),
    ("Jalan Hutan Bukit", "dirt", 8, False,
     [(-430, -300), (-330, -520), (-90, -430), (90, -600), (300, -430),
      (430, -210), (330, 40)]),
    ("Jalan Nelayan", "dirt", 8, False,
     [(650, 560), (820, 650), (1030, 620), (1180, 700)]),
    ("Jalan Danau", "asphalt", 11, True,
     [(60, 210), (240, 130), (390, 230), (330, 400), (120, 420), (10, 320)]),
    ("Jalan Kota-Kota", "asphalt", 14, False,
     [(-900, 170), (-700, 10), (-590, 190), (-360, 210), (-80, 300),
      (120, 420), (300, 520)]),
    ("Jalan Tebing Sungai", "dirt", 8, False,
     [(560, -500), (650, -260), (560, -20), (650, 240), (650, 560)]),
]

ZONES = [
    # name, kind, x, z, radius
    ("Kota Barat", "city", -1050, 20, 330),
    ("Kota Tengah", "city", -430, -40, 300),
    ("Pegunungan Utara", "mountain", 80, -560, 620),
    ("Bukit Timur", "mountain", 900, -380, 420),
    ("Pantai Selatan", "beach", 250, 700, 760),
    ("Desa Sawah", "village", -520, 420, 380),
    ("Kampung Nelayan", "fishing", 1020, 640, 300),
    ("Hutan Bukit", "forest", -120, -430, 460),
    ("Danau Biru", "lake", 200, 290, 190),
    ("Sawah Timur", "rice", 620, 420, 330),
]

PEAKS = [  # x, z, height, sigma
    (-520, -560, 150, 300), (-80, -640, 210, 340), (330, -520, 170, 300),
    (760, -420, 140, 280), (1120, -560, 120, 240), (-900, -480, 90, 260),
    (80, -300, 80, 260), (560, -260, 95, 240),
]

def height(x, z):
    """Shared terrain height function (mirrored in src/main.js)."""
    h = 6.0 + 3.0 * math.sin(x * 0.004) * math.cos(z * 0.005)
    h += 2.0 * math.sin(x * 0.013 + z * 0.009)
    for px, pz, ph, sig in PEAKS:
        d2 = (x - px) ** 2 + (z - pz) ** 2
        h += ph * math.exp(-d2 / (2 * sig * sig))
    # coast: fall to sea toward south (+z) and far east/west edges
    coast = max(0.0, (z - 620) / 230.0)
    h = h * (1 - min(1.0, coast)) + (-6.0) * min(1.0, coast)
    edge = max(0.0, (abs(x) - 1280) / 160.0)
    h = h * (1 - min(1.0, edge)) + (-6.0) * min(1.0, edge)
    # flatten city pads
    for cx, cz, r, pad in [(-1050, 20, 340, 9.0), (-430, -40, 310, 10.0),
                           (1020, 640, 260, 4.0), (-520, 420, 360, 7.0)]:
        d = math.hypot(x - cx, z - cz)
        if d < r:
            t = max(0.0, 1 - d / r) ** 1.5
            h = h * (1 - t * 0.92) + pad * (t * 0.92)
    # lake basin
    d = math.hypot(x - 200, z - 290)
    if d < 200:
        t = max(0.0, 1 - d / 200) ** 1.4
        h = h * (1 - t) + 1.5 * t
    return h

# ---------------------------------------------------------------- OBJ writer
class Obj:
    def __init__(self, name):
        self.name, self.v, self.f, self.groups = name, [], [], []
    def vert(self, x, y, z):
        self.v.append((x, y, z)); return len(self.v)
    def face(self, idx, mat):
        self.f.append((mat, idx))
    def box(self, cx, cy, cz, sx, sy, sz, mat, ry=0.0):
        c, s = math.cos(ry), math.sin(ry)
        pts = []
        for dx, dy, dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                           (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:
            lx, lz = dx * sx / 2, dz * sz / 2
            pts.append(self.vert(cx + lx * c - lz * s, cy + dy * sy / 2,
                                 cz + lx * s + lz * c))
        for a, b, cc, d in [(3,2,1,0),(6,7,4,5),(7,3,0,4),(2,6,5,1),
                            (7,6,2,3),(0,1,5,4)]:
            self.face([pts[a], pts[b], pts[cc], pts[d]], mat)
    def save(self, path, mats):
        with open(path, "w") as fh:
            fh.write(f"# {self.name} - Racing Sim World procedural model\n")
            fh.write(f"mtllib {os.path.basename(path)[:-4]}.mtl\n")
            for x, y, z in self.v:
                fh.write(f"v {x:.2f} {y:.2f} {z:.2f}\n")
            cur = None
            for mat, idx in self.f:
                if mat != cur:
                    fh.write(f"usemtl {mat}\n"); cur = mat
                fh.write("f " + " ".join(str(i) for i in idx) + "\n")
        with open(path[:-4] + ".mtl", "w") as fh:
            for name, (r, g, b) in mats.items():
                fh.write(f"newmtl {name}\nKd {r} {g} {b}\nKa 0.15 0.15 0.15\n"
                         f"Ks 0.35 0.35 0.35\nNs 60\n\n")

MATS = {
    "grass": (0.24, 0.45, 0.18), "forest": (0.10, 0.32, 0.14),
    "rock": (0.42, 0.40, 0.38), "sand": (0.85, 0.76, 0.55),
    "rice": (0.45, 0.72, 0.25), "asphalt": (0.13, 0.13, 0.14),
    "dirt": (0.45, 0.33, 0.20), "concrete": (0.62, 0.62, 0.60),
    "building_a": (0.75, 0.72, 0.66), "building_b": (0.55, 0.62, 0.70),
    "building_c": (0.80, 0.60, 0.45), "roof_red": (0.62, 0.20, 0.14),
    "roof_dark": (0.20, 0.20, 0.22), "wood": (0.48, 0.32, 0.18),
    "wood_dark": (0.32, 0.20, 0.11), "car_red": (0.78, 0.03, 0.05),
    "car_black": (0.03, 0.03, 0.04), "glass": (0.08, 0.14, 0.20),
    "tire": (0.02, 0.02, 0.02), "rim": (0.55, 0.55, 0.58),
    "white": (0.92, 0.92, 0.92), "trunk": (0.30, 0.20, 0.12),
    "leaf": (0.13, 0.42, 0.16), "palm": (0.16, 0.50, 0.22),
}

def smooth(points, closed, samples_per=14):
    """Catmull-Rom sampling (matches THREE.CatmullRomCurve3 closely enough)."""
    pts = points[:]
    if closed:
        ext = [pts[-1]] + pts + [pts[0], pts[1]]
        spans = len(pts)
    else:
        ext = [pts[0]] + pts + [pts[-1]]
        spans = len(pts) - 1
    out = []
    for i in range(spans):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3] if i + 3 < len(ext) else ext[-1]
        for j in range(samples_per):
            t = j / samples_per; t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t +
                       (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 +
                       (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in range(2)))
    if not closed:
        out.append(pts[-1])
    return out

def build_terrain():
    o = Obj("terrain")
    nx, nz = 140, 86
    grid = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            x = -W / 2 + W * i / nx; z = -D / 2 + D * j / nz
            row.append(o.vert(x, height(x, z), z))
        grid.append(row)
    for j in range(nz):
        for i in range(nx):
            x = -W / 2 + W * (i + .5) / nx; z = -D / 2 + D * (j + .5) / nz
            h = height(x, z)
            mat = "sand" if h < 3.5 else "rock" if h > 95 else \
                  "forest" if h > 42 else "grass"
            o.face([grid[j][i], grid[j+1][i], grid[j+1][i+1], grid[j][i+1]], mat)
    o.save(os.path.join(ROOT, "assets/models/terrain.obj"), MATS)
    # heightmap
    img = Image.new("L", (512, 312))
    px = img.load()
    for j in range(312):
        for i in range(512):
            x = -W / 2 + W * i / 511; z = -D / 2 + D * j / 311
            px[i, j] = max(0, min(255, int((height(x, z) + 8) / 240 * 255)))
    img.save(os.path.join(ROOT, "assets/data/heightmap.png"))

def build_roads():
    o = Obj("road-network")
    for name, kind, width, closed, pts in ROUTES:
        path = smooth(pts, closed)
        mat = "dirt" if kind == "dirt" else "asphalt"
        left, right = [], []
        for i, (x, z) in enumerate(path):
            x2, z2 = path[min(i + 1, len(path) - 1)]
            x1, z1 = path[max(i - 1, 0)]
            dx, dz = x2 - x1, z2 - z1
            ln = math.hypot(dx, dz) or 1
            nx_, nz_ = -dz / ln, dx / ln
            hw = width / 2
            left.append(o.vert(x + nx_ * hw, height(x + nx_ * hw, z + nz_ * hw) + .18, z + nz_ * hw))
            right.append(o.vert(x - nx_ * hw, height(x - nx_ * hw, z - nz_ * hw) + .18, z - nz_ * hw))
        n = len(path) if closed else len(path) - 1
        for i in range(n):
            k = (i + 1) % len(path)
            o.face([left[i], left[k], right[k], right[i]], mat)
    o.save(os.path.join(ROOT, "assets/models/road-network.obj"), MATS)

def build_car():
    """Red widebody coupe in the spirit of the reference photo (original model)."""
    o = Obj("mobil-widebody-merah")
    # lower body, cabin, wide fenders, splitter, wing, diffuser
    o.box(0, .48, 0, 4.6, .62, 1.86, "car_red")
    o.box(.25, .92, 0, 2.3, .55, 1.62, "glass")
    o.box(.15, 1.22, 0, 2.0, .10, 1.55, "car_red")
    o.box(2.15, .42, 0, .55, .42, 1.95, "car_red")          # nose
    o.box(2.42, .16, 0, .55, .10, 2.15, "car_black")        # splitter
    o.box(-2.25, .45, 0, .45, .55, 1.95, "car_red")         # tail
    o.box(-2.42, .20, 0, .35, .28, 1.90, "car_black")       # diffuser
    for sx in (1.45, -1.45):
        for sz in (.98, -0.98):
            o.box(sx, .62, sz, 1.25, .55, .28, "car_red")   # wide fenders
            o.box(sx, .38, sz * 1.02, .78, .78, .30, "tire")
            o.box(sx, .38, sz * 1.10, .46, .46, .10, "rim")
    o.box(-2.05, 1.28, 0, .55, .07, 1.95, "car_black")      # GT wing
    for sz in (.65, -.65):
        o.box(-2.05, 1.0, sz, .10, .55, .08, "car_black")
    o.box(.2, .55, .96, 2.4, .34, .06, "white")             # livery panels
    o.box(.2, .55, -.96, 2.4, .34, .06, "white")
    o.box(1.15, .82, 0, 1.1, .10, 1.30, "car_black")        # hood vent
    o.save(os.path.join(ROOT, "assets/models/mobil-widebody.obj"), MATS)

def build_city_village():
    city, vil = Obj("kota-indonesia"), Obj("desa-kayu")
    for cx, cz, r, count in [(-1050, 20, 300, 130), (-430, -40, 270, 110)]:
        for _ in range(count):
            a, d = random.uniform(0, 6.283), r * math.sqrt(random.random())
            x, z = cx + d * math.cos(a), cz + d * math.sin(a) * .8
            w, dep = random.uniform(16, 42), random.uniform(16, 42)
            hgt = random.uniform(14, 95) * (1.25 - d / r)
            y = height(x, z)
            city.box(x, y + hgt / 2, z, w, hgt, dep,
                     random.choice(["building_a", "building_b", "building_c"]),
                     random.choice([0, 0, .4, -.4]))
            city.box(x, y + hgt + 1.2, z, w * .92, 2.4, dep * .92, "roof_dark")
    for cx, cz, r, count in [(-520, 420, 330, 70), (1020, 640, 240, 46),
                             (620, 420, 300, 40)]:
        for _ in range(count):
            a, d = random.uniform(0, 6.283), r * math.sqrt(random.random())
            x, z = cx + d * math.cos(a), cz + d * math.sin(a) * .75
            y = height(x, z)
            if y < 2.5: continue
            ry = random.uniform(0, 3.14)
            vil.box(x, y + 2.2, z, 11, 4.4, 9, "wood", ry)
            vil.box(x, y + 5.6, z, 13, 2.6, 11, "roof_red", ry)
    city.save(os.path.join(ROOT, "assets/models/kota-indonesia.obj"), MATS)
    vil.save(os.path.join(ROOT, "assets/models/desa-kayu.obj"), MATS)

def noise_texture(name, base, spread, size=256, lines=None):
    img = Image.new("RGB", (size, size), base)
    px = img.load()
    for j in range(size):
        for i in range(size):
            n = random.randint(-spread, spread)
            px[i, j] = tuple(max(0, min(255, c + n)) for c in base)
    if lines:
        dr = ImageDraw.Draw(img)
        lines(dr, size)
    img.save(os.path.join(ROOT, "assets/textures", name))

def build_textures():
    noise_texture("asphalt.png", (38, 38, 42), 14, size=512, lines=lambda d, s: (
        d.rectangle([s//2-3, 0, s//2+3, s//2], fill=(235, 220, 160)),
        d.rectangle([6, 0, 12, s], fill=(230, 230, 230)),
        d.rectangle([s-12, 0, s-6, s], fill=(230, 230, 230))))
    noise_texture("dirt-road.png", (122, 92, 58), 26)
    noise_texture("grass.png", (62, 112, 44), 30)
    noise_texture("sand.png", (216, 192, 140), 16)
    noise_texture("concrete.png", (158, 158, 152), 12)
    noise_texture("wood.png", (128, 86, 48), 18, lines=lambda d, s: [
        d.line([0, y, s, y], fill=(92, 60, 32), width=3) for y in range(0, s, 32)])
    noise_texture("roof-tiles.png", (150, 52, 36), 18, lines=lambda d, s: [
        d.line([0, y, s, y], fill=(105, 34, 24), width=4) for y in range(0, s, 24)])
    def windows(d, s):
        for y in range(14, s - 20, 36):
            for x in range(12, s - 18, 32):
                lit = random.random() < .25
                d.rectangle([x, y, x + 18, y + 24],
                            fill=(255, 214, 130) if lit else (40, 58, 76))
    noise_texture("building-facade.png", (196, 188, 172), 8, size=512, lines=windows)
    noise_texture("rice-field.png", (104, 172, 62), 22, lines=lambda d, s: (
        d.rectangle([0, 0, s, 8], fill=(140, 110, 66)),
        d.rectangle([0, 0, 8, s], fill=(140, 110, 66))))
    # PBR companion maps (tangent-space normal + roughness), procedural
    for name, strength, rough_base in [("asphalt", 34, 215), ("facade", 12, 175),
                                       ("wood", 22, 205), ("roof", 30, 190),
                                       ("ground", 20, 235)]:
        size = 256
        hgt = [[random.random() for _ in range(size)] for _ in range(size)]
        nimg = Image.new("RGB", (size, size)); npx = nimg.load()
        rimg = Image.new("L", (size, size)); rpx = rimg.load()
        for y in range(size):
            for x in range(size):
                dx = (hgt[y][(x + 1) % size] - hgt[y][(x - 1) % size]) * strength
                dy = (hgt[(y + 1) % size][x] - hgt[(y - 1) % size][x]) * strength
                inv = 1.0 / (dx * dx + dy * dy + 1) ** 0.5
                npx[x, y] = (int((-dx * inv * .5 + .5) * 255),
                             int((-dy * inv * .5 + .5) * 255),
                             int((inv * .5 + .5) * 255))
                rpx[x, y] = max(30, min(255, rough_base + random.randint(-40, 40)))
        nimg.save(os.path.join(ROOT, "assets/textures", f"{name}-normal.png"))
        rimg.save(os.path.join(ROOT, "assets/textures", f"{name}-roughness.png"))

def write_data():
    data = {
        "world": {"width": W, "depth": D, "units": "metres", "north": "-z"},
        "routes": [{"name": n, "type": t, "width": w, "closed": c,
                    "points": p} for n, t, w, c, p in ROUTES],
        "zones": [{"name": n, "kind": k, "x": x, "z": z, "radius": r}
                  for n, k, x, z, r in ZONES],
        "peaks": [{"x": x, "z": z, "height": h, "sigma": s}
                  for x, z, h, s in PEAKS],
    }
    with open(os.path.join(ROOT, "assets/data/road-network.json"), "w") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
    with open(os.path.join(ROOT, "src/world-data.js"), "w") as fh:
        fh.write("// Generated by tools/generate_assets.py - traced from the\n"
                 "// reference map. Edit the generator, not this file.\n")
        fh.write("export const WORLD = " + json.dumps(data) + ";\n")

if __name__ == "__main__":
    for d in ["assets/models", "assets/textures", "assets/data", "src"]:
        os.makedirs(os.path.join(ROOT, d), exist_ok=True)
    build_terrain(); build_roads(); build_car(); build_city_village()
    build_textures(); write_data()
    print("assets generated under", ROOT)
