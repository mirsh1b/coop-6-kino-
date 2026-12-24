"""Scene-local, neutral backdrops shared by explicitly authorised workstation plans."""
CITY='assets/visual/e02_s01_city_context.glb'

def city_for(shot,visual):
    # All three lawful pre-terminal cuts land on precisely the same two
    # E07.S05 window lenses. Give them only the neutral air/roof layer,
    # never another branch's corridor dressing, cast, or airliner animation.
    if isinstance(shot,str) and shot in (
        'E07.S05.P03','E07.S05.P04','E07.S05.P05',
        'E07.S05.P06','E07.S05.P07','E07.S05.P08',
    ):
        branch=('followup_h1_bay','followup_h2_bay','open_ward_bay')[(int(shot[-2:])-3)//2]
        if (visual.get('set')=='e07_airview' and visual.get('model')=='assets/visual/e07_airview.glb'
                and visual.get('dressing')=={'model':f'assets/visual/e07_{branch}.glb'}):
            return {'model':'assets/visual/e07_airfield_atmosphere.glb'}
        return None
    neutral='assets/visual/e02_s03_neutral_yard.glb'
    if shot in ('E02.S01.P05','E02.S01.P06'):
        local='e02_s01_intercom_elapsed' if shot.endswith('05') else 'e02_s01_truck_clock'
        return {'model':CITY} if visual.get('model')==neutral and visual.get('dressing')=={'model':f'assets/visual/{local}.glb'} else None
    if not isinstance(shot,str) or shot not in ('E02.S02.P03','E02.S02.P04','E02.S02.P05','E02.S02.P06'):
        return None
    role='d' if shot[-1] in '35' else 'v'
    expected={'model':f'assets/visual/e02_street_{role}.glb'}
    # Do not attach this exterior to a different world or to another role's dressing.
    if visual.get('model')!=neutral or visual.get('dressing')!=expected:
        return None
    return {'model':CITY}
