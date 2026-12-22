"""Small civilian dressing for the genuine linked printworks. Extend source GLB without touching its private images or offsets."""
from pathlib import Path
import math,struct,json
from e09_print_set import model
from e03_court_model import js,align
def bits():
 m=model()
 for n,col,r,me in [('bluecase','5e7779',.71,.12),('wear','78817a',.58,.30),('wetshell','5b6661',.47,.31),('pulp','a89e86',.98,0),('lens','dbcfaa',.26,.15),('sealant','8c927d',.56,.20)]:
  m.mat(n,col,r,me)
 b=m.box;t=m.tube;q=m.quad
 n='p09_exit_lamp'
 # The right-hand lamp has a small physical handle on its upper side and several rounded fittings on the casing.
 t(n,'bluecase',(0,-.116,0),(0,.111,0),.050,22,.046);t(n,'wear',(0,.101,0),(0,.116,0),.057,28);t(n,'lens',(0,.115,0),(0,.120,0),.047,28)
 t(n,'wear',(0,-.115,0),(0,-.129,0),.045,24);t(n,'rubber',(0,-.126,0),(0,-.132,0),.038,24)
 for y in (-.080,.072):t(n,'wetshell',(0,y,.031),(0,y,.099),.013,10)
 t(n,'rubber',(0,-.082,.10),(0,.077,.10),.018,14)
 for k in range(12):
  r=math.tau*k/12;x=math.cos(r)*.048;z=math.sin(r)*.048;t(n,'ink',(x,-.094,z),(x,-.036,z),.004,8)
 n='press_exit_lamp_stool';b(n,'oak',(3.285,-.628,.932),(.286,.253,.057))
 for x in (3.167,3.407):
  for y in (-.723,-.533):b(n,'darkmetal',(x,y,.465),(.027,.027,.93))
 # A light screen on its own stand can fold down harmlessly over the wet discarded leaf.
 n='p09_exit_frame'
 for x in (-.245,.245):t(n,'wetshell',(x,0,.041),(x,0,1.086),.021,12)
 for z in (.043,1.079):t(n,'wear',(-.25,0,z),(.25,0,z),.021,12)
 for j in range(4):t(n,'sealant',(-.22,0,.23+j*.20),(.22,0,.23+j*.20),.0059,8)
 for j in range(9):b(n,'pulp',(-.183+j*.045,-.018,.552),(.031,.01,.89-.029*(j%3)))
 n='p09_exit_leaf'
 for j in range(16):
  x=-.19+j*.025
  f=lambda x,y:(x,y,.007+.007*math.sin(13*x+5*y))
  q(n,'paper',f(x,-.185),f(x+.025,-.185),f(x+.025,.188),f(x,.188))
 for j in range(5):t(n,'pulp',(-.121,-.09+j*.043,.017),(.105,-.09+j*.044,.020),.0025,7)
 n='press_exit_frame_foot';b(n,'wetshell',(2.136,-1.682,.045),(.525,.13,.09))
 for j in range(14):b(n,'wear',(1.90+j*.036,-1.635,.085),(.012,.053,.008))
 return m
def glb(path):
 raw=Path(path).read_bytes();j=struct.unpack_from('<I',raw,12)[0];return json.loads(raw[20:20+j]),raw[28+j:]
def bridge(base,extra,out):
 a,raw=glb(base);b,room=glb(extra);keys=('nodes','meshes','materials','accessors','bufferViews');offset={k:len(a.get(k,[])) for k in keys}
 assert len(a['buffers'])==len(b['buffers'])==1 and not b.get('images') and not b.get('textures')
 for v in b['bufferViews']:v['byteOffset']=v.get('byteOffset',0)+len(raw)
 for x in b['accessors']:x['bufferView']+=offset['bufferViews']
 for m in b['meshes']:
  for p in m['primitives']:
   p['material']+=offset['materials'];p['indices']+=offset['accessors'];p['attributes']={k:x+offset['accessors'] for k,x in p['attributes'].items()}
 ext='KHR_lights_punctual';lights=a.setdefault('extensions',{}).setdefault(ext,{}).setdefault('lights',[]);i=len(lights)
 lights.append({'type':'spot','spot':{'innerConeAngle':.46,'outerConeAngle':.93},'name':'small warm civil lantern','color':[1.,.86,.64],'range':1.68,'intensity':2.8})
 if ext not in a.setdefault('extensionsUsed',[]):a['extensionsUsed'].append(ext)
 for n in b['nodes']:
  n['mesh']+=offset['meshes']
  if n['name']=='p09_exit_lamp':
   n['children']=[offset['nodes']+len(b['nodes'])]
   n['extras']={'stageGrantOnly':True}
  if n['name'] in ('p09_exit_frame','p09_exit_leaf'):n['extras']={'stageGrantOnly':True}
 b['nodes'].append({'name':'p09_exit_lamp_emitter','translation':[0,0,-.18],'extensions':{ext:{'light':i}}})
 for material in b['materials']:
  if material['name']=='lens':material['emissiveFactor']=[.65,.43,.20]
  if material['name']=='paper':material['doubleSided']=True
 for k in keys:a.setdefault(k,[]).extend(b[k])
 a['scenes'][a.get('scene',0)]['nodes'].extend(n+offset['nodes'] for n in b['scenes'][b.get('scene',0)]['nodes']);payload=raw+room;a['buffers'][0]['byteLength']=len(payload);header=align(js(a),b' ')
 Path(out).write_bytes(struct.pack('<III',0x46546c67,2,28+len(header)+len(payload))+struct.pack('<II',len(header),0x4e4f534a)+header+struct.pack('<II',len(payload),0x004e4942)+payload)
