"""Keep a local wardrobe item on its filmed joint at the common camera cut."""
def wrap_exit(base, shot_id, world):
    tail = {"E08.S06.P07": "07", "E08.S06.P08": "08"}.get(shot_id)
    if (tail is None or not base or base.get("model") != "assets/visual/e08_night_court.glb"
            or base.get("clip") != f"assets/visual/clips/e08_canopy_s06p{tail}.json"
            or base.get("dressing") != {"model": "assets/visual/e08_canopy_exit.glb"}):
        return base
    flag = world.get("flags", {}).get("med.late")
    if flag not in ("denis", "vera"):
        return base
    variant = "r1" if flag == "denis" else "r2"
    return {**base, "clip": f"assets/visual/clips/e08_exit_wrap_{variant}p{tail}.json",
            "dressing": {"model": f"assets/visual/e08_threshold_{variant}.glb"}}
