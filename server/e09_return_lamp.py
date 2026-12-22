"""Only the present exterior field operator can carry the lamp across this cut."""
from .rules import StoryError

def return_lamp(visual,shot,world):
    if not visual or 'lossLampReturn' not in visual:return visual
    table=visual['lossLampReturn'];allowed={f'E09.S06.P{i:02}':i for i in range(1,7)}
    n=allowed.get(shot['id'])
    if n is None or table!={k:f'assets/visual/clips/e09_return_lamp_{n:02}_{k[0]}.json' for k in ('denis','vera')}:
        raise StoryError('invalid lamp continuity cut')
    flags=world.get('flags',{});inside=flags.get('inside');other={'denis':'vera','vera':'denis'}.get(inside);status=world.get('status',{})
    if not other or flags.get('lead.result')!='loss' or flags.get('lead.subject')!=inside or status.get(inside)!='dead' or status.get(other)!='healthy':return visual
    return {**visual,'clip':table[inside]}
