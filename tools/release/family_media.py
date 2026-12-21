"""Portable High includes the approved scene branches, not an arbitrary nested file tree."""
from pathlib import PurePosixPath
import re

def call_media(sid, base):
    result=set()
    if not isinstance(sid,str) or not re.fullmatch(r'E10\.S04\.P0[1-6]',sid) or base.get('familyCallCut')!='home_denis':
        raise ValueError('unexpected family-call shot')
    table=base['callTakes']
    if not isinstance(table,dict):raise ValueError('unexpected call table')
    n=int(sid[-2:])
    for tag,row in table.items():
        if not isinstance(tag,str) or not isinstance(row,dict) or not isinstance(row.get('cast'),list) or row.get('setup')!='measured':
            raise ValueError('unexpected call resource')
        if set(row)-{'model','clip','cast','set','setup','dressing'}:raise ValueError('unexpected call resource field')
        if n in (3,4):
            if not re.fullmatch('family/(?:home|denis|vera|anton|nina|timur|asya)',tag) or row['cast']:raise ValueError('unexpected family room')
            stem='e10_family_'+tag.split('/')[1]; models={f'assets/visual/{stem}.glb'};dress=None
        else:
            if not re.fullmatch(r'room/(?:staff|(?:remote|field)/(?:denis|vera)/(?:denis|vera|asya|timur|lida))',tag):raise ValueError('unexpected call participant')
            stem='e10_call_'+tag.replace('/','_')
            seat='denis' if n in (1,5) else 'vera'
            ward=tag=='room/remote/'+seat+'/'+seat
            models={'assets/visual/e10_call_ward_outpost.glb' if ward else 'assets/visual/e10_competition_hall.glb'}
            dress=None if ward else {'model':'assets/visual/e10_call_duty_neutral.glb'}
        clip=f'assets/visual/clips/{stem}_{n:02}.json'
        if row.get('model') not in models or row.get('clip')!=clip or row.get('dressing')!=dress:raise ValueError('unapproved call asset')
        result.update(models);result.add(clip)
        if dress:result.add(dress['model'])
        for actor in row['cast']:
            if not isinstance(actor,dict) or not isinstance(actor.get('model'),str) or not re.fullmatch(r'assets/visual/actor[0-9]{2}\.glb',actor['model']):
                raise ValueError('unapproved call cast model')
            result.add(actor['model'])
    return result
