"""Three original service garments on the two original rigs. No equipment mechanics.
Surfaces sample each performer's actually fitted garment and inherit its joint weights.
"""
import math
import bpy
import numpy as np
from mathutils import Vector
def make(rig,clothes,body,actor,kmat,acc,prep):
 actor_tag=actor[-2:]; lead=actor=='actor01'
 joint=lambda n:rig.matrix_world @ rig.data.bones[n].head_local
 chest,neck,pel=joint('spine_03'),joint('neck_01'),joint('pelvis');scale=(neck.z-pel.z)/.52
 def fabric(name,c,rough,img=None,nrm=False):
  m=kmat(name,c,rough);tree=m.node_tree;pbs=tree.nodes['Principled BSDF']
  pbs.inputs['Sheen Weight'].default_value=0.0  # exported white sheen is not a textile roughness signal
  if img:
   tex=tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(prep/img),check_existing=True);tree.links.new(tex.outputs['Color'],pbs.inputs['Base Color'])
  if nrm:
   tex=tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(prep/'uniform-normal.jpg'),check_existing=True);tex.image.colorspace_settings.name='Non-Color'
   norm=tree.nodes.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=.58;tree.links.new(tex.outputs['Color'],norm.inputs['Color']);tree.links.new(norm.outputs['Normal'],pbs.inputs['Normal'])
  return m
 cotton=fabric('Kit canvas | storm blue',(.09,.15,.18),.86,'uniform-trainee.jpg',True)
 broad=fabric('Kit serge | maritime blue',(.064,.12,.17),.82,'uniform-patrol.jpg',True)
 wax=fabric('Kit wax shell | graphite',(.028,.039,.045),.52,'uniform-elite.jpg',True)
 panel=fabric('Kit serge yoke',(.078,.132,.170),.72);edge=fabric('Kit moss woven trim',(.183,.216,.164),.77)
 blue=fabric('Kit cyan reflective',(.245,.431,.461),.49);satin=fabric('Kit wax storm baffle',(.049,.081,.090),.48)
 ivory=fabric('Kit raised silver stitch',(.46,.51,.47),.55);cuff=fabric('Kit elastic binding',(.015,.029,.037),.90)
 amber=fabric('Kit muted orange marker',(.46,.18,.063),.66)
 def bind(obj,wmap):
  obj.parent=rig
  groups={}
  for i,ls in enumerate(wmap):
   for name,w in ls:
    if name not in rig.data.bones or w<=.0002:continue
    group=groups.get(name)
    if group is None:group=obj.vertex_groups.new(name=name);groups[name]=group
    group.add([i],w,'REPLACE')
  mod=obj.modifiers.new('Follow service garment','ARMATURE');mod.object=rig
 def geo(name,v,f,mat,weights,uv=None):
  if not f:return
  me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();obj=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(obj);me.materials.append(mat)
  if uv:
   lay=me.uv_layers.new(name='Source fitted textile')
   for p in me.polygons:
    for li,coord in zip(p.loop_indices,uv[p.index]):lay.data[li].uv=coord
  for p in me.polygons:p.use_smooth=True
  bind(obj,weights);return obj
 # Clip the boundary across mesh faces instead of stair-stepping along triangle edges.
 dg=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
 def layer(name,src,mat,keep,loft):
  ev=src.evaluated_get(dg);mesh=ev.data;matrix=ev.matrix_world;norm=matrix.to_3x3().inverted().transposed()
  loc=[matrix@a.co for a in mesh.vertices];no=[(norm@a.normal).normalized() for a in mesh.vertices];lay=mesh.uv_layers.active;out=[];weights=[];faces=[];uvs=[];cache={}
  groupnames={i:g.name for i,g in enumerate(src.vertex_groups)}
  sw=[{groupnames[g.group]:g.weight for g in v.groups if g.group in groupnames and groupnames[g.group] in rig.data.bones and g.weight>.0002} for v in mesh.vertices]
  def interp(a,b,t):return (a[0].lerp(b[0],t),a[1].lerp(b[1],t).normalized(),{n:(1-t)*a[2].get(n,0)+t*b[2].get(n,0) for n in a[2].keys()|b[2].keys()},a[3].lerp(b[3],t),0)
  planes=keep if isinstance(keep,list) else [keep];kval=[planes[0](p) for p in loc]
  for poly in mesh.polygons:
   srcids=list(poly.vertices)
   if max(kval[i] for i in srcids)<=0:continue
   ps=[(loc[i],no[i],sw[i],Vector(lay.data[li].uv) if lay else Vector((0,0)),kval[i]) for i,li in zip(srcids,poly.loop_indices)]
   for pi,plane in enumerate(planes):
    cut=[]
    for prev,cur in zip(ps[-1:]+ps[:-1],ps):
     a=plane(prev[0]) if pi else prev[4];b=plane(cur[0]) if pi else cur[4]
     if (a>0)!=(b>0):cut.append(interp(prev,cur,a/(a-b)))
     if b>0:cut.append(cur)
    ps=cut
    if len(cut)<3:break
   if len(cut)<3:continue
   ids=[];uv=[]
   for pos,n,ww,tx,_ in cut:
    if not ww:ww={'spine_03':1.}
    amount=loft(pos) if callable(loft) else loft;result=pos+n*amount
    ky=tuple(round(q,5) for q in result)
    if ky not in cache:cache[ky]=len(out);out.append(tuple(result));den=sum(ww.values()) or 1;weights.append([(n,w/den) for n,w in ww.items()])
    ids.append(cache[ky]);uv.append(tuple(tx))
   if len(set(ids))<len(ids):continue
   faces.append(ids);uvs.append(uv)
  obj=geo(name,out,faces,mat,weights,uvs)
  if obj is None:raise ValueError('empty service panel '+name)
 def torso(p,base):return p.z-(pel.z+base*scale)
 layer('Kit_trainee_Shirt',clothes,cotton,lambda p:torso(p,.045),.006*scale)
 layer('Kit_patrol_Jacket',clothes,broad,lambda p:torso(p,-.022),lambda p:scale*(.009+.004*max(0,min(1,(p.z-chest.z)/.2))))
 layer('Kit_elite_Shell',clothes,wax,lambda p:torso(p,-.089),lambda p:scale*(.017+.013*max(0,min(1,(p.z-chest.z)/.21))))
 # A physical storm yoke follows the shoulder contour and reaches farther down
 # behind the neck than at the chest; a separate arc of reflective seam follows it.
 def yoke(p,t):return p.z-(neck.z+scale*(-.125-.06*max(0,min(1,(p.y+.02)/.13))-.031*min(1,abs(p.x)/.25)+t))
 layer('Kit_patrol_Coach_yoke',clothes,panel,lambda p:yoke(p,.039),.021*scale)
 layer('Kit_elite_Storm_yoke',clothes,satin,lambda p:yoke(p,0),.035*scale)
 layer('Kit_elite_Yoke_seam',clothes,blue,lambda p:min(yoke(p,.004),-yoke(p,.010)),.037*scale)
 # Stiff stand collar with a tiny folded edge; it opens at the throat rather
 # than clipping into the mouth on a nod. Rank is recognisable in silhouette.
 def collar(tier,height,mat,fold):
  vv=[];ff=[];ww=[];N=32
  for row in range(4):
   for i in range(N+1):
    a=.39+(2*math.pi-.78)*i/N;front=(1+math.cos(a))*.5
    rx=(.083+.012*(1-row/3))*scale;ry=(.067+.010*(1-row/3))*scale
    x=neck.x+rx*math.sin(a);y=neck.y-ry*math.cos(a);z=neck.z+scale*(-.047+height*(row/3)*(1-.44*front))
    vv.append((x,y,z));ww.append([('neck_01',.18+.16*row/3),('spine_03',.82-.16*row/3)])
  for row in range(3):
   for i in range(N):
    j=row*(N+1)+i;ff.append((j,j+1,j+N+2,j+N+1))
  geo('Kit_'+tier+'_Collar',vv,ff,mat,ww)
  vv2=[(x*1.013,y,z+scale*.0009) for x,y,z in vv[-2*(N+1):]];ff2=[]
  for i in range(N):ff2.append((i,i+1,i+N+2,i+N+1))
  geo('Kit_'+tier+'_Collar_binding',vv2,ff2,fold,ww[-2*(N+1):])
 collar('patrol',.062,broad,cuff);collar('elite',.100,satin,blue)
 # Narrow cadet shoulder tabs/cuffs; later sets broaden the shoulder/wrist silhouette.
 for side,q in [(-1,'r'),(1,'l')]:
  up=joint('upperarm_'+q);el=joint('lowerarm_'+q);wr=joint('hand_'+q)
  arm=(wr-el).normalized();le=(wr-el).length
  def wrist(p,w,off=0):d=p-(wr-arm*off);return min(p.x*side-.20*scale,w-abs(d.dot(arm)),.091*scale-(d-arm*d.dot(arm)).length)
  for tier,w,off,th,mt in [('trainee',.009,.051,.009,cotton),('patrol',.014,.060,.019,blue),('elite',.030,.053,.025,cuff)]:
   layer('Kit_'+tier+'_Cuff_'+q,clothes,mt,lambda p,w=w,off=off:wrist(p,w*scale,off*scale),th*scale)
  # Elite fingerless gloves use the existing underlying skin and individually
  # inherited knuckle motion. They stop at proximal knuckles: contact pads stay bare.
  handstart=joint('hand_'+q);mid=joint('middle_01_'+q);vec=(mid-handstart).normalized();ln=(mid-handstart).length
  def glove(p):
   d=p-handstart;along=d.dot(vec);return min(along+.011*scale,ln+.014*scale-along,.062*scale-(d-vec*along).length,p.x*side-.21*scale)
  layer('Kit_elite_Glove_'+q,body,cuff,glove,.00145*scale)
  for tier,hues,numb in [('trainee',edge,1),('patrol',ivory,2),('elite',blue,3)]:
   bone='upperarm_'+q
   # Symmetric upper-arm cloth tabs rather than real service badges.
   for i in range(numb):
    acc('Kit_'+tier+'_Band_'+q+str(i),bone,(side*(.033+i*.004)*scale,-.026*scale,(-.031-i*.015)*scale),(.055*scale,.048*scale,.007*scale),hues,.002)
 # Pockets, plackets and their piping follow each body surface, including the
 # varying breast depth. Coordinate-based rigid badges previously disappeared
 # under the jacket and cannot be used as evidence of a change of rank.
 def patch(tier,name,mt,shape,off):
  layer('Kit_'+tier+'_'+name,clothes,mt,[lambda p:-p.y-.038*scale]+[lambda p,f=f:f(p.x/scale,(p.z-chest.z)/scale) for f in shape],off*scale)
 def rect(cx,cz,ww,hh):return [lambda x,z:ww/2-x+cx,lambda x,z:ww/2+x-cx,lambda x,z:hh/2-z+cz,lambda x,z:hh/2+z-cz]
 def diagonal(ax,az,bx,bz,width):
  dx,dz=bx-ax,bz-az;l=math.hypot(dx,dz);ux,uz=dx/l,dz/l
  return [lambda x,z:(x-ax)*ux+(z-az)*uz,lambda x,z:l-((x-ax)*ux+(z-az)*uz),lambda x,z:width/2-((x-ax)*uz-(z-az)*ux),lambda x,z:width/2+((x-ax)*uz-(z-az)*ux)]
 for sd in (-1,1):
  patch('trainee','Bellows_'+('left' if sd>0 else 'right'),panel,rect(sd*.091,.052,.086,.090),.013)
  patch('trainee','Pocket_lip_'+('left' if sd>0 else 'right'),cuff,rect(sd*.091,.090,.096,.014),.018)
  patch('patrol','Command_lapel_'+('left' if sd>0 else 'right'),panel,diagonal(sd*.128,.259,sd*.071,.099,.063),.029)
  patch('patrol','Reflective_piping_'+('left' if sd>0 else 'right'),ivory,diagonal(sd*.143,.223,sd*.087,.104,.012),.032)
  patch('elite','Raised_shoulder_'+('left' if sd>0 else 'right'),satin,diagonal(sd*.095,.276,sd*.198,.191,.064),.049)
  patch('elite','Amber_line_'+('left' if sd>0 else 'right'),amber,diagonal(sd*.111,.259,sd*.184,.207,.013),.052)
 patch('trainee','Flat_raised_patch',cuff,rect(-.084,.142,.094,.035),.015)
 patch('trainee','Raised_mark',edge,rect(-.084,.142,.055,.009),.018)
 patch('patrol','Passholder',cuff,rect(-.098,.110,.080,.111),.038)
 patch('patrol','Pass_window',ivory,rect(-.098,.116,.052,.043),.041)
 patch('elite','Crossbody_binding',cuff,diagonal(.111,.235,-.137,-.132,.033),.044)
 patch('elite','Crossbody_edge',blue,diagonal(.107,.230,-.142,-.137,.005),.047)
 for i in range(3):patch('elite','Triple_mark'+str(i),ivory,diagonal(-.128+i*.024,.156,-.113+i*.024,.170,.009),.047)
