"""Only the present exterior field operator can carry the lamp across this cut."""
from .rules import StoryError

def return_lamp(visual,shot,world):
    if not visual or not any(k in visual for k in ('lossLampReturn','woundLampReturn')):return visual
    flags=world.get('flags',{});outcome=flags.get('lead.result');inside=flags.get('inside')
    allowed={f'E09.S06.P{i:02}':i for i in range(1,7)};n=allowed.get(shot['id'])
    for field,prefix in [('lossLampReturn','e09_return_lamp'),('woundLampReturn','e09_return_wound_lamp')]:
        if field in visual and (n is None or visual[field]!={k:f'assets/visual/clips/{prefix}_{n:02}_{k[0]}.json' for k in ('denis','vera')}):
            raise StoryError('invalid lamp continuity cut')
    name={'loss':'lossLampReturn','wound':'woundLampReturn'}.get(outcome)
    other={'denis':'vera','vera':'denis'}.get(inside);status=world.get('status',{})
    if name not in visual or not other or flags.get('lead.subject')!=inside or status.get(inside)!=('dead' if outcome=='loss' else 'wounded') or status.get(other)!='healthy':return visual
    return {**visual,'clip':visual[name][inside]}
