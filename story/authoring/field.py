"""Private camera/staging helpers for the field episodes."""
from draft import *
def feed(b,s,num,start,end,space,who,call,mark,visible,last,when=None):
    """Author a second *physical* stream. Never carries another seat's private sound or overlay."""
    b.shot(s,num,start,end,'both','cam-'+who,space,mark,visible,last,when)
    s['shots'][-1].update(frame='bodycam',callSign=call,cameraLabel='Камера • '+call,alternate=True)
def maincams(s):
    for sh in s['shots']:
        if sh.get('kind')=='stage' and sh.get('visibility') in ROLES and not sh.get('frame'):
            seat=sh['visibility'];sh.update(frame='bodycam',callSign='КЛЁН' if seat=='denis' else 'ВЕГА',cameraLabel='Моя камера',cameraId=seat)
def room(b,s,t,end,loopid=2):
    b.fx(s,t,loopid,duration=end-t,loop=True);s['cues'][-1]['holdBed']=True
