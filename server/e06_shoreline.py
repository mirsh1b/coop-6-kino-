"""Host-only continuity of a two-seat cinematic, without changing protocol or save schema."""
def shoreline_cut(base, shot_id, world):
    if not base or base.get("stationaryPlatform") is not True:
        return base
    ident = {"E06.S02.P09": "d", "E06.S02.P10": "v", "E06.S02.P90": "t"}.get(shot_id)
    if ident is None or world.get("flags", {}).get("brace.checked") is not False:
        return base
    # Paths are constants derived solely from the accepted shot ID. No world
    # strings, browser inputs or private role dressing can change this grant.
    return {**base, "clip": f"assets/visual/clips/e06_wait_fixed_{ident}.json",
            "dressing": {"model": f"assets/visual/e06_wait_fixed_{ident}.glb"}}
