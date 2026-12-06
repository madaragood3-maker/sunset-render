// Animation clips as keyframe data (degrees, frames at 30 fps) and a seekable evaluator.
// Conventions: shoulderPitch 0 = arm down, 90 = forward, 180 = up; shoulderRoll 0 = against body, 90 = straight out;
// hipPitch + = leg forward; headYaw + = to the left of the character; headPitch + = down; torsoPitch + = lean forward.
// Timings measured on the reference (reconstruction report D, section 8); rig-space angles are estimates.
import { evalTrack, Key } from "../core/ease";
import { Registry } from "../core/registry";

export type Pose = Record<string, number>;
export type Clip = { loop?: boolean; period?: number; tracks: Record<string, Key[]> };

export const clips = new Registry<Clip>("clip");
const both = (name: string, keys: Key[]) => ({ ["L." + name]: keys, ["R." + name]: keys });

clips.add("rest", { tracks: {} });
clips.add("shrugOut", { tracks: both("shoulderRoll", [{ f: 0, v: 0 }, { f: 2, v: 40, ease: "backOut" }, { f: 3, v: 42 }, { f: 15, v: 35, ease: "settle" }]) });
clips.add("wave", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 165, ease: "snap" }, { f: 26, v: 165 }, { f: 28, v: 0, ease: "snap" }],
    "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: 72, ease: "snap" }, { f: 8.75, v: 24, ease: "sine" }, { f: 14.5, v: 72, ease: "sine" }, { f: 20.25, v: 24, ease: "sine" }, { f: 26, v: 72, ease: "sine" }, { f: 28, v: 0, ease: "snap" }],
  },
});
clips.add("handUpQuick", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 2, v: 120, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 2, v: 15, ease: "snap" }] } });
clips.add("pointUp", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 2, v: 135, ease: "snap" }, { f: 3, v: 145, ease: "backOut" }, { f: 5, v: 140 }, { f: 18, v: 140 }, { f: 20, v: 0, ease: "snap" }],
    "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: 20, ease: "snap" }, { f: 18, v: 20 }, { f: 20, v: 0, ease: "snap" }],
  },
});
clips.add("armsUp", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 2, v: 160, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 2, v: 20, ease: "snap" }]) } });
clips.add("castForward", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 7, v: 95, ease: "snap" }, { f: 9, v: 90 }], torsoPitch: [{ f: 0, v: 0 }, { f: 9, v: 0 }, { f: 11, v: -10, ease: "snap" }] } });
clips.add("castUpBoth", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 4, v: 150, ease: "snap" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 4, v: 25, ease: "snap" }]) } });
clips.add("reachForward", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 62, ease: "snap" }] } }); // arm held forward and down, as in S24
clips.add("presentPlate", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 14, v: 80, ease: "smooth" }] } });
clips.add("cheerLoop", {
  loop: true, period: 12,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 150 }, { f: 6, v: 175, ease: "sine" }, { f: 12, v: 150, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 175 }, { f: 6, v: 150, ease: "sine" }, { f: 12, v: 175, ease: "sine" }],
    ...both("shoulderRoll", [{ f: 0, v: 20 }]),
    rootY: [{ f: 0, v: 0 }, { f: 3, v: 0.15, ease: "sine" }, { f: 6, v: 0, ease: "sine" }, { f: 9, v: 0.15, ease: "sine" }, { f: 12, v: 0, ease: "sine" }],
  },
});
clips.add("walk", {
  loop: true, period: 20,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: -30 }, { f: 10, v: 30, ease: "sine" }, { f: 20, v: -30, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 30 }, { f: 10, v: -30, ease: "sine" }, { f: 20, v: 30, ease: "sine" }],
    "L.hipPitch": [{ f: 0, v: 35 }, { f: 10, v: -35, ease: "sine" }, { f: 20, v: 35, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -35 }, { f: 10, v: 35, ease: "sine" }, { f: 20, v: -35, ease: "sine" }],
  },
});
clips.add("runLeaning", {
  loop: true, period: 14,
  tracks: {
    torsoPitch: [{ f: 0, v: 28 }], ...both("shoulderPitch", [{ f: 0, v: -40 }]), headPitch: [{ f: 0, v: -25 }],
    "L.hipPitch": [{ f: 0, v: 55 }, { f: 7, v: -55, ease: "sine" }, { f: 14, v: 55, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -55 }, { f: 7, v: 55, ease: "sine" }, { f: 14, v: -55, ease: "sine" }],
  },
});

// ---- wadi story clips (added) -------------------------------------------------------------------------------
// non-looping climb: rootY rises 0 -> 5.2 studs over 150 frames while the arms reach up alternately
clips.add("climbUp", {
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 150 }, { f: 12, v: 95, ease: "sine" }, { f: 24, v: 160, ease: "sine" }, { f: 36, v: 95, ease: "sine" }, { f: 48, v: 160, ease: "sine" }, { f: 60, v: 95, ease: "sine" }, { f: 72, v: 160, ease: "sine" }, { f: 84, v: 95, ease: "sine" }, { f: 96, v: 160, ease: "sine" }, { f: 108, v: 95, ease: "sine" }, { f: 120, v: 160, ease: "sine" }, { f: 150, v: 150, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 95 }, { f: 12, v: 160, ease: "sine" }, { f: 24, v: 95, ease: "sine" }, { f: 36, v: 160, ease: "sine" }, { f: 48, v: 95, ease: "sine" }, { f: 60, v: 160, ease: "sine" }, { f: 72, v: 95, ease: "sine" }, { f: 84, v: 160, ease: "sine" }, { f: 96, v: 95, ease: "sine" }, { f: 108, v: 160, ease: "sine" }, { f: 120, v: 95, ease: "sine" }, { f: 150, v: 160, ease: "sine" }],
    "L.hipPitch": [{ f: 0, v: 40 }, { f: 12, v: -10, ease: "sine" }, { f: 24, v: 40, ease: "sine" }, { f: 36, v: -10, ease: "sine" }, { f: 48, v: 40, ease: "sine" }, { f: 150, v: 20, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -10 }, { f: 12, v: 40, ease: "sine" }, { f: 24, v: -10, ease: "sine" }, { f: 36, v: 40, ease: "sine" }, { f: 48, v: -10, ease: "sine" }, { f: 150, v: 20, ease: "sine" }],
    torsoPitch: [{ f: 0, v: 12 }],
    rootY: [{ f: 0, v: 0 }, { f: 150, v: 5.2, ease: "easeInOutSine" }],
  },
});
// both hands shove forward (door that will not open)
clips.add("pushDoor", {
  loop: true, period: 16,
  tracks: {
    ...both("shoulderPitch", [{ f: 0, v: 88 }]),
    torsoPitch: [{ f: 0, v: 8 }, { f: 4, v: 22, ease: "snap" }, { f: 9, v: 22 }, { f: 12, v: 8, ease: "sine" }, { f: 16, v: 8 }],
    headPitch: [{ f: 0, v: 5 }, { f: 4, v: 15, ease: "snap" }, { f: 12, v: 5, ease: "sine" }],
  },
});
// elbow smashes the glass: right arm swings back and forward
clips.add("smashGlass", {
  loop: true, period: 18,
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 150 }, { f: 6, v: 30, ease: "snap" }, { f: 9, v: 95, ease: "snap" }, { f: 18, v: 150, ease: "sine" }],
    "L.shoulderPitch": [{ f: 0, v: 60 }],
    torsoPitch: [{ f: 0, v: 0 }, { f: 6, v: -8, ease: "snap" }, { f: 9, v: 14, ease: "snap" }, { f: 18, v: 0, ease: "sine" }],
  },
});
// one arm up, gripping; the other swings loose
clips.add("hangOnArm", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 170 }], "R.shoulderRoll": [{ f: 0, v: 10 }],
    "L.shoulderPitch": [{ f: 0, v: 20 }, { f: 10, v: 45, ease: "sine" }, { f: 20, v: 20, ease: "sine" }, { f: 30, v: 45, ease: "sine" }],
    torsoPitch: [{ f: 0, v: 6 }],
  },
});
// shake the stung hand
clips.add("shakeHand", {
  loop: true, period: 8,
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 110 }, { f: 2, v: 140, ease: "snap" }, { f: 4, v: 110, ease: "snap" }, { f: 6, v: 140, ease: "snap" }, { f: 8, v: 110, ease: "snap" }],
    "L.shoulderPitch": [{ f: 0, v: 20 }], headPitch: [{ f: 0, v: 8 }],
  },
});
// flailing wave for rescue
clips.add("waveBoth", {
  loop: true, period: 14,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 165 }], "R.shoulderPitch": [{ f: 0, v: 165 }],
    "L.shoulderRoll": [{ f: 0, v: 70 }, { f: 7, v: 25, ease: "sine" }, { f: 14, v: 70, ease: "sine" }],
    "R.shoulderRoll": [{ f: 0, v: 25 }, { f: 7, v: 70, ease: "sine" }, { f: 14, v: 25, ease: "sine" }],
    rootY: [{ f: 0, v: 0 }, { f: 3.5, v: 0.2, ease: "sine" }, { f: 7, v: 0, ease: "sine" }, { f: 10.5, v: 0.2, ease: "sine" }, { f: 14, v: 0, ease: "sine" }],
  },
});
// slump, hands on knees, gasping
clips.add("pant", {
  loop: true, period: 24,
  tracks: {
    ...both("shoulderPitch", [{ f: 0, v: 40 }]),
    torsoPitch: [{ f: 0, v: 28 }, { f: 12, v: 36, ease: "sine" }, { f: 24, v: 28, ease: "sine" }],
    headPitch: [{ f: 0, v: 12 }],
  },
});
// roll away: two full somersaults
clips.add("tumble", {
  tracks: {
    torsoPitch: [{ f: 0, v: 0 }, { f: 40, v: 720, ease: "easeInOutSine" }],
    rootY: [{ f: 0, v: 0 }, { f: 8, v: 1.2, ease: "sine" }, { f: 16, v: 0.2, ease: "sine" }, { f: 24, v: 1.2, ease: "sine" }, { f: 32, v: 0.2, ease: "sine" }, { f: 40, v: 0, ease: "sine" }],
    ...both("shoulderPitch", [{ f: 0, v: 60 }]),
  },
});
// stiff with fright
clips.add("frozenFear", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 20 }, { f: 3, v: 55, ease: "snap" }]), ...both("shoulderRoll", [{ f: 0, v: 5 }, { f: 3, v: 30, ease: "snap" }]) } });
// look-and-point to the far light
clips.add("pointFar", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 4, v: 95, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 4, v: 10, ease: "snap" }] } });

// left arm grips above, right arm hangs (the stung hand)
clips.add("hangOnLeft", {
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 170 }], "L.shoulderRoll": [{ f: 0, v: 10 }],
    "R.shoulderPitch": [{ f: 0, v: 15 }, { f: 12, v: 35, ease: "sine" }, { f: 24, v: 15, ease: "sine" }], "R.shoulderRoll": [{ f: 0, v: 12 }],
    torsoPitch: [{ f: 0, v: 6 }],
  },
});
// one-armed climbing: the left arm reaches up in steps, the right hangs limp
clips.add("climbOne", {
  loop: true, period: 30,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 110 }, { f: 12, v: 168, ease: "snap" }, { f: 30, v: 110, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 12 }], "R.shoulderRoll": [{ f: 0, v: 10 }],
    "L.hipPitch": [{ f: 0, v: 35 }, { f: 15, v: -15, ease: "sine" }, { f: 30, v: 35, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -15 }, { f: 15, v: 35, ease: "sine" }, { f: 30, v: -15, ease: "sine" }],
    torsoPitch: [{ f: 0, v: 14 }],
  },
});
// right arm reaches straight up for a hold
clips.add("reachUp", { tracks: { "R.shoulderPitch": [{ f: 0, v: 60 }, { f: 8, v: 172, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 5 }, { f: 8, v: 10, ease: "snap" }], "L.shoulderPitch": [{ f: 0, v: 100 }, { f: 8, v: 120, ease: "sine" }] } });
// climbing with both arms, looping (height comes from the actor's `rise`)
clips.add("climbLoop", {
  loop: true, period: 24,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 100 }, { f: 12, v: 165, ease: "sine" }, { f: 24, v: 100, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 165 }, { f: 12, v: 100, ease: "sine" }, { f: 24, v: 165, ease: "sine" }],
    "L.hipPitch": [{ f: 0, v: 35 }, { f: 12, v: -15, ease: "sine" }, { f: 24, v: 35, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -15 }, { f: 12, v: 35, ease: "sine" }, { f: 24, v: -15, ease: "sine" }],
    torsoPitch: [{ f: 0, v: 10 }],
  },
});
// slip: both arms flail up, then catch
clips.add("slip", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 120 }, { f: 3, v: 175, ease: "snap" }, { f: 10, v: 130, ease: "sine" }]), ...both("shoulderRoll", [{ f: 0, v: 10 }, { f: 3, v: 40, ease: "snap" }]), torsoPitch: [{ f: 0, v: 0 }, { f: 3, v: -12, ease: "snap" }, { f: 10, v: 8, ease: "sine" }] } });
// big jump: crouch then spring (height comes from `rise`)
clips.add("leap", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 20 }, { f: 4, v: 170, ease: "snap" }, { f: 16, v: 120, ease: "sine" }]), "L.hipPitch": [{ f: 0, v: 0 }, { f: 4, v: 50, ease: "snap" }], "R.hipPitch": [{ f: 0, v: 0 }, { f: 4, v: -35, ease: "snap" }], torsoPitch: [{ f: 0, v: 0 }, { f: 4, v: 20, ease: "snap" }] } });

/** pose of a clip at local frame f (frames since the clip started). Pure and seekable. */
export const evalClip = (id: string, f: number): Pose => {
  const c = clips.get(id);
  const lf = c.loop && c.period ? ((f % c.period) + c.period) % c.period : f;
  const pose: Pose = {};
  for (const [name, keys] of Object.entries(c.tracks)) pose[name] = evalTrack(keys, lf);
  return pose;
};
