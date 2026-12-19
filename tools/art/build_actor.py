"""Build one dressed, rigged, local-only character. Usage: see art/BUILD.md."""
from pathlib import Path
import math, os, sys, gzip
import bpy
import numpy as np
from mathutils import Vector
cache=Path(os.environ['PATROL_ART_CACHE']).resolve();out=Path(os.environ['PATROL_ART_OUTPUT']).resolve()
actor=sys.argv[sys.argv.index('--')+1];out.mkdir(parents=True,exist_ok=True)
table={
 'actor01': dict(gender=1.,height=.55,age=.39,muscle=.53,weight=.49,clothes='male_casualsuit01',hair='short01',brow='eyebrow001',eyes='brown',skin='young_caucasian_male',details={'asym/asym-nose-1-l':.34,'nose/nose-hump-incr':.33,'head/head-rectangular':.25,'chin/chin-bones-incr':.21}),
 'actor02': dict(gender=0.,height=.52,age=.40,muscle=.48,weight=.46,clothes='male_casualsuit01',hair='ponytail01',brow='eyebrow005',eyes='bluegreen',skin='young_caucasian_female',details={'head/head-oval':.35,'chin/chin-height-decr':.15,'nose/nose-point-up':.12,'eyebrows/eyebrows-angle-up':.14}),
 'actor03': dict(gender=1.,height=.57,age=.57,muscle=.54,weight=.57,clothes='male_worksuit01',hair='short02',brow='eyebrow011',eyes='brownlight',skin='middleage_caucasian_male',details={'head/head-round':.35,'nose/nose-flaring-incr':.22,'chin/chin-width-incr':.2}),
}
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cast_profiles import CAST
table.update(CAST)
info=table[actor];base=cache/'assets';prep=cache/'tex'
r=next(r for r in bpy.context.preferences.extensions.repos if r.module=='user_default')
Path(r.directory).mkdir(exist_ok=True,parents=True);link=Path(r.directory)/'mpfb'
if not link.exists():link.symlink_to(cache/'plugin/mpfb',target_is_directory=True)
bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
from bl_ext.user_default.mpfb.services.exportservice import ExportService as E
from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
from bl_ext.user_default.mpfb.services.locationservice import LocationService as L
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
target=Path(L.get_mpfb_data('targets'))
macro=T.get_default_macro_info_dict();macro.update({k:info[k] for k in ('gender','height','age','muscle','weight')});macro['race']=info.get('race',{'caucasian':.93,'asian':.05,'african':.02})
h=H.create_human(macro_detail_dict=macro);h.name=actor+'_face'
for shape,w in info['details'].items():
 p=target/(shape+'.target.gz')
 if p.exists():T.load_target(h,str(p),weight=w)
rig=H.add_builtin_rig(h,'game_engine');rig.name=actor+'_skeleton'
def texmat(obj,key,src,rough=.78,alpha=False):
    mat=bpy.data.materials.new(key);mat.use_nodes=True;nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=rough;bs.inputs['Specular IOR Level'].default_value=.28
    ni=nt.nodes.new('ShaderNodeTexImage'); png=prep/src
    if not png.exists():raise FileNotFoundError(png)
    hero=actor in ('actor01','actor02')
    skin=hero and key.endswith('_skin');eye=hero and key.endswith('_low-poly')
    if skin:png=prep/(actor+'-skin-albedo.jpg')
    if eye:png=prep/(actor+'-eyes.jpg')
    ni.image=bpy.data.images.load(str(png),check_existing=True)
    if skin:
        normal=nt.nodes.new('ShaderNodeTexImage');normal.image=bpy.data.images.load(str(prep/(actor+'-skin-normal.jpg')),check_existing=True);normal.image.colorspace_settings.name='Non-Color'
        nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.44;nt.links.new(normal.outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],bs.inputs['Normal'])
        rt=nt.nodes.new('ShaderNodeTexImage');rt.image=bpy.data.images.load(str(prep/(actor+'-skin-rough.jpg')),check_existing=True);rt.image.colorspace_settings.name='Non-Color';nt.links.new(rt.outputs['Color'],bs.inputs['Roughness'])

    nt.links.new(ni.outputs['Color'],bs.inputs['Base Color'])
    if alpha:
        nt.links.new(ni.outputs['Alpha'],bs.inputs['Alpha'])
        if hasattr(mat,'surface_render_method'):mat.surface_render_method='DITHERED'
    obj.data.materials.clear();obj.data.materials.append(mat)
def dress(group,name,kind,texture,rough=.8,alpha=False):
    path=base/group/name/(name+'.mhclo')
    if 'CC0' not in path.read_text(errors='replace')[:1800]:raise ValueError('core license missing '+str(path))
    o=H.add_mhclo_asset(str(path),h,asset_type=kind,material_type='NONE',subdiv_levels=0)
    o.name=actor+'_'+kind.lower() if kind!='Clothes' else actor+'_'+name
    texmat(o,actor+'_'+name,texture,rough,alpha)
    for p in o.data.polygons:p.use_smooth=True
    return o
skin_mh=base/'skins'/info['skin']/(info['skin']+'.mhmat')
assert 'CC0' in skin_mh.read_text(errors='replace')[:2000]
texmat(h,actor+'_skin',info['skin']+'.jpg',.74)
eyes=dress('eyes','low-poly','Eyes','eye_'+info['eyes']+'.jpg',.25)
if actor in ('actor01','actor02'):
    # Separate binocular gaze geometry. Each optical globe turns around its own
    # centre; using the head origin would make the iris slide out of its lid.
    from mathutils import Quaternion
    g=eyes.data;orig=[v.co.copy() for v in g.vertices];centre=sum((p.x for p in orig),0.)/len(orig)
    groups=[[i for i,p in enumerate(orig) if (p.x>=centre)==side] for side in (False,True)]
    eyes.shape_key_add(name='Basis')
    for key,axis,angle in [('lookLeft',(0,0,1),.20),('lookRight',(0,0,1),-.20),('lookDown',(1,0,0),.145),('lookUp',(1,0,0),-.115)]:
        sh=eyes.shape_key_add(name=key,from_mix=False);q=Quaternion(axis,angle)
        for group in groups:
            cloud=[orig[i] for i in group];c=Vector(tuple((max(p[d] for p in cloud)+min(p[d] for p in cloud))*.5 for d in range(3)))
            for i in group:sh.data[i].co=c+q@(orig[i]-c)
brow=dress('eyebrows',info['brow'],'Eyebrows',info['brow']+(('_slit.png') if actor=='actor02' else '.png'),.9,True)
hair=dress('hair',info['hair'],'Hair',info.get('hairtex',info['hair'])+'.png',.85,True)
teeth=dress('teeth','teeth_base','Teeth','teeth.jpg',.52)
clothes=dress('clothes',info['clothes'],'Clothes',info.get('coat',info['clothes'])+'.jpg',.88)
boots=dress('clothes','shoes03','Clothes','boots.jpg',.71)
# Freeze anatomical identity once. Preserve original topology IDs until masked skin is removed.
bpy.context.view_layer.update()
if h.data.shape_keys:
    baked=h.shape_key_add(name='Identity',from_mix=True)
    buf=np.zeros((len(h.data.vertices),3),dtype=np.float32);baked.data.foreach_get('co',buf.ravel())
    h.shape_key_clear();h.data.vertices.foreach_set('co',buf.ravel())
idx=h.data.attributes.new('source_vertex_id','INT','POINT');idx.data.foreach_set('value',np.arange(len(h.data.vertices),dtype=np.int32))
for obj in [h,*rig.children_recursive]:
 for mod in list(obj.modifiers):
    if mod.type=='SUBSURF':obj.modifiers.remove(mod)
E.bake_modifiers_remove_helpers(h,bake_masks=True,bake_subdiv=False,remove_helpers=True,also_proxy=False)
ids=[d.value for d in h.data.attributes['source_vertex_id'].data];ix={old:new for new,old in enumerate(ids)}
h.data.attributes.remove(h.data.attributes['source_vertex_id'])
for p in h.data.polygons:p.use_smooth=True
h.shape_key_add(name='Basis')
for dst,src in (('jawOpen','mouth-open'),('lipRound','mouth-pursing'),('blinkL','eye-left-closure'),('blinkR','eye-right-closure'),('brow','eyebrows-left-inner-up'))+( (('outerBrow','eyebrows-right-extern-up'),('lipPress','mouth-compression'),('corner','mouth-corner-puller')) if actor in ('actor01','actor02') else () ):
    key=h.shape_key_add(name=dst,from_mix=False)
    for ln in gzip.open(target/'expression/units/caucasian'/(src+'.target.gz'),'rt'):
        ls=ln.split()
        if len(ls)<4 or not ls[0].isdigit():continue
        old=int(ls[0])
        if old in ix:key.data[ix[old]].co+=Vector((float(ls[1]),-float(ls[3]),float(ls[2])))*.1
def kmat(name,color,rough=.8,metal=.0):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m
ink=kmat('Ballistic weave',(.026,.046,.069));binding=kmat('Edge tape',(.012,.019,.023),.88);steel=kmat('Brushed alloy',(.19,.235,.25),.35,.76);reflect=kmat('Reflective thread',(.53,.57,.55),.68);red=kmat('Enamel worn red',(.44,.033,.016),.48,.5);tan=kmat('Webbing',(.12,.115,.076),.91)
def acc(name,bone_name,delta,size,mat,bevel=.004,kind='box'):
    B=rig.data.bones[bone_name];wp=rig.matrix_world @ B.head_local+Vector(delta)
    if kind=='box':
        bpy.ops.mesh.primitive_cube_add(size=1,location=wp);o=bpy.context.object;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        if bevel:
            be=o.modifiers.new('Stitched radius','BEVEL');be.width=bevel;be.segments=2;bpy.ops.object.modifier_apply(modifier=be.name)
    elif kind=='ring':
        bpy.ops.mesh.primitive_torus_add(location=wp,rotation=(math.pi/2,0,0),major_radius=size[0],minor_radius=size[1],major_segments=24,minor_segments=6);o=bpy.context.object;o.scale=(.78,1.22,1);bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    o.name=name;o.data.materials.append(mat);world=o.matrix_world.copy();o.parent=rig;o.matrix_world=world
    bpy.context.view_layer.objects.active=o;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    vg=o.vertex_groups.new(name=bone_name);vg.add(list(range(len(o.data.vertices))),1.,'REPLACE');md=o.modifiers.new('Armature','ARMATURE');md.object=rig
    return o
bpy.context.view_layer.update()
print('JOINTS',[(n,tuple(round(c,3) for c in rig.matrix_world@rig.data.bones[n].head_local)) for n in ('pelvis','spine_03','head','neck_01','hand_l','foot_l')])
if actor in ('actor01','actor02') or info.get('duty'):
    for side in (-1,1):
        acc('Webbing_'+str(side),'spine_03',(.108*side,-.079,.054),(.038,.023,.228),ink,.008)
    acc('Radio_shell','spine_03',(.108,-.109,.089),(.059,.025,.079),binding,.007)
    acc('Radio_grille','spine_03',(.108,-.125,.094),(.043,.008,.031),steel,.001)
    for i in range(4):acc('Radio_slot'+str(i),'spine_03',(.108,-.130,.083+i*.008),(.036,.004,.002),binding,0)
    acc('Radio_antenna','spine_03',(.124,-.109,.155),(.005,.007,.063),binding,.002)
    acc('Patrol_tab','spine_03',(-.089,-.096,.046),(.076,.014,.026),binding,.003)
    acc('Patrol_piping','spine_03',(-.089,-.107,.046),(.051,.003,.004),reflect,0)
if actor=='actor01':
    acc('Watch_band','hand_l',(0,.003,.016),(.061,.046,.017),tan,.005)
    acc('Watch_face','hand_l',(.029,-.004,.017),(.007,.032,.029),steel,.004)
elif actor=='actor02':
    acc('Red_carabiner','spine_03',(-.11,-.115,-.024),(.019,.003,0),red,kind='ring')
# Adult co-workers have a working badge/lanyard rather than patrol carrier or real insignia.
if actor=='actor04':
    acc('Service_ID','spine_03',(-.075,-.12,.10),(.061,.012,.082),reflect,.004)
    acc('Woven_harness','spine_03',(-.072,-.113,.17),(.018,.012,.083),tan,.002)
# Fold the original fitted tail up to the nape, then model the visible coil.
# This is actual head-bound geometry, not an alpha card pasted onto the screen.
if actor=='actor02':
 head=rig.matrix_world @ rig.data.bones['head'].head_local
 z0=head.z+.013
 for vert in hair.data.vertices:
  local=vert.co.copy();wp=hair.matrix_world@local
  if wp.z<z0 and wp.y>.026 and abs(wp.x)<.051:
   t=max(0,min(1,(z0-wp.z)/.212))
   wp.x=wp.x*(1-.46*t)+.020*math.sin(2.4*math.pi*t)
   wp.y=.057+(wp.y-.057)*(.98-.54*t)+.019*math.sin(math.pi*t)
   wp.z=z0-.053*math.sin(math.pi*t)+.009*t
   vert.co=hair.matrix_world.inverted()@wp
 shade=kmat('Braided ash blond',(.052,.031,.021),.80)
 verts=[];faces=[];rows=12;cols=36
 for j in range(rows+1):
  lat=-math.pi/2+math.pi*j/rows
  for i in range(cols):
   lon=2*math.pi*i/cols;ridge=1+.062*math.sin(6*lon+3.3*lat)+.019*math.cos(10*lon-2.7*lat)
   verts.append((.054*math.cos(lat)*math.cos(lon)*ridge,.085+.039*math.cos(lat)*math.sin(lon)*ridge,head.z-.005+.048*math.sin(lat)*ridge))
 for j in range(rows):
  for i in range(cols):
   k=j*cols+i;l=j*cols+(i+1)%cols;faces.append((k,l,l+cols,k+cols))
 me=bpy.data.meshes.new('Twisted low knot');me.from_pydata(verts,[],faces);me.update();co=bpy.data.objects.new('Nape_coil',me);bpy.context.collection.objects.link(co);me.materials.append(shade)
 for f in me.polygons:f.use_smooth=True
 co.parent=rig;vg=co.vertex_groups.new(name='head');vg.add(list(range(len(me.vertices))),1,'REPLACE');md=co.modifiers.new('Head bind','ARMATURE');md.object=rig

def fitted_front(name,side,shade):
 # Build the panel against the actor's actual rest garment, indexed by physical
 # horizontal/height coordinates, rather than a floating rectangular chest box.
 bpy.context.view_layer.update();source=clothes.evaluated_get(bpy.context.evaluated_depsgraph_get());cv=np.array([tuple(source.matrix_world@v.co) for v in source.data.vertices])
 basez=(rig.matrix_world @ rig.data.bones['spine_03'].head_local).z;neckz=(rig.matrix_world @ rig.data.bones['neck_01'].head_local).z
 span=neckz-basez; cv=cv[(np.abs(cv[:,0])<span*.91)&(cv[:,2]>basez-.02)&(cv[:,2]<neckz+.06)]
 if len(cv)<20:return
 front=cv[cv[:,1]<0];front=front if len(front)>16 else cv
 uv=[];vv=[];ff=[];nx=7;ny=8
 for j in range(ny):
  t=j/(ny-1);z=basez+.016+(span*.98)*t;edge=(.48+.071*math.sin(math.pi*t)-.24*max(0,(t-.78)/.22))*span
  for i in range(nx):
   u=i/(nx-1);x=side*((.045+.08*t*t)*span+u*edge)
   zz=z-.050*max(0,(t-.7)/.3)*(1-u)**1.4-.035*u**3*t**2
   dst=(front[:,0]-x)**2+(front[:,2]-zz)**2
   nearest=front[np.argpartition(dst,min(6,len(dst)-1))[:7]];y=float(np.sort(nearest[:,1])[:3].mean())-.016-.0015*math.sin(u*math.pi)
   vv.append((x,y,zz));uv.append((u,t))
 for j in range(ny-1):
  for i in range(nx-1):
   a=j*nx+i;ff.append((a,a+1,a+1+nx,a+nx) if side>0 else (a+nx,a+1+nx,a+1,a))
 me=bpy.data.meshes.new(name);me.from_pydata(vv,[],ff);me.update();obj=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(obj)
 me.materials.append(shade);layer=me.uv_layers.new(name='Panel weave')
 for poly in me.polygons:
  poly.use_smooth=True
  for loop in poly.loop_indices:layer.data[loop].uv=uv[me.loops[loop].vertex_index]
 obj.parent=rig;vg=obj.vertex_groups.new(name='spine_03');vg.add(list(range(len(vv))),1.,'REPLACE');md=obj.modifiers.new('Vest binding','ARMATURE');md.object=rig
if actor in ('actor01','actor02') or info.get('duty'):
    vest=kmat('Municipal vest | worn navy',(.055,.078,.084),.91)
    nt=vest.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(prep/'vest-weave.jpg'),check_existing=True);nt.links.new(tex.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    fitted_front('Carrier_left',1,vest);fitted_front('Carrier_right',-1,vest)
if actor in ('actor01','actor02'):
 from uniforms import make
 make(rig,clothes,h,actor,kmat,acc,prep)
bpy.ops.object.select_all(action='DESELECT')
for ob in [rig,*rig.children_recursive]:ob.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(out/(actor+'.glb')),export_format='GLB',use_selection=True,
    export_extras=False,export_animations=False,export_morph=True,export_morph_normal=False,
    export_lights=False,export_cameras=False,export_image_format='AUTO',export_yup=True)
print('OUTPUT',actor,(out/(actor+'.glb')).stat().st_size)
