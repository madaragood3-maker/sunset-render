"""story.json for 'The Wadi Flood' (Gulf-Arabic survival short, 9:16).  usage (from the studio folder): python3 projects/wadi/make_story.py
World (studs): the wadi runs along Z, the flood flows toward +Z. Dam far at z=-235. Car at (-2,0) facing +Z. Sandstone mesa west wall at x=12.5
(summit y=20). The hero climbs it with his back to the wall, facing -X toward the camera. Beyond the mesa to +X: dry dunes."""
import json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8")); W = D["words"]
FPS = 30; HOLD = 32
TOTAL = round(D["speech_end"] * FPS) + HOLD
fr = lambda i: round(W[i]["t"] * FPS)
sec = lambda i: W[i]["t"]

CUES = [0,6,10,14,16,19,24,28,31,33,36,39,42,44,46,49,52,57,60,63,68,71,76,78,82,87,88,90,94,95,100,105,108,110,113,116,118,122,126,130,136,142,148,152,156,160,164,167,172,174]
START = [fr(c) for c in CUES]
LEN = [(START[i + 1] if i + 1 < len(CUES) else TOTAL) - START[i] for i in range(len(CUES))]
shots = []

# ------------------------------------------------------------------ colours / looks
SAND, SAND2 = "#d7b98a", "#c8a672"
R1, R2, R3, R4, R5 = "#b98a5a", "#a87a4c", "#c99a68", "#8a6038", "#d3a872"
CONC, CONC2 = "#bdb6a8", "#a9a294"
MUD = dict(deep="#8b6a45", light="#a98557", line="#d8c3a0", foam="#efe6d6", lineAmount=0.5, foamAmount=0.16, flow=0.9, scale=0.3)

def sky(top, hor, haze, cl, cd, cover, seed=3, gh=0.45):
    return {"top": top, "horizon": hor, "gradientHeight": gh, "haze": haze, "hazeHeight": 0.05, "cloudLight": cl, "cloudDark": cd, "cloudCover": cover, "cloudScale": 1.1, "cloudSeed": seed}
MOODS = {
  "storm": {"sky": sky("#59626c", "#98a0a8", "#a9b0b6", "#8e97a1", "#424a54", 0.85, 4), "fog": {"color": "#8e959c", "density": 0.0026},
            "lights": {"hemi": {"sky": "#b9c3cc", "ground": "#7a6e5e", "intensity": 1.2}, "key": {"color": "#e8eef5", "intensity": 1.6, "from": [-0.45, 0.8, 0.5], "shadow": True}}},
  "clear": {"sky": sky("#6fa8d8", "#cfe3f0", "#e4eef5", "#ffffff", "#c2d0de", 0.35, 5, 0.4), "fog": {"color": "#d9e6ef", "density": 0.0012},
            "lights": {"hemi": {"sky": "#e6f0ff", "ground": "#b39a78", "intensity": 1.05}, "key": {"color": "#fff1d8", "intensity": 2.7, "from": [-0.5, 0.8, 0.5], "shadow": True}}},
  "dusk":  {"sky": sky("#3b3f6b", "#f09a5a", "#f7b27a", "#f2a070", "#5a4a6a", 0.5, 6, 0.5), "fog": {"color": "#c98b62", "density": 0.0021},
            "lights": {"hemi": {"sky": "#9a86a8", "ground": "#7a5a46", "intensity": 1.0}, "key": {"color": "#ffb26b", "intensity": 2.1, "from": [-0.3, 0.4, 0.9], "shadow": True}}},
}
GROUND = {"ground": {"dark": "#b08a5c", "light": "#e0c493", "straw": "#c9a46e", "strawCount": 500, "repeat": 40}, "houses": {"count": 0}}

# ------------------------------------------------------------------ prop helpers
def box(x, y, z, w, h, d, c, **k): return dict(shape="box", pos=[x, y, z], size=[w, h, d], color=c, **k)
def cyl(x, y, z, rt, h, rb, c, **k): return dict(shape="cyl", pos=[x, y, z], size=[rt, h, rb], color=c, **k)
def ball(x, y, z, r, c, **k): return dict(shape="ball", pos=[x, y, z], size=[r], color=c, **k)
def props(items): return {"type": "props", "items": items}
def water(l0, l1=None, pos=(0, -120), size=(44, 380), f0=0, f1=None, **kw):
    d = {"type": "water", "pos": [pos[0], l0, pos[1]], "size": list(size), **MUD, **kw}
    if l1 is not None and l1 != l0: d["move"] = {"to": [pos[0], l1, pos[1]], "f0": f0, "f1": f1 if f1 is not None else 9999, "ease": "linear"}
    return d
def rain(cx, cz, count=1500, cy=15): return {"type": "rain", "count": count, "box": [70, 36, 70], "centre": [cx, cy, cz], "length": 3.2, "width": 0.04, "opacity": 0.5, "color": "#cfd8e0"}

CX, CZ = -2.0, 0.0          # car centre
HX, HZ = -0.9, 1.2          # driver seat
RX, RZ = 11.4, -1.0
RZ2 = 3.6            # after the stings he side-steps past the end of the log         # hero position on the mesa wall

def world():
    it = []
    # wadi cliffs with strata, banks
    it += [box(-52, 23, -120, 30, 46, 380, R1), box(90, 23, -120, 30, 46, 380, R1)]
    for i, (y, c) in enumerate([(8, R4), (16, R5), (24, R4), (32, R5), (40, R4)]):
        it += [box(-36.6, y, -120, 0.8, 2.4, 380, c), box(74.6, y, -120, 0.8, 2.4, 380, c)]
    it += [box(-24.5, 1.5, -120, 5, 3, 380, SAND2)]
    # far mountains
    it += [cyl(-70, 40, -345, 0.5, 80, 70, "#8a6a4a"), cyl(40, 45, -365, 0.5, 90, 80, "#7d5f43"), cyl(130, 35, -335, 0.5, 70, 60, "#947352")]
    # mesa: west wall flat at x=12.5; the east side steps down into dry dunes
    it += [box(26.25, 4, -1, 27.5, 8, 24, R1), box(24.25, 11, -1, 23.5, 6, 20, R2), box(22.25, 17, -1, 19.5, 6, 16, R3)]
    for y, c in [(3, R4), (7.2, R5), (11.4, R4), (15.4, R5), (19.2, R4)]: it += [box(12.2, y, -1, 0.6, 1.0, 24 - (y > 8) * 4 - (y > 14) * 4, c)]
    it += [box(46, 2, -1, 12, 4, 26, SAND), box(56, 1, -1, 8, 2, 26, SAND2)]
    # a few boulders on the banks for scale
    it += [box(-30, 2, 14, 4, 4, 5, R2), box(-27, 1.2, -30, 3, 2.4, 4, R4), box(-31, 2.5, -70, 5, 5, 6, R2)]
    # dam
    it += [box(4, 22, -235, 150, 44, 16, CONC), box(4, 44.6, -235, 150, 1.2, 18, CONC2)]
    for x in range(-60, 80, 20): it += [box(x, 22, -226.6, 3, 40, 1.2, CONC2)]
    return it
WORLD = world()

def dam_extras(gates_open_f=None):
    """spillway gates (+ beacon and siren horn on the crest). gates_open_f: local frame the gates lift"""
    it = []
    for x in (-20, 4, 28):
        mv = {"move": {"to": [x, 25, -226.4], "f0": gates_open_f, "f1": gates_open_f + 24, "ease": "easeInOutQuad"}} if gates_open_f is not None else {}
        it += [box(x, 9, -226.4, 12, 16, 2, "#4a4a52", **mv)]
    it += [cyl(-30, 48, -235, 0.35, 6, 0.35, "#55555a"), cyl(-30, 51.2, -233.6, 0.5, 3, 1.6, "#d8d8d0", rotX=90)]
    return it
def beacon(blink=6, big=1.0):
    return [ball(-30, 52.5, -235, 1.3 * big, "#ff7a1a", glow=1.8, blink=blink), ball(-30, 52.5, -235, 2.1 * big, "#ffb060", glow=0.9, opacity=0.35, blink=blink)]

def car(glass_driver=True, glass_f=None):
    c = []
    c += [box(CX, 1.9, CZ + 0.3, 6, 2.4, 13, "#c0392b"), box(CX, 1.35, CZ + 0.3, 6.2, 0.5, 13.2, "#1d1d22")]
    for sx in (-3, 3):
        for z in (CZ + 3.3, CZ - 1.5): c += [box(CX + sx, 4.4, z, 0.35, 2.2, 0.35, "#8c2a20")]
    c += [box(CX, 5.65, CZ + 0.9, 6.4, 0.35, 5.2, "#8c2a20")]
    for sx in (-3.1, 3.1):
        for z in (CZ + 4.2, CZ - 3.6): c += [cyl(CX + sx, 1.4, z, 1.4, 0.9, 1.4, "#1a1a1a", rotZ=90)]
    for sx in (-2, 2): c += [box(CX + sx, 2.4, CZ + 6.85, 0.9, 0.6, 0.3, "#ffe9a0", glow=0.9)]
    c += [box(CX, 4.3, CZ + 3.3, 5.6, 2.4, 0.2, "#bfe3f2", opacity=0.3), box(CX, 4.4, CZ - 1.5, 5.6, 2.2, 0.2, "#bfe3f2", opacity=0.3)]
    c += [box(CX - 3.0, 4.4, CZ + 0.9, 0.18, 2.0, 4.6, "#bfe3f2", opacity=0.3)]
    if glass_driver: c += [box(CX + 3.0, 4.4, CZ + 0.9, 0.18, 2.0, 4.6, "#bfe3f2", opacity=0.3, **({"vanish": glass_f} if glass_f is not None else {}))]
    c += [box(CX + 3.1, 3.15, CZ + 1.6, 0.25, 0.3, 1.1, "#d6d6d6")]    # door handle
    return c

# ------------------------------------------------------------------ hero height while climbing (seconds -> studs)
CLIMB = [(18.5, 0), (21.0, 3.2), (22.2, 5.2), (22.7, 3.9), (23.6, 7.4), (24.6, 9.6), (26.1, 10.4), (27.1, 11.0), (33.0, 11.0), (35.2, 12.6), (38.3, 16.6), (39.45, 18.2), (39.95, 20.0), (99, 20.0)]
def Y(t):
    if t <= CLIMB[0][0]: return 0.0
    for (a, ya), (b, yb) in zip(CLIMB, CLIMB[1:]):
        if t <= b: return ya + (yb - ya) * (t - a) / (b - a)
    return 20.0
def rise_track(i, step=6):
    """rise keys for shot i from the climb curve"""
    n = LEN[i]; fs = list(range(0, n, step)) + [n - 1]
    return [{"f": f, "y": round(Y((START[i] + f) / FPS), 2)} for f in fs]
def ccam(i, dist=9.5, side=2.5, h=1.0, fov=47, ty=3.2, shake=None, dy=0.0, z=None):
    """camera that follows the climbing hero, looking +X at his front (he faces -X)"""
    n = LEN[i]; keys = []
    for u in (0.0, 0.5, 1.0):
        y = Y((START[i] + u * (n - 1)) / FPS) + dy
        zz = RZ if z is None else z
        keys.append({"u": u, "pos": [RX - dist, round(y + ty + h, 2), zz + side], "target": [RX, round(y + ty, 2), zz], **({"ease": "linear"} if u else {})})
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c

# ------------------------------------------------------------------ shot machinery
TALKERS = {"neutralTalk", "bigHappy", "smug", "angryTalk", "dotSmile", "worried", "deadpan", "happyArcs", "angryFrown", "nervous", "laugh", "eyesClosedTalk", "blank"}
PAIR = {"worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "dotSmile": "happyArcs", "happyArcs": "dotSmile", "hollowShock": "blank", "scream": "hollowShock",
        "grittedAngry": "angryFrown", "angryTalk": "angryFrown", "angryFrown": "grittedAngry", "bigHappy": "dotSmile", "smug": "dotSmile"}
def A(x, z, yaw=0, face="worried", faces=(), clips=(), rise=None, path=None, look=None, **kw):
    a = {"character": "hero", "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}] + [({"word": w, "v": v} if w >= 0 else {"f": -w - 1, "v": v}) for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if w >= 0 else {"clip": c, "at": -w - 1}) for c, w in clips]
    if rise is not None: a["rise"] = rise
    if path is not None: a["path"] = path
    if look: a["look"] = look
    a.update(kw); return a
def cam(p0, t0, p1=None, t1=None, fov=47, shake=None, ease="linear"):
    keys = [{"u": 0, "pos": list(p0), "target": list(t0)}, {"u": 1, "pos": list(p1 or p0), "target": list(t1 or t0), "ease": ease}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]
TREMBLE = lambda f=0, n=60: [{"f0": f, "f1": f + n, "ampDeg": [0.22, 0.3], "mode": "random"}]
def S(cue, sid, mood, actors, camera, vfx=(), sound=None, sfx=(), focus=(0, 2, 0), extent=30, rainfx=True, **over):
    i = len(shots); assert CUES[i] == cue, (i, CUES[i], cue)
    s = {"id": f"{i + 1:02d}_{sid}", "cue": cue, "set": "nightField", "setParams": GROUND, "look": "DAY_SUN", "lookOverrides": MOODS[mood],
         "shadow": {"focus": list(focus), "extent": extent}, "actors": actors, "camera": camera}
    for a in actors: a.setdefault("talk", None); a.pop("talk")
    s["vfx"] = list(vfx)
    sf = list(sfx)
    if sound in ("hit", "whoosh"): s["sound"] = sound
    elif sound: sf.append({"type": sound, "at": 0})
    if rainfx and mood == "storm": sf.append({"type": "rain_heavy", "at": 0, "dur": "shot", "gain": -12})
    if sf: s["sfx"] = sf
    s.update(over); shots.append(s)
def tw(i, n=None): return LEN[i] if n is None else n

# ================================================================ 1. the flood arrives (0 - 9.5 s)
# 0  "لو نزل عليك السيل في الوادي" : dry wadi, the flood front rushes in
S(0, "front", "storm", [], cam((24, 13, 58), (0, 4, -60), (12, 8, 34), (0, 3, -40)),
  vfx=[props(WORLD), water(0.5, pos=(0, -190), size=(44, 120), f0=0, f1=LEN[0], move=None) if False else {"type": "water", "pos": [0, 0.5, -190], "size": [44, 120], **MUD, "move": {"to": [0, 0.5, -70], "f0": 0, "f1": 52, "ease": "easeOutQuad"}},
       props([box(0, 1.1, -130, 44, 2.2, 5, "#f4efe6", move={"to": [0, 1.1, -10], "f0": 0, "f1": 52, "ease": "easeOutQuad"})]), rain(0, -40)],
  sound="whoosh_air", sfx=[{"type": "thunder", "at": 20, "gain": -8}], focus=(0, 2, -20), extent=60)
# 6  "وسيارتك وقفت ... وما تدري": car stalled, hero worried then blank
S(6, "stalled", "storm", [A(HX, HZ, 0, "worried", faces=[(8, "blank"), (9, "nervous")], rise=[{"f": 0, "y": -0.4}], look=[0.0, 0.03])],
  cam((CX + 3.5, 5.6, CZ + 13), (HX, 4.1, HZ), (CX + 2.3, 5.2, CZ + 9.4), (HX, 4.1, HZ)),
  vfx=[props(WORLD + car()), water(1.0), {"type": "steam", "pos": [CX, 3.4, CZ + 5.2], "count": 10, "spread": 3, "rise": 5, "size": 4.5, "period": 70, "opacity": 0.35, "color": "#d9d9d9"}, rain(CX, CZ)],
  focus=(CX, 3, CZ), extent=22)
# 10 "إن السد فوقك": the dam, high and far upstream
S(10, "dam", "storm", [], cam((10, 9, -95), (4, 30, -235), (6, 12, -125), (4, 33, -235)),
  vfx=[props(WORLD + dam_extras() + beacon(8)), water(1.0), rain(0, -120, 1800, 20)], sound="whoosh_air", focus=(4, 20, -150), extent=90)
# 14 "على بُعد كيلوين": aerial, the long valley between car and dam
S(14, "twokm", "storm", [], cam((44, 96, 92), (0, 16, -110), (30, 88, 66), (0, 16, -110)),
  vfx=[props(WORLD + car() + dam_extras() + beacon(8)), water(1.2, pos=(0, -120)), rain(0, -60, 1500, 30)], focus=(0, 10, -80), extent=120)

# ================================================================ 2. out of the car (6.1 - 17 s)
# 16 "تطلع من السيارة": hero decides, water rising
S(16, "decide", "storm", [A(HX, HZ, 0, "worried", faces=[(17, "grittedAngry")], rise=[{"f": 0, "y": -0.4}], look=[0.03, 0.0])],
  cam((CX + 2.6, 4.9, CZ + 8.8), (HX, 4.0, HZ), (CX + 1.2, 4.6, CZ + 7.0), (HX, 4.0, HZ)),
  vfx=[props(WORLD + car()), water(1.2, 2.2, f0=0, f1=LEN[3 + 1]), rain(CX, CZ)], focus=(CX, 3, CZ), extent=22)
# 19 "قبل لا يوصل الماي للقزاز": water climbs the side window, hero looks down at it
S(19, "water-glass", "storm", [A(HX, HZ, 90, "scream", faces=[(22, "nervous")], rise=[{"f": 0, "y": -0.4}], look=[0.0, 0.04])],
  cam((CX + 10.5, 3.3, CZ + 2.4), (CX + 1.0, 3.6, CZ + 1.0), (CX + 7.5, 3.9, CZ + 1.8), (CX + 1.0, 3.8, CZ + 1.1)),
  vfx=[props(WORLD + car()), water(2.2, 3.3, f0=0, f1=LEN[5]), rain(CX, CZ)], sfx=[{"type": "drip", "at": 6, "gain": -6}], focus=(CX, 3, CZ), extent=22)
# 24 "تحاول تفتح الباب": both hands shove the door
S(24, "push", "storm", [A(HX, HZ, 90, "grittedAngry", faces=[(26, "angryFrown"), (27, "grittedAngry")], clips=[("pushDoor", 0)], rise=[{"f": 0, "y": -0.4}])],
  cam((CX + 9, 4.9, CZ + 4.8), (CX + 0.2, 3.9, CZ + 1.2), (CX + 7.4, 4.5, CZ + 3.6), (CX + 0.2, 3.9, CZ + 1.2), shake=TREMBLE(0, 70)),
  vfx=[props(WORLD + car()), water(3.3), rain(CX, CZ)], sound="hit", focus=(CX, 3, CZ), extent=22)
# 28 "لكن ضغط الماي يمنعك": camera at water level, the current shoves the car door
S(28, "pressure", "storm", [A(HX, HZ, 90, "worried", faces=[(29, "nervous"), (30, "worried")], clips=[("pushDoor", 0)], rise=[{"f": 0, "y": -0.4}])],
  cam((CX + 13, 4.6, CZ - 3.5), (CX + 1.0, 3.6, CZ + 1.5), (CX + 10, 4.8, CZ - 1.5), (CX + 1.0, 3.9, CZ + 1.4), shake=TREMBLE(0, 90)),
  vfx=[props(WORLD + car()), water(3.5, 3.7, f0=0, f1=LEN[7]), rain(CX, CZ)], sfx=[{"type": "riser_fear", "at": 0, "gain": -6}], focus=(CX, 3, CZ), extent=22)
# 31 "تكسر القزاز": elbow smash, glass goes at the 'القزاز' word
S(31, "smash", "storm", [A(HX, HZ, 90, "grittedAngry", faces=[(32, "angryTalk")], clips=[("smashGlass", 0)], rise=[{"f": 0, "y": -0.4}])],
  cam((CX + 8.2, 4.7, CZ + 3.8), (CX + 0.5, 4.1, CZ + 1.2), (CX + 7.0, 4.5, CZ + 3.0), (CX + 0.5, 4.1, CZ + 1.2), shake=IMPACT(0)),
  vfx=[props(WORLD + car(True, fr(32) - START[8] + 2) + [box(CX + 3.2 + 0.4 * k, 4.4 + (k % 3) * 0.5, CZ + 0.2 + 0.7 * k, 0.5, 0.5, 0.15, "#bfe3f2", opacity=0.6, appear=fr(32) - START[8] + 2,
                                                     move={"to": [CX + 4.4 + 0.6 * k, 2.8, CZ + 0.4 + 0.9 * k], "f0": fr(32) - START[8] + 2, "f1": fr(32) - START[8] + 16, "ease": "easeOutQuad"}) for k in range(5)]),
       water(3.7), rain(CX, CZ)], sound="hit", sfx=[{"type": "pop_c", "word": 32, "gain": -2}], focus=(CX, 3, CZ), extent=22)
# 33 "وتطلع من الدريشة": out through the window and into the water
S(33, "out", "storm", [A(HX, HZ, 90, "scream", faces=[(35, "worried")], clips=[("castUpBoth", 0)],
                         rise=[{"f": 0, "y": -0.4}, {"f": 10, "y": 1.6, "ease": "easeOutQuad"}, {"f": LEN[9] - 1, "y": 0.0}],
                         path=[{"f": 0, "pos": [HX, HZ]}, {"f": 10, "pos": [HX + 1.6, HZ - 0.2]}, {"f": LEN[9] - 1, "pos": [HX + 4.9, HZ - 0.6]}])],
  cam((CX + 10.5, 5.6, CZ + 5.2), (CX + 2.0, 3.6, CZ + 0.6), (CX + 10.2, 4.7, CZ + 4.6), (CX + 3.6, 3.2, CZ + 0.4)),
  vfx=[props(WORLD + car(False)), water(3.7), rain(CX + 3, CZ)], sfx=[{"type": "splash", "at": 14, "gain": -4}, {"type": "whoosh_quick", "at": 0}], focus=(CX + 2, 3, CZ), extent=24)
# 36 "الماي وصل صدرك": chest-deep, wading toward the rock
S(36, "chest", "storm", [A(3.8, 1.2, 0, "scream", faces=[(37, "nervous"), (38, "worried")], clips=[("walk", 0)],
                           path=[{"f": 0, "pos": [3.8, 1.2]}, {"f": LEN[10] - 1, "pos": [6.4, 0.6]}], look=[0.03, 0.02])],
  cam((8.4, 4.8, 10.4), (4.6, 3.9, 1.0), (7.9, 4.5, 7.2), (6.0, 3.7, 0.6)),
  vfx=[props(WORLD + car(False)), water(3.5, 3.9, f0=0, f1=LEN[10]), rain(5, 1)], focus=(5, 3, 1), extent=22)

# ================================================================ 3. the rock (17 - 42 s)
# 39 "تشوف صخرة عالية": hero spots the mesa, camera tilts up it
S(39, "spot", "storm", [A(6.6, 0.6, 90, "worried", faces=[(40, "hollowShock")], look=[0.05, -0.02])],
  cam((1.8, 5.4, 6.2), (6.6, 4.5, 0.6), (-1.0, 5.2, 6.4), (9.5, 7.0, 0.0), ease="easeInOutQuad"),
  vfx=[props(WORLD), water(3.9, 4.1, f0=0, f1=LEN[11]), rain(6, 0)], focus=(8, 8, 0), extent=36)
# 42 "وتتسلقها": the climb begins
S(42, "climb1", "storm", [A(RX, RZ, -90, "worried", faces=[(43, "nervous")], clips=[("climbLoop", 0)], rise=rise_track(12))], ccam(12, h=2.0),
  vfx=[props(WORLD), water(4.1, 4.9, f0=0, f1=LEN[12]), rain(RX, RZ)], sfx=[{"type": "whoosh_short", "at": 0}], focus=(RX, 4, RZ), extent=24)
# 44 "الصخرة رملية": sand crumbles around the hand
S(44, "sandy", "storm", [A(RX, RZ, -90, "nervous", faces=[(45, "worried")], clips=[("climbLoop", 0)], rise=rise_track(13))],
  ccam(13, dist=6.2, side=3.4, h=0.6, ty=4.8),
  vfx=[props(WORLD + [box(RX + 0.1, Y(sec(44)) + 5.5 + 0.55 * k, RZ - 1.4 + 0.7 * k, 0.45, 0.45, 0.45, "#b98a5a",
                           move={"to": [RX - 1.2 - 0.3 * k, Y(sec(44)) + 0.5, RZ - 1.4 + 0.9 * k], "f0": 4 + 3 * k, "f1": 24 + 3 * k, "ease": "easeInQuad"}) for k in range(7)]),
       water(4.9, 5.5, f0=0, f1=LEN[13]), rain(RX, RZ)], sfx=[{"type": "drip", "at": 5, "gain": -8}], focus=(RX, 5, RZ), extent=24)
# 46 "وكل ما تمسك حصاة": reaching for a pebble
S(46, "grab", "storm", [A(RX, RZ, -90, "worried", faces=[(48, "hollowShock")], clips=[("climbLoop", 0), ("reachUp", fr(48) - START[14])], rise=rise_track(14))],
  ccam(14, dist=7.4, side=2.2, h=0.8, ty=4.4),
  vfx=[props(WORLD + [ball(RX - 0.2, Y(sec(48)) + 6.1, RZ - 1.05, 0.38, "#9a8a78")]), water(5.5, 6.3, f0=0, f1=LEN[14]), rain(RX, RZ)], focus=(RX, 6, RZ), extent=24)
# 49 "حصاة تتفكك بيدك": the pebble falls apart, he slips
S(49, "slip", "storm", [A(RX, RZ, -90, "scream", faces=[(51, "hollowShock")], clips=[("slip", 0)], rise=rise_track(15, 4))],
  ccam(15, dist=7.0, side=2.0, h=0.7, ty=4.4, shake=IMPACT(0)),
  vfx=[props(WORLD + [box(RX - 0.2 + 0.1 * k, Y(sec(49)) + 6.0, RZ - 1.0 + 0.15 * k, 0.3, 0.3, 0.3, "#9a8a78", move={"to": [RX - 1.6 - 0.5 * k, Y(sec(49)) - 2.0, RZ - 0.4 + 0.6 * k], "f0": 8, "f1": 26, "ease": "easeInQuad"}) for k in range(6)]),
       water(6.3, 6.9, f0=0, f1=LEN[15]), rain(RX, RZ)], sound="hit", sfx=[{"type": "pop_b", "at": 8, "gain": -4}], focus=(RX, 5, RZ), extent=24)
# 52 "وصلت نص الصخرة، والماي وراك": mid-way, water rising below
S(52, "halfway", "storm", [A(RX, RZ, -90, "nervous", faces=[(55, "scream")], clips=[("climbLoop", 0)], rise=rise_track(16))],
  cam((RX - 15, 17.0, RZ + 12), (RX, 8.6, RZ), (RX - 13, 18.5, RZ + 6), (RX, 9.6, RZ), ease="easeInOutQuad"),
  vfx=[props(WORLD), water(6.9, 8.2, f0=0, f1=LEN[16]), rain(RX - 4, RZ)], sfx=[{"type": "riser", "at": 0, "lead": 0, "gain": -6}], focus=(RX, 9, RZ), extent=30)
# 57 "تمد يدك وتمسك جذع شجرة": the hand finds a log
LOG = [cyl(11.4, 17.0, -2.0, 0.75, 8, 0.75, "#6a4a32", rotX=90), box(11.4, 17.0, -2.0, 0.9, 0.9, 8.2, "#7a5a3c")]
S(57, "log", "storm", [A(RX, RZ, -90, "worried", faces=[(59, "bigHappy")], clips=[("climbLoop", 0), ("hangOnArm", fr(59) - START[17])], rise=rise_track(17))], ccam(17, dist=8.2, side=2.4, h=1.0, ty=4.6),
  vfx=[props(WORLD + LOG), water(8.2, 9.0, f0=0, f1=LEN[17]), rain(RX, RZ)], sfx=[{"type": "pop_soft_in", "word": 59, "gain": -2}], focus=(RX, 12, RZ), extent=26)
# 60 "جذع شجرة معترض": the log across the wall, wide
S(60, "log-wide", "storm", [A(RX, RZ, -90, "dotSmile", faces=[(62, "worried")], clips=[("hangOnArm", 0)], rise=[{"f": 0, "y": 11.0}])],
  cam((RX - 9.5, 14.2, RZ + 8.0), (RX, 14.8, RZ), (RX - 7.5, 15.0, RZ + 6.0), (RX, 15.6, RZ), ease="easeInOutQuad"),
  vfx=[props(WORLD + LOG), water(9.0, 9.4, f0=0, f1=LEN[18]), rain(RX, RZ)], focus=(RX, 12, RZ), extent=26)

# ================================================================ 4. the wasps (28.8 - 38.3 s)
NEST = [ball(10.7, 16.0, -4.4, 1.5, "#9a7a4a"), ball(10.4, 15.6, -4.8, 0.4, "#3a2a1a"), ball(10.2, 16.3, -4.0, 0.35, "#3a2a1a")]
def wasps(n, seed_f=0, spread=2.8, cx=10.5, cy=16.3, cz=-4.2, rate=1):
    out = []
    for k in range(n):
        a = k * 2.399
        x0, y0, z0 = cx - 0.5 + 0.5 * math.cos(a), cy + 0.4 * math.sin(a * 1.3), cz + 0.5 * math.sin(a)
        out += [ball(x0, y0, z0, 0.22, "#f2c230" if k % 2 == 0 else "#1c1c1c", blink=3 if k % 3 == 0 else None, move={"to": [RX - 0.6 + spread * 0.5 * math.cos(a * 1.7), cy - 1.2 + k * 0.1, RZ - 1.0 + spread * 0.5 * math.sin(a * 1.7)],
                                                                  "f0": seed_f + k, "f1": seed_f + 18 + 2 * k, "ease": "easeInOutQuad"})]
    return [dict((kk, v) for kk, v in o.items() if v is not None) for o in out]
# 63 "لكن الجذع فيه عش دبابير": notice the nest
S(63, "nest", "storm", [A(RX, RZ, -90, "worried", faces=[(65, "hollowShock")], clips=[("hangOnArm", 0)], rise=[{"f": 0, "y": 11.0}], look=[0.0, -0.04])],
  cam((RX - 9.0, 14.6, RZ + 7.6), (RX, 14.6, RZ), (RX - 5.2, 16.0, RZ - 1.6), (10.7, 16.0, -4.3), ease="easeInOutQuad"),
  vfx=[props(WORLD + LOG + NEST), water(9.4, 9.8, f0=0, f1=LEN[19]), rain(RX, RZ)], sfx=[{"type": "pop_soft", "word": 65, "gain": -2}], focus=(RX, 13, RZ), extent=26)
# 68 "وتنلدغ": the swarm hits
S(68, "stings1", "storm", [A(RX, RZ, -90, "scream", faces=[(69, "hollowShock")], clips=[("hangOnArm", 0), ("shakeHand", 8)], rise=[{"f": 0, "y": 11.0}])],
  cam((RX - 6.6, 14.2, RZ + 3.4), (RX, 15.2, RZ - 0.8), (RX - 6.0, 14.4, RZ + 3.0), (RX, 15.2, RZ - 0.8), shake=IMPACT(0)),
  vfx=[props(WORLD + LOG + NEST + wasps(12, 2)), water(9.8, 10.1, f0=0, f1=LEN[20]), rain(RX, RZ)], sound="hit", sfx=[{"type": "hiss", "at": 0, "gain": -10}, {"type": "pop_c", "at": 8, "gain": -4}], focus=(RX, 13, RZ), extent=26)
# 71 "أكثر من مرة قبل ما تقدر تطلع": more stings, he grits his teeth, then hauls up
S(71, "stings2", "storm", [A(RX, RZ, -90, "grittedAngry", faces=[(72, "scream"), (74, "grittedAngry")], clips=[("hangOnArm", 0), ("shakeHand", 6), ("climbOne", fr(75) - START[21])],
                             rise=[{"f": 0, "y": 11.0}, {"f": fr(75) - START[21], "y": 11.0}, {"f": LEN[21] - 1, "y": round(Y(sec(76)), 2)}],
                             path=[{"f": 0, "pos": [RX, RZ]}, {"f": fr(75) - START[21], "pos": [RX, RZ]}, {"f": LEN[21] - 1, "pos": [RX, RZ2]}])],
  cam((RX - 6.2, 14.5, RZ + 3.0), (RX, 15.0, RZ), (RX - 8.0, 15.6, RZ2 + 2.6), (RX, 16.6, RZ2), shake=TREMBLE(0, 40)),
  vfx=[props(WORLD + LOG + NEST + wasps(14, 0, 3.0)), water(10.1, 10.9, f0=0, f1=LEN[21]), rain(RX, RZ)], sfx=[{"type": "hiss", "at": 0, "gain": -10}, {"type": "pop_b", "at": 10, "gain": -5}], focus=(RX, 13, RZ), extent=26)

# ================================================================ 5. one hand (33.9 - 39 s)
# 76 "يدك انتفخت": the stung hand swells
HAND = lambda y: (RX - 0.1, y + 6.1, RZ2 - 1.05)
S(76, "swollen", "storm", [A(RX, RZ2, -90, "scream", faces=[(77, "hollowShock")], clips=[("hangOnArm", 0)], rise=[{"f": 0, "y": round(Y(sec(76)), 2)}])],
  cam((RX - 7.4, Y(sec(76)) + 6.0, RZ2 + 2.6), (RX, Y(sec(76)) + 5.0, RZ2 - 0.5), (RX - 6.6, Y(sec(76)) + 5.8, RZ2 + 1.6), (RX, Y(sec(76)) + 5.1, RZ2 - 0.6)),
  vfx=[props(WORLD + LOG + [ball(*HAND(Y(sec(76))), 0.55, "#d98a7a", vanish=fr(77) - START[22] + 1), ball(*HAND(Y(sec(76))), 1.05, "#d2625a", appear=fr(77) - START[22] + 1)]), water(10.9, 11.3, f0=0, f1=LEN[22]), rain(RX, RZ)],
  sfx=[{"type": "bell_pop", "word": 77, "gain": -4}], focus=(RX, 14, RZ), extent=26)
# 78 "ما بقى لك إلا يد وحدة": looks at the one good hand
S(78, "one", "storm", [A(RX, RZ2, -90, "nervous", faces=[(80, "worried"), (82, "hollowShock")], clips=[("hangOnLeft", 0)], rise=[{"f": 0, "y": round(Y(sec(78)), 2)}], look=[0.0, -0.03])],
  cam((RX - 8.0, Y(sec(78)) + 4.6, RZ2 + 2.6), (RX, Y(sec(78)) + 4.6, RZ2), (RX - 6.4, Y(sec(78)) + 5.2, RZ2 + 1.2), (RX, Y(sec(78)) + 4.9, RZ2)),
  vfx=[props(WORLD + LOG), water(11.3, 11.7, f0=0, f1=LEN[23]), rain(RX, RZ)], focus=(RX, 14, RZ), extent=26)
# 82 "تقدر تعتمد عليها": one-armed haul
S(82, "haul", "storm", [A(RX, RZ2, -90, "grittedAngry", faces=[(85, "scream")], clips=[("climbOne", 0)], rise=rise_track(24))], ccam(24, dist=8.4, side=2.0, h=0.8, ty=4.4, z=RZ2),
  vfx=[props(WORLD + LOG), water(11.7, 12.2, f0=0, f1=LEN[24]), rain(RX, RZ)], sfx=[{"type": "riser", "at": 0, "lead": 0, "gain": -8}], focus=(RX, 17, RZ), extent=26)

# ================================================================ 6. the summit (38.3 - 43 s)
# 87 "وأخيرًا": just below the lip
S(87, "almost", "storm", [A(RX, RZ2, -90, "grittedAngry", faces=[(88, "worried")], clips=[("climbOne", 0)], rise=rise_track(25))], ccam(25, dist=9.0, side=2.6, h=1.2, ty=4.0, z=RZ2),
  vfx=[props(WORLD + LOG), water(12.2, 12.5, f0=0, f1=LEN[25]), rain(RX, RZ)], focus=(RX, 17, RZ), extent=26)
# 88 "وصلت القمة": over the edge, standing on the summit
SX, SZ = 17.0, -1.0
S(88, "top", "clear", [A(RX + 3.0, SZ, -90, "bigHappy", faces=[(89, "dotSmile")], clips=[("armsUp", 0)], rise=[{"f": 0, "y": 20.0}], path=[{"f": 0, "pos": [RX + 0.2, RZ2]}, {"f": 14, "pos": [RX + 3.2, SZ]}, {"f": LEN[26] - 1, "pos": [RX + 3.2, SZ]}])],
  cam((RX - 9.0, 21.6, SZ + 5.5), (RX + 1.6, 24.0, SZ), (RX - 7.2, 25.4, SZ + 4.2), (RX + 3.2, 24.3, SZ), ease="easeOutQuad"),
  vfx=[props(WORLD + LOG), water(12.5, 12.9, f0=0, f1=LEN[26])], sfx=[{"type": "crowd_cheer", "at": 0, "gain": -16}], focus=(RX + 3, 22, SZ), extent=26, rainfx=False)
# 90 "تتنفس وتظن إنك نجوت": panting, then relief
S(90, "relief", "clear", [A(SX, SZ + 0.4, -35, "eyesClosedTalk", faces=[(91, "dotSmile"), (93, "happyArcs")], clips=[("pant", 0)], rise=[{"f": 0, "y": 20.0}])],
  cam((SX - 5.2, 23.8, SZ + 8.4), (SX, 23.3, SZ + 0.4), (SX - 3.8, 24.2, SZ + 6.2), (SX, 23.6, SZ + 0.4)),
  vfx=[props(WORLD + LOG), water(12.9, 13.3, f0=0, f1=LEN[27])], focus=(SX, 22, SZ), extent=26, rainfx=False)

# ================================================================ 7. the light (43 - 52 s)
BEACON_FAR = beacon(7)
# 94 "وفجأة": head snaps toward the valley
S(94, "sudden", "dusk", [A(SX, SZ + 0.4, 180, "hollowShock", faces=[(95, "scream")], clips=[("frozenFear", 0)], rise=[{"f": 0, "y": 20.0}])],
  cam((SX + 2.2, 23.0, SZ - 8.4), (SX, 23.8, SZ + 0.4), (SX + 1.4, 23.2, SZ - 6.8), (SX, 23.9, SZ + 0.4), shake=IMPACT(0)),
  vfx=[props(WORLD + LOG + dam_extras() + BEACON_FAR), water(13.3, 13.6, f0=0, f1=LEN[28])], sound="hit", sfx=[{"type": "riser_burst", "at": 0, "lead": 0, "gain": -6}], focus=(SX, 22, SZ), extent=26, rainfx=False)
# 95 "تشوف نور يلمع من بعيد": over his shoulder, the faraway light blinks
S(95, "far-light", "dusk", [A(SX, SZ + 0.2, 180, "hollowShock", clips=[("pointFar", 0)], rise=[{"f": 0, "y": 20.0}], look=[0.0, -0.02])],
  cam((SX + 1.6, 23.2, SZ + 7.5), (SX - 3.0, 30.5, -90), (SX + 1.0, 24.6, SZ + 3.8), (-30, 46, -235), ease="easeInOutQuad"),
  vfx=[props(WORLD + LOG + dam_extras() + BEACON_FAR), water(13.6, 14.4, f0=0, f1=LEN[29])], sfx=[{"type": "pop_soft_in", "at": 20, "gain": -4}], focus=(SX, 22, SZ), extent=26, rainfx=False)
# 100 "تفرح وتبدأ تلوّح بيدك": he waves with joy
S(100, "wave", "dusk", [A(SX, SZ + 0.2, 180 + 0, "bigHappy", faces=[(102, "laugh")], clips=[("waveBoth", 0)], rise=[{"f": 0, "y": 20.0}], look=[0.0, 0.0])],
  cam((SX + 3.6, 24.2, SZ + 8.0), (SX, 23.8, SZ), (SX + 2.0, 24.4, SZ + 6.0), (SX, 24.0, SZ)),
  vfx=[props(WORLD + LOG + dam_extras() + BEACON_FAR), water(14.4, 15.0, f0=0, f1=LEN[30])], sound="whoosh_short", focus=(SX, 22, SZ), extent=26, rainfx=False)
# 105 "سيارة إنقاذ": what he imagines - a rescue truck racing up the valley
RES = [box(-8, 2.2, -52, 5, 2.6, 11, "#f4f4f4"), box(-8, 4.5, -50, 5, 2.2, 5, "#f4f4f4"), box(-8, 2.5, -57.6, 5.2, 0.6, 0.3, "#c0392b"), box(-5.45, 3.0, -52, 0.1, 1.6, 4.0, "#c0392b"),
       box(-8, 5.8, -51, 4.4, 0.5, 0.9, "#ff3030", glow=1.4, blink=4), box(-8, 5.8, -51, 4.4, 0.5, 0.9, "#3070ff", glow=1.4, blink=4, appear=2)]
S(105, "rescue", "dusk", [A(SX, SZ + 0.2, 180, "bigHappy", faces=[(107, "happyArcs")], clips=[("waveBoth", 0)], rise=[{"f": 0, "y": 20.0}])],
  cam((SX + 1.8, 25.0, SZ + 7.0), (SX - 4, 19, -40), (SX + 0.8, 24.8, SZ + 5.6), (SX - 7, 14, -52), ease="easeInOutQuad"),
  vfx=[props(WORLD + LOG + dam_extras() + BEACON_FAR + [dict(r, move={"to": [r["pos"][0], r["pos"][1], r["pos"][2] + 26], "f0": 0, "f1": LEN[31], "ease": "linear"}) if "move" not in r else r for r in RES]), water(15.0, 15.5, f0=0, f1=LEN[31])],
  sfx=[{"type": "bell_pop", "at": 0, "gain": -6}], focus=(SX, 22, SZ), extent=26, rainfx=False)

# ================================================================ 8. the siren (49.6 - 57 s)
# 108 "لكن الصدمة": face drops, the truck vanishes
S(108, "shock", "dusk", [A(SX, SZ + 0.6, 0, "bigHappy", faces=[(109, "hollowShock")], clips=[("frozenFear", fr(109) - START[32])], rise=[{"f": 0, "y": 20.0}])],
  cam((SX + 1.6, 23.7, SZ + 7.2), (SX, 23.6, SZ + 0.6), (SX + 0.6, 23.8, SZ + 4.4), (SX, 23.7, SZ + 0.6), shake=TREMBLE(fr(109) - START[32], 40)),
  vfx=[props(WORLD + LOG), water(15.5, 15.9, f0=0, f1=LEN[32])], sound="hit", sfx=[{"type": "riser_fear", "at": 0, "gain": -8}], focus=(SX, 22, SZ), extent=26, rainfx=False)
# 110 "النور مو نجدة": the light is the dam's beacon
S(110, "beacon", "dusk", [], cam((-8, 42, -170), (-30, 51.5, -235), (-20, 47, -200), (-30, 51.8, -235), shake=TREMBLE(0, 50)),
  vfx=[props(WORLD + dam_extras() + beacon(6, 1.6)), water(1.0)], sfx=[{"type": "thunder", "at": 0, "gain": -6}, {"type": "pop_c", "at": 30, "gain": -6}], focus=(-20, 40, -200), extent=70, rainfx=False)
# 113 "هذا بوري السد": the siren horn up close
S(113, "siren", "dusk", [], cam((-24.5, 50.4, -226), (-30, 50.6, -233.8), (-26.4, 50.7, -229), (-30, 50.8, -233.8)),
  vfx=[props(WORLD + dam_extras() + beacon(5, 1.4)), water(1.0)], sound="whoosh_quick", sfx=[{"type": "bell_pop", "at": 0, "gain": -6}, {"type": "riser", "at": 6, "gain": -8}], focus=(-28, 48, -228), extent=40, rainfx=False)
# 116 "والبوابات انفتحت": the gates lift and the reservoir pours out
GATE_F = 6
S(116, "gates", "dusk", [], cam((30, 14, -150), (4, 14, -226), (22, 20, -178), (4, 16, -226), shake=[{"f0": GATE_F, "f1": LEN[35], "ampDeg": [0.25, 0.3], "mode": "random"}]),
  vfx=[props(WORLD + dam_extras(GATE_F) + beacon(6) + [box(x, 9, -214, 11, 15, 22, "#8b6a45", appear=GATE_F + 4, move={"to": [x, 9, -170], "f0": GATE_F + 4, "f1": LEN[35], "ease": "easeInQuad"}) for x in (-20, 4, 28)]),
       water(1.0), {"type": "water", "pos": [4, 42, -300], "size": [150, 110], "deep": "#3e8fa8", "light": "#6bbfd1", "line": "#e2f6fa", "foam": "#ffffff", "lineAmount": 0.5, "foamAmount": 0.1, "flow": 0.4, "scale": 0.25}],
  sfx=[{"type": "thunder", "at": GATE_F, "gain": -3}, {"type": "riser_burst", "at": 0, "lead": 0, "gain": -6}], focus=(4, 20, -190), extent=80, rainfx=False)

# ================================================================ 9. the wave (55 - 62 s)
def wave(z0, z1, f1, f0=0, ease="linear"):
    """flood bore: brown body + foam lip. z = centre of the body (its front face is 30 studs ahead, at +Z)"""
    mv = lambda z: {"to": [4, 0, z], "f0": f0, "f1": f1, "ease": ease}
    return [box(4, 14, z0, 76, 28, 60, "#8b6a45", move={"to": [4, 14, z1], "f0": f0, "f1": f1, "ease": ease}),
            box(4, 29.2, z0 + 30, 76, 3.2, 7, "#f4efe6", move={"to": [4, 29.2, z1 + 30], "f0": f0, "f1": f1, "ease": ease}),
            box(4, 26.0, z0 + 33, 76, 6, 4, "#d8c3a0", move={"to": [4, 26.0, z1 + 33], "f0": f0, "f1": f1, "ease": ease})]
# 118 "الماي اللي جايك": the bore rolls down the valley
S(118, "bore", "dusk", [], cam((48, 46, -150), (0, 12, -92), (40, 34, -112), (4, 12, -78)),
  vfx=[props(WORLD + dam_extras(-40) + beacon(6) + wave(-235, -120, LEN[36])), water(2.0)],
  sfx=[{"type": "thunder", "at": 0, "gain": -4}, {"type": "riser_fear", "at": 0, "gain": -4}], focus=(4, 12, -110), extent=100, rainfx=False)
# 122 "مو مجرد سيل مطر": the little flood in front, the monster behind
S(122, "bigger", "dusk", [], cam((9, 4.4, 12), (0, 9, -70), (7, 4.8, 8), (0, 12, -62)),
  vfx=[props(WORLD + wave(-175, -135, LEN[37])), water(3.0), {"type": "rain", "count": 900, "box": [50, 30, 60], "centre": [0, 14, -10], "length": 2.6, "width": 0.04, "opacity": 0.4, "color": "#e2d8cc"}],
  sound="whoosh_air", focus=(2, 10, -20), extent=60, rainfx=False)
# 126 "هذا ماي السد كله": gates wide open, the reservoir is draining
S(126, "all", "dusk", [], cam((-30, 36, -165), (4, 22, -230), (-24, 50, -186), (4, 28, -232), ease="easeInOutQuad"),
  vfx=[props(WORLD + dam_extras(-60) + beacon(6) + [box(x, 9, -212, 11, 15, 38, "#8b6a45") for x in (-20, 4, 28)] + [box(x, 14, -196, 11, 8, 18, "#f4efe6") for x in (-20, 4, 28)]),
       water(1.5), {"type": "water", "pos": [4, 42, -300], "size": [150, 110], "deep": "#3e8fa8", "light": "#6bbfd1", "line": "#e2f6fa", "foam": "#ffffff", "lineAmount": 0.5, "foamAmount": 0.1, "flow": 0.5, "scale": 0.25}],
  sfx=[{"type": "pop_b", "at": 0, "gain": -6}], focus=(4, 20, -190), extent=80, rainfx=False)
# 130 "وبيغمر حتى القمة اللي واقف عليها": the bore climbs the mesa
S(130, "swallow", "dusk", [], cam((-26, 27, 24), (20, 15, -4), (-17, 31, 16), (22, 16, -3)),
  vfx=[props(WORLD + LOG + wave(-62, -18, LEN[39], ease="easeInQuad")), water(4.0)], sound="hit", sfx=[{"type": "riser_burst", "at": 0, "gain": -5}], focus=(14, 14, -2), extent=50, rainfx=False)
# 136 "ما بقى لك إلا لحظة واحدة": on the summit, looking for a way out
S(136, "moment", "dusk", [A(SX, SZ, 120, "scream", faces=[(139, "hollowShock"), (140, "worried")], clips=[("frozenFear", 0)], rise=[{"f": 0, "y": 20.0}], look=[0.05, 0.0])],
  cam((SX + 6.4, 24.4, SZ + 5.6), (SX, 23.8, SZ), (SX + 3.6, 24.0, SZ + 3.4), (SX, 23.9, SZ), shake=TREMBLE(0, 70)),
  vfx=[props(WORLD + LOG + wave(-62, -38, LEN[40])), water(4.0)], sfx=[{"type": "clock_tick", "at": 0, "gain": -4}], focus=(SX, 22, SZ), extent=30, rainfx=False)
# 142 "تنقز للجهة الثانية": the leap off the east edge onto the dune
n41 = LEN[41]
S(142, "leap", "dusk", [A(SX + 12.0, SZ, 90, "scream", faces=[(144, "hollowShock")], clips=[("leap", 0)],
                         rise=[{"f": 0, "y": 20.0}, {"f": 8, "y": 22.4, "ease": "easeOutQuad"}, {"f": 26, "y": 4.0, "ease": "easeInQuad"}, {"f": n41 - 1, "y": 4.0}],
                         path=[{"f": 0, "pos": [SX + 12.0, SZ]}, {"f": 26, "pos": [44.0, SZ]}, {"f": n41 - 1, "pos": [46.0, SZ]}])],
  {"fov": 47, "keys": [{"u": 0, "pos": [SX + 12, 27, SZ + 16], "target": [SX + 12.5, 22.5, SZ]}, {"u": 0.32, "pos": [36, 15, 16], "target": [40, 12, SZ], "ease": "easeInOutQuad"}, {"u": 1, "pos": [37, 10.5, 14], "target": [45.5, 6.5, SZ], "ease": "linear"}]},
  vfx=[props(WORLD + LOG + wave(-50, -34, n41)), water(4.0)], sound="whoosh_short", sfx=[{"type": "whoosh_air", "at": 2, "gain": -4}], focus=(34, 12, SZ), extent=40, rainfx=False)
# 148 "وتتدحرج بعيدًا عن الوادي": rolls down the dry sand while the bore swallows the mesa
n42 = LEN[42]; f1_, f2_ = round(n42 * 6 / 22), round(n42 * 14 / 22)
S(148, "tumble", "dusk", [A(46.0, SZ, 90, "scream", faces=[(150, "hollowShock"), (151, "worried")], clips=[("tumble", 0), ("pant", 44)],
                          rise=[{"f": 0, "y": 4.0}, {"f": f1_, "y": 4.0}, {"f": f1_ + 4, "y": 2.0}, {"f": f2_, "y": 2.0}, {"f": f2_ + 4, "y": 0.0}, {"f": n42 - 1, "y": 0.0}],
                          path=[{"f": 0, "pos": [46.0, SZ]}, {"f": n42 - 1, "pos": [68.0, SZ + 4]}])],
  cam((50, 9, 20), (50, 3, SZ), (66, 6, 22), (66, 2, SZ + 3)),
  vfx=[props(WORLD + LOG + wave(-34, 14, n42, ease="easeInOutQuad")), water(4.0)], sfx=[{"type": "splash", "at": 20, "gain": -2}, {"type": "thunder", "at": 0, "gain": -6}], focus=(56, 6, SZ), extent=40, rainfx=False)

# ================================================================ 10. safe (69 - 82 s)
# 152 "تسمع صوت الماي وراك": the roar behind him
S(152, "roar", "dusk", [A(68.0, SZ + 4, 0, "worried", faces=[(154, "hollowShock")], clips=[("pant", 0)], look=[-0.05, 0.0])],
  cam((60.2, 5.0, 14.5), (67.6, 4.0, SZ + 4), (62.5, 5.0, 12.0), (67.8, 4.2, SZ + 4)),
  vfx=[props(WORLD + wave(14, 18, LEN[43])), water(5.0)], sfx=[{"type": "rain_heavy", "at": 0, "dur": "shot", "gain": -16}], focus=(64, 4, SZ), extent=30, rainfx=False)
# 156 "وتستوعب إنك نجوت بأعجوبة": it sinks in, he cheers
S(156, "alive", "dusk", [A(68.0, SZ + 4, 0, "blank", faces=[(157, "dotSmile"), (158, "bigHappy"), (159, "laugh")], clips=[("pant", 0), ("cheerLoop", fr(158) - START[44])])],
  cam((70.4, 5.6, 12.4), (68.0, 4.3, SZ + 4), (69.2, 5.0, 9.6), (68.0, 4.9, SZ + 4)),
  vfx=[props(WORLD + wave(18, 18, LEN[44])), water(5.0)], sfx=[{"type": "crowd_cheer", "word": 158, "gain": -12}, {"type": "pop_soft_in", "word": 157, "gain": -4}], focus=(66, 4, SZ), extent=30, rainfx=False)
# 160 "وتفهم درسًا ما تنساه": the lesson
S(160, "lesson", "dusk", [A(68.0, SZ + 4, 0, "dotSmile", faces=[(162, "deadpan"), (163, "neutralTalk")], clips=[("pointUp", fr(161) - START[45])])],
  cam((70.0, 5.2, 11.0), (68.0, 4.3, SZ + 4), (68.8, 5.1, 8.2), (68.0, 4.8, SZ + 4)),
  vfx=[props(WORLD + wave(18, 18, LEN[45])), water(5.0)], sfx=[{"type": "pop_soft_in", "word": 161, "gain": -4}], focus=(66, 4, SZ), extent=30, rainfx=False)
# 164 "في الوادي": the valley is a lake, the mesa an island
S(164, "lake", "dusk", [], cam((70, 38, 50), (10, 12, -40), (66, 34, 34), (10, 12, -44)),
  vfx=[props(WORLD + LOG), water(14.0, pos=(4, -120), size=(110, 380)), props([ball(-30, 52.5, -235, 1.3, "#ff7a1a", glow=1.8, blink=8)])],
  sfx=[{"type": "transition", "at": 0, "gain": -4}], focus=(14, 14, -30), extent=100, rainfx=False)
# 167 "ما هي إنك تطلع أعلى": even the summit is under water
S(167, "overtopped", "dusk", [], cam((-24, 29, 26), (20, 21, -2), (-12, 25.5, 14), (22, 20.4, -2)),
  vfx=[props(WORLD + LOG), water(22.2, pos=(4, -120), size=(110, 380))], sfx=[{"type": "bell_pop", "at": 0, "gain": -6}], focus=(16, 20, -2), extent=50, rainfx=False)
# 172 "النجاة إنك تطلع بعيد": he walks away across dry ground
n47 = LEN[47]
S(172, "away", "dusk", [A(66.0, -1.0, 0, "dotSmile", faces=[(173, "happyArcs"), (174, "smug")], clips=[("walk", 0)], path=[{"f": 0, "pos": [66.0, -1.0]}, {"f": n47 - 1, "pos": [66.0, 20.0]}])],
  cam((62.0, 5.0, -12), (66, 3.8, 2), (63.5, 5.4, 4), (66, 3.6, 26)),
  vfx=[props(WORLD + LOG), water(6.0, pos=(4, -120), size=(100, 380))], sfx=[{"type": "whoosh_quick", "at": 0, "gain": -4}], focus=(66, 4, 8), extent=40, rainfx=False)
# 174 "بعيد.": the last frame - tiny in the distance, the lake behind
n48 = LEN[48]
S(174, "end", "dusk", [A(66.0, 20.0, 0, "happyArcs", clips=[("walk", 0)], path=[{"f": 0, "pos": [66.0, 20.0]}, {"f": n48 - 1, "pos": [66.0, 56.0]}])],
  cam((50, 9.6, -4), (66, 4, 24), (44, 12, 0), (66, 3, 46), ease="easeInOutQuad"),
  vfx=[props(WORLD + LOG), water(6.0, pos=(4, -120), size=(100, 380))], focus=(66, 4, 38), extent=50, rainfx=False)

# every face must stay alive: long shots with one expression get a second one halfway
for i, s in enumerate(shots):
    n = LEN[i]
    if n < 34: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"f": n // 2, "v": PAIR[a["faces"][0]["v"]]})
            if n >= 60: a["faces"].append({"f": n - 12, "v": a["faces"][0]["v"]})
assert len(shots) == len(CUES), (len(shots), len(CUES))
for s in shots: s.pop("cue") if False else None
story = {"audio": "audio/wadi.wav", "names": [], "sfx": [], "endHoldFrames": HOLD, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots -> story.json; mean shot {D['speech_end'] / len(shots):.2f} s; total {TOTAL} frames")
