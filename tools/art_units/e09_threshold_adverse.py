"""Finish the existing E09.S05 second half from either authored first-half cut.

Both lenses see the same physical time. Keep desk geometry and private props
with the first-half capability; never mirror the environment or rewrite story.
"""
from copy import deepcopy
from math import cos, radians, sin
from pathlib import Path
import argparse

from e02_street_reels import hand, load, rig, tr, write
from e09_exit_safe import copy_end, f
from e09_print_set import ROOT, V
from e04_balance import bake
from merge_unit import write as merge

DURATION = 10
SEATS = ("denis", "vera")
REELS = {"loss": ("05", "06"), "wound": ("07", "08")}
OPENERS = {"denis": ("01", "02"), "vera": ("03", "04")}


def continue_actor(prev, root, neck, spine, drop):
    previous = lambda name, fallback: prev.get(name, [[0, *fallback]])[-1][1:]
    a = rig([(0, *prev["root"][-1][1:]), *root],
            [(0, *previous("neck", (0, 0, 0))), *neck],
            [(0, *previous("spine", (0, 0, 0))), *spine],
            [(0, *previous("drop", (0,))), *drop])
    bake(a, DURATION, {side: tuple(v[-1][1:]) for side, v in prev["feet"].items()})
    for side, track in prev.get("hands", {}).items():
        start = track["keys"][-1][1:]
        values = deepcopy(track)
        values["keys"] = [[0, *start], [.22, *start], [.87, *start[:3], 0], [10, *start[:3], 0]]
        values["grip"] = [[0, track["grip"][-1][1]], [.87, 0], [10, 0]]
        a.setdefault("hands", {})[side] = values
    return a


def performance(prior, inside, outcome):
    outside = SEATS[1-SEATS.index(inside)]
    old = prior["actors"]
    a = copy_end(old, DURATION)
    loss = outcome == "loss"
    # Same doorway and planted marks. One take leaves a visibly empty
    # foreground rather than recycling the benign exit; the other holds on
    # the seated person's response while the witnesses notice and approach.
    if loss:
        depart = [(1.13, 2.85, -1.78, 162), (2.18, 2.89, -2.04, 42),
                  (3.36, 3.02, -2.36, 38), (4.7, 3.10, -2.75, 12),
                  (6.2, 3.14, -3.12, -9), (8.0, 3.21, -3.42, -8), (10, 3.21, -3.42, -8)]
        drop = [(2.4, -.036), (4.7, -.10), (6.2, -.22), (7.7, -.48), (10, -.48)]
        survivors = [(1.25, 2.895, -.897, -8), (2.95, 2.96, -.972, -14),
                     (4.4, 3.04, -1.115, -24), (6.4, 3.08, -1.20, -23), (10, 3.08, -1.20, -23)]
        witness = [(2.3, 3.47, -2.115, -99), (4.1, 3.5, -2.19, -83),
                   (6.35, 3.47, -2.22, -72), (8.36, 3.40, -2.23, -58), (10, 3.40, -2.23, -58)]
    else:
        depart = [(1.18, 2.85, -1.78, 165), (2.28, 2.85, -1.99, 91),
                  (3.72, 2.83, -2.135, 47), (5.28, 2.80, -2.16, 23),
                  (7.52, 2.805, -2.16, 25), (10, 2.81, -2.15, 21)]
        drop = [(2.4, -.12), (4.5, -.43), (6.1, -.49), (7.85, -.46), (10, -.47)]
        survivors = [(1.25, 2.895, -.897, -8), (2.47, 2.93, -1.00, -13),
                     (3.72, 2.98, -1.15, -16), (5.70, 3.10, -1.47, -18),
                     (7.4, 3.15, -1.56, -23), (10, 3.15, -1.56, -23)]
        witness = [(1.85, 3.48, -2.13, -96), (3.72, 3.47, -2.16, -100),
                   (5.14, 3.42, -2.14, -104), (6.9, 3.37, -2.10, -101), (10, 3.35, -2.08, -102)]
    a[inside] = continue_actor(old[inside], depart,
        [(1.44, 13, -5, 1), (2.67, 19, -7, -3), (4.5, 26, -8, 3),
         (6.3, 13, 9, -2), (7.7, 14 if loss else 4, 0 if loss else 12, 0), (10, 13 if loss else 5, 0, 0)],
        [(1.7, 8, 3, 0), (3.4, 16, -3, 3), (5.39, 23, -5, 2), (7.29, 21 if loss else 12, -3, 0), (10, 21 if loss else 10, -3, 0)], drop)
    a[outside] = continue_actor(old[outside], survivors,
        [(1.5, 5, 9, 0), (2.6, 12, 1, -2), (4.2, 9, -12, 0), (6.18, 15, 6, 1), (8.1, 8, -8, -1), (10, 12, 0, 0)],
        [(1.5, 4, 0, 1), (4.5, 12, 2, 1), (6.6, 18 if loss else 22, -4, 2), (8.6, 10, -6, 1), (10, 9, -3, 1)],
        [(1.75, -.058), (4.6, -.117), (6.2, -.14 if loss else -.205), (8.9, -.10 if loss else -.19), (10, -.11 if loss else -.19)])
    a["older"] = continue_actor(old["older"], witness,
        [(2.48, 9, 14, 0), (4.09, 16, 5, -2), (6.55, 14, -2, 2), (8.4, 5 if loss else 12, 6, 1), (10, 10, 1, 0)],
        [(1.8, 6, 0, 0), (3.8, 9, 1, 1), (6.0, 10, 2, 2), (8.2, 12, -3, 1), (10, 9, 0, 0)],
        [(2.3, -.057), (4.5, -.09), (7.9, -.11), (10, -.102)])
    if not loss:
        # The same two palms share one measured point on both cameras. After
        # the seated person's fingers settle, the witness stays with them.
        contact = [(0,3.04,-2.10,1.12),(2.8,3.043,-2.09,1.11),
                   (4.38,3.043,-2.105,1.104),(5.4,3.071,-2.127,1.031),
                   (6.65,3.087,-2.128,.994),(7.81,3.087,-2.116,1.019),(10,3.084,-2.116,1.016)]
        for role,which,direction in ((inside,"r",-1),("older","l",1)):
            pose = a[role]
            initial = old[role].get("hands",{}).get(which)
            initial_value = initial["keys"][-1][1:] if initial else (3.04,-2.10,1.12,0)
            rows = [[0,*initial_value]]
            grips = [[0,initial["grip"][-1][1] if initial else 0]]
            for i in range(1,81):
                t=i/8
                w=f([(0,initial_value[-1]),(.65,0),(3.8,0),(5.95,1),(10,1)],t)[0]
                x,y,z=f(contact,t)
                x+=direction*.022
                if t<.65:
                    x,y,z=initial_value[:3]
                rows.append([t,round(x,6),round(y,6),round(z,6),round(w,6)])
                grips.append([t,round(.33*w,6)])
            hand(pose,which,rows,grips)
            pose["hands"][which]["pad"]="palm_locked"
    return a


def common_props(prior, actors, inside, outcome):
    p = copy_end(prior["props"], DURATION)
    holder = SEATS[1-SEATS.index(inside)]
    start = prior["props"]["p09_exit_lamp"]["transform"][-1][1:7]
    lamp, keys, grips = [], [], []
    old = prior["actors"][holder]["hands"]["l"]
    prior_hand = old["keys"][-1][1:4]
    for i in range(81):
        t = i/8
        x,y,a = f(actors[holder]["root"], t)
        yaw = radians(a)
        # Drive lamp and contact from one world trace. Initial camera cut has
        # exact position, orientation and palm; then weight settles naturally.
        w = f([(0,0),(.72,.49),(1.54,1),(10,1)],t)[0]
        dx,dy = .16*cos(yaw)+.075*sin(yaw), .16*sin(yaw)-.075*cos(yaw)
        z = f([(0, 1.177),(2.55,1.21),(4.5,1.135),(7.7,1.02 if outcome=="wound" else 1.128),(10,1.035 if outcome=="wound" else 1.132)],t)[0]
        new = [x+dx,y+dy,z,7 if outcome=="loss" else -11,0,164]
        row = [round(s+(n-s)*w,6) for s,n in zip(start,new)]
        lamp.append((t,*row))
        palm = [row[0],row[1]+.002,row[2]+.105]
        keys.append([t,*[round(s+(d-s)*w,6) for s,d in zip(prior_hand,palm)], old["keys"][-1][-1] if not i else 1])
        grips.append([t, round(old["grip"][-1][1]+(.53-old["grip"][-1][1])*w,6)])
    if inside == "vera" and outcome == "wound":
        # Enter the clear western side of the jamb; only open the left arm
        # sideways AFTER the lamp crosses the narrow threshold. A separate
        # observer kneels in front; do not extend into their torso.
        lamp=[list(row) for row in lamp]
        for light, palm, grasp in zip(lamp, keys, grips):
            t=light[0]
            if t<=0 or t>=DURATION: continue
            u=f([(0,0),(1.45,1),(8.05,1),(10,0)],t)[0]
            passed=f([(0,0),(2.20,0),(4.20,1),(10,1)],t)[0]
            ff=.205-.260*passed
            ll=.012+.338*passed
            zz=-.195-.040*passed
            angle=radians(f(actors[holder]["root"],t)[2])
            retract=sin(radians(180*max(0,min(1,(t-8.05)/1.95))))**2
            step=(u*(ll*cos(angle)+ff*sin(angle))+0.080*retract,u*(ll*sin(angle)-ff*cos(angle))+0.140*retract,u*zz-.120*retract)
            for axis,delta in enumerate(step,1):
                light[axis]=round(light[axis]+delta,6)
                palm[axis]=round(palm[axis]+delta,6)
            light[6]=round(light[6]-95*u,6)
            grasp[1]=round(grasp[1]+(.28-grasp[1])*u,6)
    p["p09_exit_lamp"] = tr(*lamp)
    hand(actors[holder], "l", keys, grips)
    actors[holder]["hands"]["l"]["pad"] = "palm_locked"
    frame = prior["props"]["p09_exit_frame"]["transform"][-1]
    if outcome == "loss":
        arcs = [(0,frame[4]), (1.11,frame[4]), (1.51,16), (1.86,51), (2.24,91),
                (2.46,86), (2.88,91), (10,91)]
    else:
        arcs = [(0,frame[4]), (1.11,frame[4]), (1.63,11), (2.12,-4), (2.68,5), (3.35,2), (10,2)]
    p["p09_exit_frame"] = tr(*[(t,*frame[1:4],r,*frame[5:7]) for t,r in arcs])
    return p


def lens(seat, inside, outcome):
    # A witness stays across the jamb; the inside view gives up its close
    # height and becomes a fixed, non-bodycam angle before the next scene.
    # All marks are in the same actual corridor, not role-coloured copies.
    negative = [
        (0, 2.37,-1.83,1.60, 2.91,-1.92,1.34,30),
        (1.08, 2.40,-1.80,1.59, 2.99,-1.99,1.27,29),
        (2.47, 2.53,-1.80,1.68, 3.03,-2.16,1.22,29),
        (4.32, 2.47,-1.81,1.64, 3.16,-2.63,1.16,29),
        (6.73, 2.49,-1.85,1.58, 3.23,-2.63,1.10,29),
        (8.59, 2.53,-1.85,1.58, 3.30,-2.34,1.23,31),
        (10, 2.56,-1.84,1.57, 3.28,-2.24,1.34,31)]
    positive = [
        (0, 2.43,-.89,1.61, 2.88,-1.79,1.31,29),
        (1.11, 2.44,-.91,1.62, 2.88,-1.78,1.25,28),
        (2.63, 2.44,-1.00,1.60, 2.95,-1.98,1.21,30),
        (4.2, 2.44,-1.05,1.56, 3.13,-2.38,1.18,30),
        (6.5, 2.44,-1.06,1.57, 3.22,-2.56,1.03,33),
        (8.27, 2.45,-1.06,1.57, 3.22,-2.34,1.11,30),
        (10, 2.46,-1.06,1.57, 3.16,-2.26,1.29,30)]
    if outcome == "wound":
        negative = [
            (0, 2.37,-1.83,1.60, 2.91,-1.92,1.34,30),
            (1.08, 2.39,-1.81,1.61, 2.94,-1.99,1.28,29),
            (2.47, 2.56,-1.76,1.61, 2.95,-2.04,1.17,29),
            (4.32, 2.44,-1.86,1.48, 2.96,-2.14,1.07,29),
            (6.73, 2.40,-1.90,1.38, 2.99,-2.13,1.03,31),
            (8.59, 2.45,-1.96,1.36, 2.99,-2.13,1.11,31),
            (10, 2.46,-1.97,1.36, 2.99,-2.13,1.09,31)]
        positive = [
            (0, 2.43,-.89,1.61, 2.88,-1.79,1.31,29),
            (1.11, 2.42,-.91,1.61, 2.85,-1.75,1.27,28),
            (2.63, 2.44,-1.00,1.63, 2.88,-1.94,1.23,28),
            (4.2, 2.43,-1.04,1.56, 2.93,-2.07,1.08,28),
            (6.5, 2.42,-1.06,1.51, 2.99,-2.13,1.07,29),
            (8.27, 2.42,-1.10,1.48, 3.01,-2.10,1.06,29),
            (10, 2.44,-1.11,1.48, 2.99,-2.13,1.08,29)]
    return [list(key) for key in (negative if seat==inside else positive)]


def build(root, outcome):
    root = Path(root)
    grants = load(root / "art/units/E09.json")["shots"]
    cuts = {}
    for inside, openers in OPENERS.items():
        prev = []
        for number in openers:
            grant = deepcopy(grants["E09.S05.P"+number])
            path = grant.get("clip") or grant["performances"]["IV"]["clip"]
            prev.append((grant,load(root/path)))
        actors = performance(prev[0][1], inside, outcome)
        shared = common_props(prev[0][1], actors, inside, outcome)
        for seat,number,(grant,prior) in zip(SEATS, REELS[outcome], prev):
            path = V + f"clips/e09_threshold_{outcome}_{number}_{inside[0]}.json"
            props = copy_end(prior["props"], DURATION)
            props.update({k:v for k,v in shared.items() if k.startswith("p09_exit_")})
            score = {"version":1,"clock":"shot","baked":True,"duration":10,
                     "camera":lens(seat,inside,outcome),"actors":actors,"props":props}
            write(root/path, score)
            key = "E09.S05.P"+number
            if inside == "denis":
                cuts[key] = {k:v for k,v in grant.items() if k not in ("clip","variantOnly","performances","portraits")}
                cuts[key]["clip"] = path
            else:
                cuts[key]["insideVeraCut"] = {"clip":path,"dressing":grant["dressing"]}
    merge(root,"E09",{"schema":1,"shots":cuts},cuts,replace=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outcome", choices=REELS)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    build(args.root,args.outcome)
