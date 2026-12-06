"""story.json for «لازم ترجع قبل غروب الشمس» — 9:16, 1080x1920.
Run from the studio folder:  python3 projects/sunset/make_story.py

World (studs). The hero's house front wall sits at z=0 facing +Z; door at x=-4.6, window at x=4.8.
The street runs from z=0 to z=70 between houses at x=+-20.5. The grocery is at x=11.4, z=34.
The crowd waits at z=52 with its back to him; at dusk it stands behind the house (z=-14).
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))
W = D["words"]
FPS, HOLD = 30, 36
TOTAL = round(D["speech_end"] * FPS) + HOLD
fr = lambda i: round(W[i]["t"] * FPS)

LINES = [l for l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().split("\n") if l.strip()]
line_start, n = [], 0
for l in LINES:
    line_start.append(n)
    n += len([w for w in l.split() if w])
assert n == len(W), (n, len(W))
def cue(line, sub=0):
    return min(line_start[line] + sub, len(W) - 1)
def last(line):
    return cue(line) + len([w for w in LINES[line].split() if w]) - 1

# one shot per beat: (line, sub) -> the word the shot cuts on
SPEC = [(0, 0), (0, 4), (1, 0), (2, 0), (3, 0), (3, 3), (4, 0), (5, 0), (6, 0), (7, 0),
        (8, 0), (9, 0), (10, 0), (11, 0), (11, 4), (12, 0), (12, 3), (13, 0), (13, 6),
        (14, 0), (15, 0), (16, 0), (17, 0), (17, 4), (18, 0), (18, 3), (19, 0), (19, 6)]
CUES = []
for l, s in SPEC:
    c = cue(l, s)
    if not CUES or c > CUES[-1]:
        CUES.append(c)
START = [fr(c) for c in CUES]
LEN = [(START[i + 1] if i + 1 < len(CUES) else TOTAL) - START[i] for i in range(len(CUES))]
shots = []

# ---------------------------------------------------------------- looks
def sky(top, hor, haze, cl, cd, cover, seed=3, gh=0.45):
    return {"top": top, "horizon": hor, "gradientHeight": gh, "haze": haze, "hazeHeight": 0.05,
            "cloudLight": cl, "cloudDark": cd, "cloudCover": cover, "cloudScale": 1.1, "cloudSeed": seed}
LIGHT = {
 "morning": {"sky": sky("#7fb0d8", "#dfeaf2", "#eef4f8", "#ffffff", "#c9d6e2", 0.35, 5, 0.4),
   "fog": {"color": "#dfeaf2", "density": 0.0014},
   "lights": {"hemi": {"sky": "#e8f1ff", "ground": "#b9a488", "intensity": 1.1},
              "key": {"color": "#fff3dc", "intensity": 2.9, "from": [-0.5, 0.75, 0.5], "shadow": True}}},
 "empty": {"sky": sky("#8ab6d6", "#e6eef4", "#f2f6f9", "#ffffff", "#cfdae4", 0.18, 7, 0.4),
   "fog": {"color": "#e6eef4", "density": 0.0011},
   "lights": {"hemi": {"sky": "#eef4ff", "ground": "#c0ab8c", "intensity": 1.25},
              "key": {"color": "#fff8ea", "intensity": 3.2, "from": [0.35, 0.85, 0.35], "shadow": True}}},
 "interior": {"sky": sky("#5a6470", "#8b96a4", "#9aa4b2", "#b6c0cc", "#4a525c", 0.9, 9, 0.6),
   "fog": {"color": "#6a7078", "density": 0.0018},
   "lights": {"hemi": {"sky": "#e4ecf8", "ground": "#8a7a62", "intensity": 2.0},
              "key": {"color": "#fff0d4", "intensity": 3.6, "from": [-0.55, 0.8, 0.5], "shadow": True}},
   "post": {"exposure": 1.2, "bloom": {"strength": 0.16, "radius": 0.6, "threshold": 0.92},
            "grade": {"saturation": 1.06, "contrast": 1.06, "lift": [0.01, 0.01, 0.015], "gain": [1, 1, 1], "gamma": 1, "vignette": 0.28}}},
 "dusk": {"sky": sky("#3b3f6b", "#f09a5a", "#f7b27a", "#f2a070", "#5a4a6a", 0.5, 6, 0.5),
   "fog": {"color": "#c98b62", "density": 0.0021},
   "lights": {"hemi": {"sky": "#9a86a8", "ground": "#7a5a46", "intensity": 1.0},
              "key": {"color": "#ffb26b", "intensity": 2.2, "from": [-0.3, 0.4, 0.9], "shadow": True}}},
}
LOOK = {"morning": "PEACH_HIGHKEY", "empty": "DAY_SUN", "interior": "INTERIOR_NEUTRAL",
        "dusk": "DUSK_MAGENTA", "night": "NIGHT_EMBER"}
GROUND = {"ground": {"dark": "#8f8b84", "light": "#c9c4ba", "straw": "#a8a49c", "strawCount": 140, "repeat": 30},
          "houses": {"z": -170, "count": 0, "spanX": 320, "wall": "#3a2a24", "roof": "#24382c",
                     "window": "#ffd9a0", "windowGain": 2.2, "lit": 0.35, "seed": 5, "height": [9, 16]}}

# ---------------------------------------------------------------- prop helpers
def box(x, y, z, w, h, d, c, **k): return dict(shape="box", pos=[x, y, z], size=[w, h, d], color=c, **k)
def props(items): return {"type": "props", "items": items}

WALL, WALL2, ROOF = "#d8cfc0", "#c4b9a6", "#8a7460"
ROAD, CURB = "#4a4a4e", "#9a968e"
DOOR, WIN = "#5a4030", "#8fb6d8"

def house_row(x, z0, z1, n=5):
    it = []
    step = (z1 - z0) / n
    for i in range(n):
        z = z0 + i * step
        face = z - 3.55 if x > 0 else z + 3.55
        it += [box(x, 4, z, 9, 8, 7, WALL if i % 2 else WALL2), box(x, 8.4, z, 9.6, 0.8, 7.6, ROOF),
               box(x, 4.2, face, 1.6, 3.2, 0.2, DOOR), box(x, 5.2, face, 1.8, 1.6, 0.2, WIN)]
    return it

def street():
    it = [box(0, -0.1, 34, 30, 0.2, 74, ROAD), box(-15.4, 0.2, 34, 1.2, 0.4, 74, CURB),
          box(15.4, 0.2, 34, 1.2, 0.4, 74, CURB), box(0, 0.06, 34, 0.5, 0.02, 74, "#d8d2c4")]
    return it + house_row(-20.5, 2, 66) + house_row(20.5, 2, 66)

def my_house():
    it = [box(0, 4, -0.3, 18, 8, 0.6, WALL2), box(0, 8.4, -0.3, 19, 0.8, 1.2, ROOF)]
    it += [box(-4.6, 3.4, 0.05, 3.4, 5.2, 0.16, DOOR), box(4.8, 5.4, 0.05, 3.0, 2.6, 0.16, WIN),
           box(4.8, 6.75, 0.12, 3.2, 0.24, 0.24, "#8a7a66"), box(4.8, 4.05, 0.12, 3.2, 0.24, 0.24, "#8a7a66")]
    return it

def shop():
    it = [box(11.4, 3.2, 34, 8, 6.4, 10, "#cbb89a"), box(11.4, 6.7, 34, 8.6, 0.5, 10.6, ROOF),
          box(7.3, 2.4, 34, 0.2, 4.8, 3.4, "#3a3226"),
          box(9.4, 1.1, 31.4, 2.2, 2.2, 0.9, "#7a6a52"), box(9.4, 2.6, 31.4, 2.2, 0.3, 0.9, "#d9a24a"),
          box(9.4, 1.1, 36.6, 2.2, 2.2, 0.9, "#7a6a52"), box(9.4, 2.6, 36.6, 2.2, 0.3, 0.9, "#b8c8a0"),
          box(11.6, 1.0, 34.0, 2.6, 2.0, 1.4, "#6a5a44")]
    return it

def room(cx, cz, w=26, d=24, h=13):
    """A room the camera can stand inside: 26 x 24 studs, 13 high."""
    return [box(cx, h / 2, cz - d / 2, w, h, 0.4, "#b8ae9c"), box(cx - w / 2, h / 2, cz, 0.4, h, d, "#a89e8c"),
            box(cx + w / 2, h / 2, cz, 0.4, h, d, "#a89e8c"), box(cx, 0.06, cz, w, 0.12, d, "#6b5a44"),
            box(cx, h, cz, w, 0.4, d, "#b3a894"),
            box(cx, h - 0.5, cz - d / 2 + 0.25, w, 0.5, 0.2, "#8f8578"),
            box(cx + w * 0.26, 6.2, cz - d / 2 + 0.28, 4.4, 3.2, 0.2, "#cfe0f0", glow=0.5),
            box(cx + w * 0.26, 8.1, cz - d / 2 + 0.24, 4.9, 0.25, 0.3, "#8a7a66"),
            box(cx - w * 0.30, 2.4, cz - d / 2 + 1.4, 0.7, 1.4, 0.7, "#ffd9a0", glow=0.9)]

BED = [box(-7.5, 0.7, -1.0, 7.0, 1.4, 11.0, "#5d6d86"), box(-7.5, 1.5, -1.0, 7.0, 0.3, 11.0, "#7a8aa6"),
       box(-7.5, 1.8, -5.0, 6.2, 0.5, 1.8, "#e8e4dc"), box(-11.2, 1.5, -1.0, 0.4, 3.0, 11.0, "#5a4030")]
SOFA = [box(6.0, 0.8, -6.0, 9.0, 1.6, 3.6, "#6a5a4a"), box(6.0, 1.8, -7.4, 9.0, 1.6, 0.6, "#7a6a56"),
        box(6.0, 1.9, -4.4, 9.0, 0.3, 1.2, "#8a7a64")]
TABLE = [box(2.0, 0.5, -2.0, 3.0, 0.2, 2.0, "#8a7458"), box(2.0, 0.25, -2.0, 0.4, 0.5, 0.4, "#6a5a44"),
         box(3.6, 0.25, -2.0, 0.4, 0.5, 0.4, "#6a5a44"), box(0.4, 0.25, -2.0, 0.4, 0.5, 0.4, "#6a5a44")]
WORLD = my_house() + street() + shop()
PHONE = lambda x, y, z, g=1.2: box(x, y, z, 0.42, 0.8, 0.1, "#101018", glow=g)

# ---------------------------------------------------------------- builders
def S(c, sid, mood, actors, camera, vfx=(), sfx=(), focus=(0, 2, 0), extent=30, **over):
    i = len(shots)
    assert CUES[i] == c, (i, CUES[i], c)
    s = {"id": f"{i + 1:02d}_{sid}", "cue": c, "set": "nightField", "setParams": GROUND,
         "look": LOOK[mood], "lookOverrides": LIGHT[mood], "shadow": {"focus": list(focus), "extent": extent},
         "actors": actors, "camera": camera}
    if vfx: s["vfx"] = list(vfx)
    if sfx: s["sfx"] = list(sfx)
    s.update(over)
    shots.append(s)

def A(x, z, yaw=0, who="hero", face="worried", faces=(), clips=(), talk=None, look=None, path=None, **kw):
    a = {"character": who, "pos": [x, z], "yaw": yaw,
         "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [{"clip": cl, "at": at} for cl, at in clips]
    if talk is not None: a["talk"] = talk
    if look: a["look"] = list(look)
    if path: a["path"] = [{"u": u, "pos": list(p)} for u, p in path]
    a.update(kw)
    return a

def cam(p0, t0, p1=None, t1=None, fov=47, shake=None, ease="linear"):
    return {"fov": fov,
            "keys": [{"u": 0, "pos": list(p0), "target": list(t0)},
                     {"u": 1, "pos": list(p1 or p0), "target": list(t1 or t0), "ease": ease}],
            **({"shake": shake} if shake else {})}

def HAND(n=40, amp=(0.18, 0.24)):
    return [{"f0": 0, "f1": n, "ampDeg": list(amp), "mode": "random"}]

T = lambda line: [cue(line), last(line)]
NEXT = lambda: CUES[len(shots)]
ENDF = lambda: max(6, LEN[len(shots)] - 1)  # last local frame of this shot
CROWD = lambda n, area, facing, mood="stunned", **k: {"palette": "water", "count": n, "area": area,
                                                     "facing": facing, "seed": 7, "mood": mood, **k}

# ================================================================ 1. waking into a silent house
S(NEXT(), "wake", "interior", [A(-1.6, 2.0, 35, face="blank", faces=[(cue(0, 2), "worried")], clips=[("rest", 0)])],
  cam((0.6, 4.4, 12.0), (-1.6, 3.4, 1.6), (0.0, 4.2, 9.6), (-1.6, 3.5, 1.6), 44),
  vfx=[props(room(0, 0) + BED)], focus=(-2, 3, 2), extent=18)
S(NEXT(), "outofbed", "interior", [A(-2.2, 0.5, 20, face="worried", clips=[("walk", 0)],
                                    path=[(0.0, (-2.2, 0.5)), (1.0, (-1.2, 5.0))])],
  cam((1.2, 4.4, 13.0), (-1.6, 3.3, 2.5), (0.8, 4.2, 11.2), (-1.6, 3.4, 2.5), 44, shake=HAND(28)),
  vfx=[props(room(0, 0) + BED)], focus=(-2, 3, 2), extent=18)
S(NEXT(), "strange", "interior", [A(0.5, 6.0, 15, face="worried", clips=[("walk", 0)],
                                    path=[(0.0, (0.5, 5.0)), (1.0, (0.5, 7.6))])],
  cam((2.6, 4.4, 19.0), (0.5, 3.3, 7.0), (2.2, 4.2, 17.0), (0.5, 3.4, 7.0), 46),
  vfx=[props(room(0, 8) + [box(0.5, 3.0, -4.5, 4.4, 6.0, 0.25, "#3a2e22")])], focus=(0, 3, 6), extent=20)
S(NEXT(), "tooquiet", "interior", [A(-1.0, 5.0, 25, face="worried", look=(0.03, 0.0), clips=[("rest", 0)])],
  cam((-4.0, 5.0, 17.0), (0.5, 3.2, 5.0), (-3.4, 4.7, 15.0), (0.5, 3.3, 5.0), 48),
  vfx=[props(room(0, 6) + SOFA + TABLE)], focus=(0, 3, 4), extent=22)
S(NEXT(), "callparents", "interior", [A(0.0, 6.0, 30, face="worried", clips=[("rest", 0)], talk=T(3))],
  cam((3.4, 4.4, 17.0), (0.0, 3.4, 6.0), (2.8, 4.2, 15.0), (0.0, 3.4, 6.0), 44, shake=HAND(40)),
  vfx=[props(room(0, 6) + SOFA + TABLE)], focus=(0, 3, 6), extent=20)
S(NEXT(), "noanswer", "interior", [A(0.0, 6.0, 30, face="worried", look=(0.03, 0.0), clips=[("rest", 0)])],
  cam((2.2, 4.6, 15.0), (0.0, 3.4, 6.0), (1.8, 4.4, 13.4), (0.0, 3.4, 6.0), 46),
  vfx=[props(room(0, 6) + SOFA + TABLE)], focus=(0, 3, 6), extent=20)
S(NEXT(), "early", "interior", [A(-1.0, 6.0, 340, face="worried", faces=[(cue(6, 2), "blank")],
                                   clips=[("shrugOut", 0)])],
  cam((-3.6, 4.4, 16.0), (-1.0, 3.4, 6.0), (-3.0, 4.2, 14.2), (-1.0, 3.4, 6.0), 46),
  vfx=[props(room(0, 6) + SOFA + TABLE)], focus=(-1, 3, 6), extent=20)
# ================================================================ 2. the door, the empty street
S(NEXT(), "door", "morning", [A(-4.6, 2.2, 180, face="hollowShock", clips=[("pushDoor", 0)])],
  cam((-3.6, 3.6, 9.6), (-4.6, 3.2, 1.6), (-4.0, 3.4, 6.4), (-4.6, 3.2, 1.6), 48),
  vfx=[props(my_house() + [box(-7.6, 2.4, 1.8, 3.4, 4.8, 0.2, DOOR, rotY=38),
                            box(-4.6, 2.4, 0.12, 3.4, 4.8, 0.1, "#fff4d8", glow=1.0)])],
  sfx=[{"type": "whoosh_air", "at": 2, "gain": -6}], focus=(-4, 3, 2), extent=16)
S(NEXT(), "emptystreet", "empty", [],
  cam((0, 9.0, 2.0), (0, 4.0, 40.0), (0, 7.2, 10.0), (0, 4.0, 44.0), 52),
  vfx=[props(WORLD)], focus=(0, 4, 26), extent=60)
S(NEXT(), "nosound", "empty", [],
  cam((-6.0, 1.6, 18.0), (6.0, 1.2, 30.0), (-4.0, 1.8, 24.0), (8.0, 1.4, 34.0), 44, shake=HAND(36)),
  vfx=[props(WORLD)], focus=(0, 2, 26), extent=40)
S(NEXT(), "grocery", "empty", [A(2.0, 22.0, 90, face="worried", clips=[("walk", 0)],
                                   path=[(0.0, (2.0, 22.0)), (1.0, (8.6, 30.6))])],
  cam((6.0, 3.8, 40.0), (5.5, 3.4, 26.0), (6.6, 3.6, 36.0), (5.8, 3.4, 28.0), 44),
  vfx=[props(WORLD)], focus=(7, 3, 30), extent=34)
S(NEXT(), "phoneout", "empty", [A(8.2, 31.0, 200, face="worried", look=(0.0, 0.03), clips=[("rest", 0)])],
  cam((6.4, 4.4, 27.0), (8.2, 3.8, 31.0), (7.0, 4.2, 28.4), (8.2, 3.9, 31.0), 42, shake=HAND(34)),
  vfx=[props(WORLD + [PHONE(8.2, 3.7, 30.7)])], focus=(8, 4, 31), extent=16)
S(NEXT(), "friendvoice", "empty", [A(8.2, 31.0, 200, face="worried", look=(0.01, 0.0), clips=[("rest", 0)])],
  cam((6.8, 4.2, 28.2), (8.2, 3.9, 31.0), (7.3, 4.0, 29.4), (8.2, 3.9, 31.0), 38, shake=HAND(46)),
  vfx=[props(WORLD + [PHONE(8.2, 3.7, 30.7, 0.8)])], focus=(8, 4, 31), extent=12)
S(NEXT(), "whatsup", "empty", [A(8.2, 31.0, 200, face="worried", clips=[("rest", 0)], talk=T(11))],
  cam((6.2, 4.2, 27.6), (8.2, 3.9, 31.0), (7.0, 4.0, 28.8), (8.2, 3.9, 31.0), 40, shake=HAND(40)),
  vfx=[props(WORLD + [PHONE(8.2, 3.7, 30.7, 0.8)])], focus=(8, 4, 31), extent=12)
S(NEXT(), "wherepeople", "empty", [A(8.2, 31.0, 200, face="worried", clips=[("rest", 0)], talk=T(11))],
  cam((4.6, 5.0, 24.0), (8.4, 3.6, 31.0), (5.6, 4.6, 26.0), (8.4, 3.6, 31.0), 46, shake=HAND(40)),
  vfx=[props(WORLD)], focus=(8, 4, 31), extent=20)
S(NEXT(), "message", "empty", [A(8.2, 31.0, 200, face="hollowShock", look=(0.0, 0.05), clips=[("rest", 0)])],
  cam((7.6, 4.0, 29.6), (8.15, 3.8, 30.8), (7.8, 3.95, 29.9), (8.15, 3.8, 30.8), 24),
  vfx=[props(WORLD + [PHONE(8.2, 3.72, 30.7, 1.6)])], focus=(8, 4, 31), extent=6)
S(NEXT(), "idk", "empty", [A(8.2, 31.0, 200, face="hollowShock", faces=[(cue(12, 2), "hollowShock")],
                                clips=[("rest", 0)], look=(0.0, 0.04))],
  cam((7.0, 4.4, 29.0), (8.2, 3.95, 31.0), (7.4, 4.1, 29.6), (8.2, 3.95, 31.0), 30, shake=HAND(44)),
  vfx=[props(WORLD + [PHONE(8.2, 3.7, 30.7, 1.2)])], focus=(8, 4, 31), extent=8)
S(NEXT(), "themessage", "empty", [A(8.2, 31.0, 200, face="hollowShock", look=(0.0, 0.05), clips=[("rest", 0)])],
  cam((7.75, 3.95, 29.9), (8.15, 3.78, 30.8), (7.85, 3.9, 30.0), (8.15, 3.78, 30.8), 22),
  vfx=[props(WORLD + [PHONE(8.2, 3.72, 30.7, 1.8)])],
  sfx=[{"type": "hit", "at": 0, "gain": -2}, {"type": "riser_fear", "at": 0, "dur": 1.6, "gain": -14}],
  focus=(8, 4, 31), extent=6)
S(NEXT(), "reaction", "empty", [A(8.2, 31.0, 200, face="hollowShock", look=(0.03, -0.03),
                                    clips=[("rest", 0)])],
  cam((6.6, 4.6, 28.0), (8.2, 3.95, 31.0), (7.2, 4.3, 29.0), (8.2, 3.95, 31.0), 34, shake=HAND(40)),
  vfx=[props(WORLD + [PHONE(8.2, 3.7, 30.7, 0.5)])], focus=(8, 4, 31), extent=10)
# ================================================================ 3. the crowd
S(NEXT(), "crowdfar", "empty", [A(2.0, 26.0, 0, face="hollowShock", clips=[("rest", 0)])],
  cam((2.0, 3.6, 20.0), (2.0, 3.0, 52.0), (2.0, 3.4, 24.0), (2.0, 3.0, 52.0), 34),
  vfx=[props(WORLD)], crowds=[CROWD(26, [-6, 44, 6, 58], 180)], focus=(2, 2, 52), extent=30)
S(NEXT(), "backs", "empty", [],
  cam((2.0, 2.6, 43.0), (2.0, 2.6, 52.0), (2.0, 2.4, 46.0), (2.0, 2.6, 52.0), 32, shake=HAND(40)),
  vfx=[props(WORLD)], crowds=[CROWD(26, [-6, 44, 6, 58], 180)], focus=(2, 2, 52), extent=24)
S(NEXT(), "shout", "empty", [A(2.0, 32.0, 0, face="scream", clips=[("rest", 0)], talk=T(16))],
  cam((2.8, 4.2, 26.6), (2.0, 3.8, 32.0), (2.4, 4.0, 29.0), (2.0, 3.9, 32.0), 44),
  vfx=[props(WORLD)], crowds=[CROWD(26, [-6, 44, 6, 58], 180)], focus=(2, 3, 32), extent=26)
S(NEXT(), "turn", "empty", [],
  cam((2.0, 3.2, 28.0), (2.0, 2.8, 52.0), (2.0, 3.0, 31.0), (2.0, 2.8, 52.0), 30),
  vfx=[props(WORLD)], crowds=[CROWD(26, [-8, 44, 8, 60], 0, "panic")],
  sfx=[{"type": "hit", "at": 0, "gain": -3}, {"type": "crowd_panic", "at": 0, "dur": 2.0, "gain": -10}],
  focus=(2, 2, 52), extent=26)
S(NEXT(), "advance", "empty", [],
  cam((2.0, 2.2, 26.0), (2.0, 2.4, 52.0), (2.0, 2.0, 23.0), (2.0, 2.4, 52.0), 34),
  vfx=[props(WORLD)], crowds=[CROWD(26, [-9, 44, 9, 62], 0, "panic", walk=0.9, speed=0.3)],
  focus=(2, 2, 48), extent=34)
S(NEXT(), "run", "empty", [A(2.0, 18.0, 180, face="hollowShock", clips=[("runLeaning", 0)],
                              path=[(0.0, (2.0, 18.0)), (1.0, (2.0, 4.0))])],
  cam((4.8, 2.4, 12.0), (2.0, 3.0, 18.0), (4.2, 2.6, 8.0), (2.0, 3.0, 13.0), 40, shake=HAND(50)),
  vfx=[props(WORLD)], crowds=[CROWD(26, [-9, 40, 9, 64], 0, "panic", walk=0.9, speed=0.2)],
  focus=(2, 3, 16), extent=26)
S(NEXT(), "slam", "morning", [A(-3.0, 1.2, 160, face="hollowShock", clips=[("pushDoor", 0)])],
  cam((-2.4, 3.4, 8.6), (-4.6, 3.2, 1.2), (-2.8, 3.2, 6.2), (-4.6, 3.2, 1.2), 46, shake=HAND(24)),
  vfx=[props(my_house() + [box(-4.6, 2.4, 0.3, 3.4, 4.8, 0.2, DOOR)])],
  sfx=[{"type": "hit", "at": 0, "gain": -2}, {"type": "whoosh_quick", "at": 0, "gain": -8}],
  focus=(-4, 3, 2), extent=16)
# ================================================================ 4. the window
S(NEXT(), "window", "dusk", [A(0.0, -3.0, 180, face="hollowShock", look=(0.0, -0.02), clips=[("rest", 0)])],
  cam((1.6, 4.4, 6.0), (0.0, 3.6, -3.0), (1.2, 4.2, 4.4), (0.0, 3.6, -3.0), 46),
  vfx=[props(room(0, 4, 24, 20, 13) + [box(0.0, 4.8, -5.9, 4.4, 3.6, 0.2, WIN, glow=0.6),
                                        box(0.0, 6.7, -5.85, 4.8, 0.25, 0.3, "#8a7a66"),
                                        box(0.0, 2.9, -5.85, 4.8, 0.25, 0.3, "#8a7a66")])],
  sfx=[{"type": "click", "at": 4, "gain": -14}], focus=(0, 4, -3), extent=18)
S(NEXT(), "father", "dusk", [A(0.5, 8.0, 180, who="father", face="neutralTalk",
                                faces=[(cue(19, 6), "bigHappy")], clips=[("rest", 0)])],
  cam((2.8, 5.6, 1.0), (0.5, 4.2, 8.0), (7.5, 11.0, 5.0), (0.0, 4.2, 14.0), 42, ease="easeInOutSine"),
  vfx=[props(WORLD)], crowds=[CROWD(9, [-13, 11, -3.2, 26], 180), CROWD(9, [3.2, 11, 13, 26], 180)],
  sfx=[{"type": "riser_fear", "at": 0, "dur": 2.4, "gain": -12}], focus=(0, 4, 12), extent=40)


# ---------------------------------------------------------------- camera distance
# The avatar stands about 7 studs tall. A camera closer than ~9 studs fills the frame with the head,
# so every shot is pushed back along its own line of sight (the angle and the move are kept).
FACTOR = {"08_door": 2.2, "09_emptystreet": 1.0, "10_nosound": 1.0,
          "11_grocery": 1.0, "12_phoneout": 2.2, "13_friendvoice": 2.6, "14_whatsup": 2.6, "15_wherepeople": 1.6,
          "16_message": 2.4, "17_idk": 2.6, "18_themessage": 2.6, "19_reaction": 2.4, "20_crowdfar": 1.2,
          "21_backs": 1.2, "22_shout": 1.6, "23_turn": 1.2, "24_advance": 1.2, "25_run": 1.6,
          "26_slam": 2.2}

def widen(sh):
    if sh["id"] not in FACTOR:
        return sh
    k = FACTOR[sh["id"]]
    for key in sh["camera"]["keys"]:
        p, t = key["pos"], key["target"]
        dx, dz = p[0] - t[0], p[2] - t[2]
        d = (dx * dx + dz * dz) ** 0.5
        if d < 0.01:
            continue
        nd = min(max(d * k, 8.0), 46.0)
        p[0], p[2] = t[0] + dx / d * nd, t[2] + dz / d * nd
        p[1] = max(p[1], 3.0)
    return sh

for _s in shots:
    widen(_s)

out = {"fps": 30, "width": 1080, "height": 1920, "endHoldFrames": HOLD,
       "audio": "audio/narration.wav",
       "names": ["محمد", "أمي", "أبوي"],
       "shots": shots}
json.dump(out, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"shots={len(shots)} total_frames={TOTAL} seconds={TOTAL/30:.2f}")
print("shot lengths:", ", ".join(f"{l/30:.2f}" for l in LEN))
print("mean shot:", f"{sum(LEN)/len(LEN)/30:.2f}s")
