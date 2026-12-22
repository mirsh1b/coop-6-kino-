"""One shared, already public courtyard behind four separately granted workstations."""
CITY='assets/visual/e02_s01_city_context.glb'

def city_for(shot,visual):
    if not isinstance(shot,str) or shot not in ('E02.S02.P03','E02.S02.P04','E02.S02.P05','E02.S02.P06'):
        return None
    role='d' if shot[-1] in '35' else 'v'
    expected={'model':f'assets/visual/e02_street_{role}.glb'}
    # Do not attach this exterior to a different world or to another role's dressing.
    if visual.get('model')!='assets/visual/set06.glb' or visual.get('dressing')!=expected:
        return None
    return {'model':CITY}
