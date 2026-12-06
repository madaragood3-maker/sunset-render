"""story.json for 'The 3 AM Knock' (Arabic horror short). usage: python3 projects/knock/make_story.py (from the studio folder)"""
import json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ---------------------------------------------------------------- looks
MOON_SKY = {"top": "#04060f", "horizon": "#1d2745", "gradientHeight": 0.55, "haze": "#2a3558", "hazeHeight": 0.08, "cloudLight": "#34406a", "cloudDark": "#0b1020", "cloudCover": 0.45, "cloudScale": 1.2, "cloudSeed": 9}
OUT_L = {"sky": MOON_SKY, "fog": {"color": "#1a2240", "density": 0.0075},
         "lights": {"hemi": {"sky": "#5a6aa8", "ground": "#10131f", "intensity": 1.15}, "key": {"color": "#b9c9ff", "intensity": 2.2, "from": [0.25, 0.5, 0.85], "shadow": True}}}
IN_SKY = {"top": "#04060e", "horizon": "#0b1122", "gradientHeight": 0.5, "haze": "#0b1122", "hazeHeight": 0.05, "cloudLight": "#0b1122", "cloudDark": "#04060e", "cloudCover": 0.0, "cloudScale": 1.0, "cloudSeed": 1}
IN_L = {"sky": IN_SKY, "fog": {"color": "#0a0e1c", "density": 0.007},
        "lights": {"hemi": {"sky": "#27325a", "ground": "#101018", "intensity": 0.55}, "key": {"color": "#ffbb78", "intensity": 1.25, "from": [0.35, 0.55, 0.8], "shadow": True}}}
IN_COLD = {"sky": IN_SKY, "fog": {"color": "#070b18", "density": 0.008},
           "lights": {"hemi": {"sky": "#243066", "ground": "#0c0c14", "intensity": 0.5}, "key": {"color": "#9fb4ff", "intensity": 1.0, "from": [0.35, 0.55, 0.8], "shadow": True}}}
FIELD = {"ground": {"dark": "#0b0f1a", "light": "#252c40", "straw": "#363e56"}, "houses": {"lit": 0.08}}
SCENES = {
  "out":  dict(set="nightField", setParams=FIELD, look="NIGHT_EMBER", lookOverrides=OUT_L, shadow={"focus": [0, 0, -2], "extent": 40}),
  "room": dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=IN_L, shadow={"focus": [0, 3, -5], "extent": 26}),
  "roomC": dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=IN_COLD, shadow={"focus": [0, 3, -5], "extent": 26}),
  "neigh": dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=IN_L, shadow={"focus": [-4, 3, -4], "extent": 26}),
}
# ---------------------------------------------------------------- helpers
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if w >= 0 else {"clip": c, "at": -w - 1000}) for c, w in clips]
    a.update(kw); return a
TALKERS = {"neutralTalk", "bigHappy", "smug", "angryTalk", "dotSmile", "worried", "deadpan", "happyArcs", "angryFrown", "nervous", "laugh", "eyesClosedTalk", "blank"}
PAIR = {"neutralTalk": "eyesClosedTalk", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "dotSmile": "happyArcs", "happyArcs": "dotSmile",
        "hollowShock": "blank", "scream": "hollowShock", "angryTalk": "angryFrown", "angryFrown": "angryTalk"}
def cam(target, frm, push=0.2, whip=None, shake=None, fov=47, to=None, out=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.06) if near else push * 1.3) for i in range(3)]
    if not to: p1[0] += 0.7 * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    keys.append({"u": 1, "pos": p1, "target": t, "ease": "linear"})
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, back=1, **kw): return cam([x, ty, z], [x + side, h, z + back * dist], **kw)
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.7, back=1, **kw): return cam([x, ty, z], [x + side, h, z + back * dist], **kw)
def wide(x, z, side=7, dist=30, h=8, ty=5, back=1, **kw): return cam([x, ty, z], [x + side, h, z + back * dist], **kw)
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]
TREMBLE = lambda f=0, n=60: [{"f0": f, "f1": f + n, "ampDeg": [0.25, 0.35], "mode": "random"}]
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def door_in(x=2.0, z=-10.55):   # the front door on the room's back wall
    return [dict(shape="box", pos=[x, 4.3, z], size=[5.4, 8.8, 0.5], color="#2a1c14"), dict(shape="box", pos=[x, 4.1, z + 0.28], size=[4.4, 8.2, 0.3], color="#6a3a22"),
            dict(shape="box", pos=[x, 6.0, z + 0.46], size=[3.4, 2.2, 0.06], color="#5a3018"), dict(shape="box", pos=[x, 2.2, z + 0.46], size=[3.4, 2.6, 0.06], color="#5a3018"),
            dict(shape="cyl", pos=[x + 1.5, 4.0, z + 0.55], size=[0.28, 0.3], color="#c9a45a", rotX=90), dict(shape="cyl", pos=[x, 5.6, z + 0.46], size=[0.16, 0.12], color="#e8d8a8", rotX=90),
            dict(shape="box", pos=[x + 1.1, 5.1, z + 0.5], size=[0.9, 0.08, 0.06], color="#b0b4ba")]
def door_out(x=0.0, z=-8.0):    # outside: the house front with the door
    return [dict(shape="box", pos=[x, 5.5, z - 0.8], size=[26, 11, 1.2], color="#3a302c"), dict(shape="box", pos=[x, 4.3, z + 0.1], size=[5.4, 8.8, 0.5], color="#241a14"),
            dict(shape="box", pos=[x, 4.1, z + 0.4], size=[4.4, 8.2, 0.3], color="#5a3220"), dict(shape="cyl", pos=[x + 1.5, 4.0, z + 0.65], size=[0.28, 0.3], color="#c9a45a", rotX=90),
            dict(shape="box", pos=[x - 8, 6.0, z + 0.3], size=[2.6, 3.0, 0.1], color="#ffd9a0", glow=0.4), dict(shape="box", pos=[x + 8, 6.0, z + 0.3], size=[2.6, 3.0, 0.1], color="#1a2030")]
def tomb(x, z, h=2.6, rot=0): return [dict(shape="box", pos=[x, h / 2, z], size=[1.8, h, 0.5], color="#5a6070", rotY=rot), dict(shape="box", pos=[x, h + 0.2, z], size=[1.8, 0.4, 0.5], color="#6a7080", rotY=rot)]
def S(id, cue, scene, actors, camera, vfx=(), sound=None, extra=(), **over):
    extra_props = []
    if scene in ("room", "roomC"): extra_props = door_in()
    if scene == "out" and over.pop("door", True): extra_props = door_out()
    vfx = list(vfx) + ([props(*extra_props)] if extra_props else [])
    for i, a in enumerate(actors):
        if a.get("talk") is False: del a["talk"]
        elif "talk" not in a and i == 0 and a["faces"][0]["v"] in TALKERS: a["talk"] = True
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = vfx
    sfx = list(extra)
    if sound in ("hit", "whoosh"): s["sound"] = sound
    elif sound: sfx.append({"type": sound, "at": 0})
    if scene == "out": sfx.append({"type": "rain_light", "at": 0, "dur": "shot", "gain": -10})
    if sfx: s["sfx"] = sfx
    for k, v in over.items(): s[k] = v
    shots.append(s)
NAR, STR, NEI = "narrator", "stranger", "neighbor"
OUTCAM = lambda x, z, dist=11, h=4.4, ty=4.0, **kw: cam([x, ty, z], [x + 2.2, h, z + dist], **kw)   # camera on the street looking at the door (-Z)
# camera looking OUT from the door (+Z): the stranger faces the camera (yaw 180)
def peep(x, z, dist=9.5, h=4.9, ty=4.6, side=0.8, **kw): return cam([x, ty, z], [x + side, h, z - dist], **kw)

# ================================================================ 1. the knocking (0-24)
S("house", 0, "out", [], cam([0, 5, -8], [6, 7.5, 24], push=0.22, whip=-8, fov=47), sound="whoosh_air", extra=[{"type": "clock_tick", "at": 0}])
S("three", 3, "room", [A(NAR, -1, -4, 0, "worried", faces=[(5, "nervous")], talk=False)], med(-1, -4, push=0.2), extra=[{"type": "clock_tick", "at": 0, "gain": -4}])
S("knock", 7, "out", [A(STR, 0, -6.3, 180, "blank", clips=[("handUpQuick", 10)], talk=False)], OUTCAM(0, -6.3, dist=13, push=0.2), sound="hit")
S("first", 13, "room", [A(NAR, -2, -4, 0, "neutralTalk", faces=[(16, "dotSmile"), (19, "happyArcs")], clips=[("shrugOut", 17)])], med(-2, -4, push=0.2))
S("peep", 21, "room", [A(NAR, 2.0, -8.4, 180, "worried", talk=False)], cam([2, 4.1, -9], [6, 5.0, -0.5], push=0.3), extra=[{"type": "click", "at": 4}])
S("man", 25, "out", [A(STR, 0, 2.5, 180, "hollowShock", talk=False)], peep(0, 2.5, dist=9.5, push=0.12), sound="hit")
S("suit", 28, "out", [A(STR, 0, 2.5, 180, "hollowShock", talk=False)], peep(0, 2.5, dist=6.6, push=0.1, side=0.5), sound="whoosh_short")
S("dark", 30, "out", [A(STR, 0, 2.3, 180, "blank", talk=False)], peep(0, 2.3, dist=5.6, ty=4.7, push=0.06, side=0.4, shake=TREMBLE(0, 90)), extra=[{"type": "riser", "at": 0, "lead": 1.84}])
S("who", 34, "room", [A(NAR, 2.0, -8.4, 180, "worried", talk=True)], cam([2, 4.4, -9], [5, 5.0, -2.5], push=0.3))
S("silent", 37, "out", [A(STR, 0, 2.5, 180, "blank", talk=False)], peep(0, 2.5, dist=7.5, push=0.08, side=0.5))
S("stare", 40, "out", [A(STR, 0, 2.5, 180, "hollowShock", talk=False)], peep(0, 2.5, dist=6.8, push=0.12, side=0.3, shake=TREMBLE(0, 40)))
S("gone", 43, "out", [], peep(0, 2.5, dist=9.5, push=0.1, side=0.6), sound="hit", extra=[{"type": "pop_soft_in", "at": 0}])
S("relief", 45, "room", [A(NAR, -2, -4, 0, "dotSmile", faces=[(49, "worried")], clips=[("shrugOut", 46)])], med(-2, -4, push=0.2), extra=[{"type": "pop_soft", "at": 0}])
# ================================================================ 2. the second night (50-70)
S("again", 50, "out", [A(STR, 0, -6.3, 180, "blank", talk=False)], OUTCAM(0, -6.3, dist=14, push=0.25, whip=-8), sound="whoosh_air")
S("k1", 56, "room", [], cam([2, 4.5, -10.4], [5.5, 5.0, 0.5], push=0.15, shake=IMPACT(0)), sound="hit")
S("k2", 57, "room", [], cam([2, 4.5, -10.4], [4.8, 4.8, -0.5], push=0.15, shake=IMPACT(0)), sound="hit")
S("k3", 58, "room", [], cam([2, 4.5, -10.4], [3.8, 4.6, -1.5], push=0.12, shake=IMPACT(0)), sound="hit")
S("voice", 60, "room", [A(NAR, -2, -4, 0, "worried", faces=[(63, "nervous")], talk=False, look=[-0.05, 0])], close(-2, -4, push=0.06), extra=[{"type": "riser_fear", "at": 0, "gain": -6}])
S("please", 64, "out", [A(STR, 0, 2.5, 180, "blank", talk=True)], peep(0, 2.5, dist=7.2, push=0.08, side=0.4))
S("cold", 67, "out", [A(STR, 0, 2.5, 180, "worried", talk=True)], peep(0, 2.5, dist=9.6, h=5, push=0.2, side=1.2, shake=TREMBLE(0, 50)))
S("back", 71, "room", [A(NAR, 2.0, -8.0, None, "worried", clips=[("walk", -900)], to=[-0.5, -1.0], talk=False)],
  cam([0.8, 4.1, -4.5], [7, 4.8, 3.5], push=0.0, to=[5.3, 4.8, 4.0]), sound="whoosh_air")
S("ring", 75, "room", [A(NAR, -0.5, -1.0, 0, "scream", talk=False, clips=[("armsUp", 76)])], close(-0.5, -1.0, push=0.05, shake=IMPACT(0)), sound="hit",
  extra=[{"type": "bell_pop", "at": 0}, {"type": "riser_burst", "at": 0, "lead": 1.6}])
S("phone", 78, "room", [A(NAR, -1.5, -3.5, 20, "worried", faces=[(81, "nervous")], talk=False, clips=[("reachForward", 78)])], med(-1.5, -3.5, push=0.2),
  vfx=[props(dict(shape="box", pos=[0.2, 3.1, -2.4], size=[0.6, 1.1, 0.1], color="#9ad0ff", glow=1.2))])
S("shiver", 82, "neigh", [A(NEI, -2, -4, 0, "nervous", faces=[(83, "worried")], talk=True)], close(-2, -4, push=0.06, shake=TREMBLE(0, 60)))
S("listen", 85, "neigh", [A(NEI, -2, -4, 0, "worried", faces=[(87, "angryTalk")], talk=True)], close(-2, -4, push=0.06, side=-1.6))
S("dont", 89, "neigh", [A(NEI, -2, -4, 0, "angryTalk", faces=[(91, "grittedAngry")], talk=True)], close(-2, -4, push=0.08, side=1.2, shake=IMPACT(0)), sound="hit")
S("why", 94, "room", [A(NAR, -2, -4, 0, "worried", talk=True)], med(-2, -4, push=0.22))
S("who2", 96, "room", [A(NAR, -2, -4, 0, "nervous", talk=True)], close(-2, -4, push=0.06))
S("freeze", 99, "room", [A(NAR, -2, -4, 0, "hollowShock", talk=False)], close(-2, -4, push=0.06, side=0.8, shake=TREMBLE(0, 100)), extra=[{"type": "riser_fear", "at": 0, "gain": -4}])
# ================================================================ 3. the dead man (105-120)
S("dead", 105, "neigh", [A(NEI, -2, -4, 0, "worried", faces=[(107, "hollowShock")], talk=True)], close(-2, -4, push=0.06), sound="hit")
S("grave", 111, "out", [], cam([0, 3, -4], [3, 6, 14], push=0.25), door=False, extra=[{"type": "thunder", "at": 0, "gain": -4}],
  vfx=[props(*(tomb(-5, -2, 2.8, 8) + tomb(0, -8, 3.2, -6) + tomb(5.5, -3, 2.4, 14) + tomb(-1, 2, 2.0, 0) + [dict(shape="box", pos=[-1, 0.4, 2.6], size=[2.2, 0.8, 4.4], color="#2a2118")]))])
S("sudden", 115, "room", [A(NAR, -2, -4, 0, "scream", talk=False)], close(-2, -4, push=0.05, shake=IMPACT(0)), sound="hit")
S("stops", 116, "room", [], cam([2, 4.5, -10.4], [4.2, 4.8, -1.0], push=0.3), extra=[{"type": "drip", "at": 20, "gain": -6}])
S("over", 120, "roomC", [A(NAR, -2, -4, 0, "dotSmile", faces=[(122, "happyArcs")], clips=[("shrugOut", 122)])], med(-2, -4, push=0.2))
# ================================================================ 4. behind you (124-144)
S("behind", 124, "roomC", [A(NAR, -2.2, -4, 0, "nervous", faces=[(126, "worried")], talk=False, look=[0.05, 0.0])], close(-2.2, -4, push=0.06, side=-1.0), extra=[{"type": "riser_fear", "at": 0, "gain": -3}])
S("whisper", 128, "roomC", [A(NAR, -2.6, -4, 0, "hollowShock", talk=False), A(STR, 2.2, -9.2, 0, "blank", talk=True)],
  cam([-0.2, 4.1, -6.0], [3.6, 5.0, 8.0], push=0.12, fov=40, shake=TREMBLE(0, 150)))
S("turn", 134, "roomC", [A(NAR, -2.2, -4, 180, "nervous", talk=False), A(STR, 2.0, -9.4, 0, "hollowShock", talk=False)], cam([0, 4.3, -7], [-1.4, 5.2, 3.0], push=0.1, fov=42, shake=TREMBLE(0, 60)),
  extra=[{"type": "riser_burst", "at": 0, "lead": 2.0}])
S("standing", 136, "roomC", [A(NAR, -3.4, -2.0, 180, "scream", talk=False), A(STR, 0.4, -5.0, 0, "hollowShock", talk=False)], cam([0.4, 4.4, -5.0], [3.2, 4.9, 3.2], push=0.1, fov=44, shake=IMPACT(0)),
  sound="hit", extra=[{"type": "thunder", "at": 0, "gain": 0}])
S("inside", 139, "roomC", [A(NAR, -3.4, -1.0, 180, "scream", talk=False), A(STR, 0.6, -5.5, 0, "hollowShock", talk=False)], wide(0, -4, side=0, dist=17, h=4.6, ty=2.6, push=0.1, shake=TREMBLE(0, 40)))
S("end", 141, "roomC", [A(STR, 0.4, -5.5, 0, "blank", talk=False)], close(0.4, -5.5, push=0.06, side=0, dist=7.8, shake=TREMBLE(0, 60)), sound="hit")
S("part2", 142, "roomC", [A(STR, 0.4, -5.5, 0, "hollowShock", talk=False)], close(0.4, -5.5, push=0.3, side=0, dist=8.5, shake=TREMBLE(0, 120)))

# every face must stay alive
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
            if nxt - s["cue"] >= 6: a["faces"].append({"word": nxt - 1, "v": a["faces"][0]["v"]})
story = {"audio": "audio/knock.wav", "names": [], "sfx": [], "endHoldFrames": 32, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
