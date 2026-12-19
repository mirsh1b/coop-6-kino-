"""Private, offline screenplay authoring. Generated scene files are data, never executed by the host.
Timing is edit intent: measured performances and a normal-speed cut are separate acceptance tests.
"""
from pathlib import Path
import csv, io, json

ROLES = ("denis","vera")
def eq(path,value): return {"eq":[path,value]}
def F(name,value=True): return eq("flag."+name,value)
def A(seat,id): return eq("answer."+seat,id)
def state(character,value): return eq("state."+character,value)
def actor(seat,character): return eq("actor."+seat,character)
def allof(*c): return {"all":list(c)}
def anyof(*c): return {"any":list(c)}
def off(c): return {"not":c}
def setf(**kw): return {"set":kw}
def effect(flags=None,events=None,status=None,assign=None):
    return {k:v for k,v in (("set",flags),("events",events),("status",status),("assign",assign)) if v}
def rule(when,eff): return {"when":when,"effects":eff}
def route(next,when=None,eff=None): return {"when":when or {},"effects":eff or {},"next":next}
def event(id,kind,seat=None,subject=None):
    return {k:v for k,v in (("id",id),("kind",kind),("seat",seat),("subject",subject)) if v is not None}
def tab(rows,keys):
    s=io.StringIO(newline=""); w=csv.DictWriter(s,fieldnames=keys,delimiter="\t",lineterminator="\n",extrasaction="raise")
    w.writeheader();w.writerows(rows);return s.getvalue()

class Episode:
    def __init__(self,num):
        self.ep=f"E{num:02}"; self.scenes={}; self.lines={}; self.staging=[];self.options={}
    def sid(self,n):
        return f"{self.ep}.S{n:02}" if isinstance(n,int) else n
    def line(self,n,sid,voice,text,seat="both",bus="speech",direction="",spoken=""):
        lid=self.ep+f".L{n:03}"; row=dict(id=lid,scene=self.sid(sid),speaker=voice,audience=seat,bus=bus,text=text,spoken=spoken,direction=direction)
        if lid in self.lines: assert self.lines[lid]==row,(lid,self.lines[lid],row)
        self.lines[lid]=row
        return lid
    def scene(self,n,title,seconds,**attrs):
        scene=dict(id=self.sid(n),chapter=self.ep,title=title,durationMs=round(1000*seconds),shots=[],cues=[],outcomes=[],**attrs)
        assert scene["id"] not in self.scenes
        self.scenes[scene['id']]=scene;return scene
    def cue(self,s,lid,t,when=None,archive=False,owner=None,who=None):
        row=self.lines[lid];c=dict(id=s['id']+f".Q{len(s['cues'])+1:03}",lineId=lid,atMs=round(t*1000),visibility=who or row['audience'],speaker=row['speaker'],text=row['text'],bus=row['bus'])
        if when:c['when']=when
        if archive:c['archive']=True
        if owner:c['ownerCharacter']=owner
        s['cues'].append(c);return c
    def say(self,s,t,num,voice,text,seat="both",bus="speech",direction="",when=None,owner=None,archive=False,spoken=""):
        lid=self.line(num,s["id"],voice,text,seat,bus,direction,spoken); return self.cue(s,lid,t,when,archive,owner)
    def fx(self,s,t,fx,seat="both",duration=None,loop=False,when=None):
        c=dict(id=s['id']+f".F{len(s['cues'])+1:03}",fxId=f'FX.{fx:02}',atMs=round(1000*t),visibility=seat,bus='ambience')
        if duration is not None: c['durationMs']=round(duration*1000)
        if loop:c['loop']=True
        if when:c['when']=when
        s['cues'].append(c)
    def shot(self,s,seq,t,end,who,cam,space,blocking,observe,last,when=None,variant=None,id=None):
        sid=id or s["id"]+f".P{seq:02}"
        sh=dict(id=sid,visibility=who,kind="stage",atMs=round(t*1000),durationMs=round((end-t)*1000),cameraId=cam)
        if when:sh['when']=when
        if variant:sh['variant']=variant
        s['shots'].append(sh); self.staging.append(dict(id=sid,scene=s['id'],fromMs=sh['atMs'],toMs=sh['atMs']+sh['durationMs'],seat=who,camera=cam,space=space,blocking=blocking,visible=observe,last=last,variant=variant or ""))
    def pair(self,s,idx,t,end,space,blocking,den,vera,last,when=None,variant=None,camd="left",camv="right"):
        self.shot(s,idx,t,end,"denis",camd,space,blocking,den,last,when,variant)
        self.shot(s,idx+1,t,end,"vera",camv,space,blocking,vera,last,when,variant)
    def dec(self,s,num,dp,dl,vp,vl,order='parallel',options_owner=False):
        key=self.ep+f".C{num:02}";d=dict(key=key,order=order);s['decision']=d
        self.options[key]=[]
        s.setdefault("rules",[])
        for seat,p,ls in [("denis",dp,dl),("vera",vp,vl)]:
            if not ls: raise ValueError(f"{key}: no choices for {seat}")
            opts=[]
            for code,label,line_id,properties in ls:
                opt={"id":code,"label":label}
                if properties.get("when"): opt["when"]=properties["when"]
                if properties.get("relay"): opt["relay"]={"lineId":line_id}
                opts.append(opt)
                s["rules"].append(rule(A(seat,code),effect({key+"."+seat:code})))
                self.options[key].append((seat,code,line_id,properties))
            d[seat]={"prompt":p,"options":opts}
        return key
    def reply(self,s,key,dt,vt,owner=False):
        for seat,code,lid,prop in self.options[key]:
            if prop.get("relay"): continue
            self.cue(s,lid,dt if seat=="denis" else vt,F(key+"."+seat,code),owner=(seat if owner else None))
    def option(self,n,sid,voice,id,label,text,seat="both",bus="speech",when=None,relay=False,direction=""):
        lid=self.line(n,sid,voice,text,seat,bus,direction)
        return (id,label,lid,{"when":when,"relay":relay})
    def write(self,root,write_episode=True):
        root=Path(root); ep=self.ep
        # Editorial cut points were conformed to decoded masters; alternate seats/recordings are not summed.
        edits_path=Path(__file__).with_name('timing-cut.json')
        if edits_path.is_file():
            cuts=json.loads(edits_path.read_text(encoding='utf8')).get('cuts',{}).get(ep,{})
            found=set()
            for scene in self.scenes.values():
                for cue in scene.get('cues',[]):
                    k=cue['id']
                    if k not in cuts:continue
                    fix=cuts[k];assert cue.get('lineId')==fix['lineId'] and cue['atMs'] in (fix['originalMs'],fix['atMs']),('stale measured cut',k)
                    cue['atMs']=fix['atMs'];found.add(k)
            assert found==set(cuts),('orphaned editorial cues',set(cuts)-found)
        ds={f'episodes/{ep}.json':json.dumps(dict(schema=1,scenes=self.scenes),indent=2,ensure_ascii=False)+'\n'} if write_episode else {}
        if self.lines:ds[f'production/lines-{ep}.tsv']=tab(self.lines.values(),['id','scene','speaker','audience','bus','text','spoken','direction'])
        if self.staging:ds[f'production/staging-{ep}.tsv']=tab(self.staging,['id','scene','fromMs','toMs','seat','camera','space','blocking','visible','last','variant'])
        for k,v in ds.items():
            f=root/k; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(v,encoding="utf-8")
