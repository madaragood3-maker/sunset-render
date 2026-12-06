"""Framing / occlusion check on final.json: projects the hero's head at start, middle and end of every shot."""
import json, math, sys
F = json.load(open("projects/wadi/final.json", encoding="utf-8"))
shots = F["shots"]["shots"]; ASPECT = 0.75
def lerp(a, b, t): return [x + (y - x) * t for x, y in zip(a, b)]
def cam_at(c, f):
    k = c["keys"]; i = 1
    while i < len(k) - 1 and f > k[i]["f"]: i += 1
    a, b = k[i - 1], k[i]; t = 0 if a is b or b["f"] == a["f"] else max(0, min(1, (f - a["f"]) / (b["f"] - a["f"])))
    return lerp(a["pos"], b["pos"], t), lerp(a["target"], b["target"], t)
def track(keys, f, fk="f", vk="y"):
    if not keys: return 0.0
    if f <= keys[0][fk]: return keys[0][vk]
    for a, b in zip(keys, keys[1:]):
        if f <= b[fk]: return a[vk] + (b[vk] - a[vk]) * (f - a[fk]) / max(1e-6, b[fk] - a[fk])
    return keys[-1][vk]
def actor_at(a, f):
    x, z = a["pos"]
    if a.get("path"):
        p = a["path"]; x = track([{"f": q["f"], "v": q["pos"][0]} for q in p], f, "f", "v"); z = track([{"f": q["f"], "v": q["pos"][1]} for q in p], f, "f", "v")
    y = track(a["rise"], f) if a.get("rise") else 0.0
    return x, y, z
def project(p, cp, ct, fov):
    fw = [ct[i] - cp[i] for i in range(3)]; L = math.sqrt(sum(v * v for v in fw)); fw = [v / L for v in fw]
    up = [0, 1, 0]; rt = [fw[1] * up[2] - fw[2] * up[1], fw[2] * up[0] - fw[0] * up[2], fw[0] * up[1] - fw[1] * up[0]]
    Lr = math.sqrt(sum(v * v for v in rt)); rt = [v / Lr for v in rt]; u = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]]
    d = [p[i] - cp[i] for i in range(3)]; z = sum(d[i] * fw[i] for i in range(3))
    if z <= 0.3: return None
    th = math.tan(math.radians(fov) / 2)
    return (sum(d[i] * rt[i] for i in range(3)) / (z * th * ASPECT), sum(d[i] * u[i] for i in range(3)) / (z * th), z)
def hit(cp, tp, b):
    """segment cp->tp against an axis-aligned box item; returns True if blocked"""
    if b.get("opacity", 1) < 1 or b.get("shape") != "box" or any(b.get(k) for k in ("rotX", "rotY", "rotZ")): return False
    c = b["pos"]; h = [s / 2 for s in b["size"]]; t0, t1 = 0.0, 1.0
    for i in range(3):
        d = tp[i] - cp[i]
        if abs(d) < 1e-9:
            if cp[i] < c[i] - h[i] or cp[i] > c[i] + h[i]: return False
        else:
            a1, a2 = (c[i] - h[i] - cp[i]) / d, (c[i] + h[i] - cp[i]) / d
            if a1 > a2: a1, a2 = a2, a1
            t0, t1 = max(t0, a1), min(t1, a2)
            if t0 > t1: return False
    return t0 < 0.97 and t1 > 0.0 and t0 > 0.0
def inside(pt, b):
    if b.get("shape") != "box" or any(b.get(k) for k in ("rotX", "rotY", "rotZ")) or b.get("opacity", 1) < 1: return False
    return all(abs(pt[i] - b["pos"][i]) < b["size"][i] / 2 for i in range(3))
def water_level(s, pt, f):
    best = None
    for v in s["vfx"]:
        if v["type"] != "water": continue
        px, py, pz = v["pos"]; w, d = v.get("size", [40, 400])
        if abs(pt[0] - px) > w / 2 or abs(pt[2] - pz) > d / 2: continue
        y = py
        if v.get("move"):
            m = v["move"]; t = max(0, min(1, (f - m["f0"]) / max(1, m["f1"] - m["f0"]))); y = py + (m["to"][1] - py) * t
        best = y if best is None else max(best, y)
    return best
bad = 0
for s in shots:
    n = s["frames"]; boxes = [it for v in s["vfx"] if v["type"] == "props" for it in v["items"]]
    for f in sorted({0, n // 2, n - 1}):
        cp, ct = cam_at(s["camera"], f)
        for b in boxes:
            if inside(cp, b): bad += 1; print(f"{s['id']:<16} f{f:<3} CAMERA INSIDE solid {b['color']}@{[round(v) for v in b['pos']]}")
        wl = water_level(s, cp, f)
        if wl is not None and cp[1] < wl + 0.5: bad += 1; print(f"{s['id']:<16} f{f:<3} CAMERA UNDER WATER y={cp[1]:.1f} level={wl:.1f}")
        for a in s["actors"]:
            x, y, z = actor_at(a, f); head = (x, y + 4.4, z)
            pr = project(head, cp, ct, s["camera"].get("fov", 47)); msg = []
            if pr is None: msg.append("hero behind camera")
            else:
                nx, ny, d = pr; fy = (1 - ny) / 2
                if abs(nx) > 0.8: msg.append(f"hero off-centre x={nx:+.2f}")
                if fy < 0.05 or fy > 0.62: msg.append(f"head at {fy * 100:.0f}% of frame height")
                if d < 3.0: msg.append(f"too close {d:.1f}")
                blk = [b for b in boxes if hit(cp, head, b)]
                if blk: msg.append(f"head hidden behind {len(blk)} solid box(es) e.g. {blk[0]['color']}@{[round(v) for v in blk[0]['pos']]}")
            wl = water_level(s, head, f)
            if wl is not None and head[1] < wl + 0.2: msg.append(f"head under water (level {wl:.1f})")
            if msg: bad += 1; print(f"{s['id']:<16} f{f:<3} " + "; ".join(msg))
print("issues:", bad)
