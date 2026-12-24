/* Original, fictitious studio scenery for the optional twelve-second film.
 * These are visual objects and theatrical illumination only. No projectiles,
 * device functions, hits, aiming, interaction, real-world site or audio.
 * Pure scene-time animation makes pause and seek deterministic. */
const clamp=x=>Math.min(1,Math.max(0,x));
function rng(seed){return ()=>{seed=(Math.imul(seed,1664525)+1013904223)|0;return (seed>>>0)/4294967296;};}
function envelope(dt,up,down){return dt<0||dt>up+down?0:dt<up?Math.sin(1.57079632679*dt/up):Math.pow(1-(dt-up)/down,2);}

export function createEnvironment(T,scene){
  const stage=new T.Group();stage.name='anonymous_studio_hall';scene.add(stage);
  scene.background=new T.Color(0x22282d);scene.fog=new T.Fog(0x252d34,12,35);
  const mat=(color,roughness=.85,metalness=0,more={})=>new T.MeshStandardMaterial({color,roughness,metalness,...more});
  const concrete=mat(0x747979,.94),darkConcrete=mat(0x505c60,.92),beam=mat(0x343f43,.73,.38),rim=mat(0x5c686b,.7,.42);
  const zinc=mat(0x6a7579,.51,.5),rust=mat(0x67564a,.78,.26),wood=mat(0x796f5a,.92),liner=mat(0x4a524e,.87),neutral=mat(0x777e78,.83);
  const floorDry=mat(0x909696,.84),floorSeam=mat(0x384548,.97),floorWet=mat(0x404c53,.27,.11,{transparent:true,opacity:.57,depthWrite:false}),
        black=mat(0x1d282c,.82),rubber=mat(0x282e2d,.98),paint=mat(0x8a8167,.83),glass=mat(0x334049,.39,.2);
  const lamp=mat(0xe4c7a2,.36,.04,{emissive:0xffe6c6,emissiveIntensity:1.75}),window=mat(0x8aa8c2,.57,.06,{emissive:0x567c9a,emissiveIntensity:.42});
  const make=(g,m,x,y,z,name)=>{const a=new T.Mesh(g,m);a.name=name||'';a.position.set(x,y,z);a.receiveShadow=true;stage.add(a);return a;};
  const boxGeo=new T.BoxGeometry(1,1,1);
  const box=(x,y,z,w,h,d,m,name='scenery')=>{let a=make(boxGeo,m,x,y,z,name);a.scale.set(w,h,d);a.castShadow=true;return a;};
  function pipe(a,b,r,m,name='conduit'){
    const begin=new T.Vector3(...a),end=new T.Vector3(...b),dir=end.clone().sub(begin),mesh=make(new T.CylinderGeometry(r,r,dir.length(),12,1),m,...begin.clone().add(end).multiplyScalar(.5).toArray(),name);
    mesh.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),dir.normalize());mesh.castShadow=true;return mesh;
  }
  // Slab at exactly the actor foot plane: irregular aggregate colours and
  // discrete construction joints, no overlay in front of the actors.
  const random=rng(6211),ground=new T.PlaneGeometry(15.6,23.6,64,92);ground.rotateX(-Math.PI/2);
  const pos=ground.getAttribute('position'),cols=[];
  for(let i=0;i<pos.count;i++){
    const x=pos.getX(i),z=pos.getZ(i),noise=.065*(random()-.5)+.028*Math.sin(x*3.1+z*.44)+.019*Math.cos(z*4.5-x*.7);
    const c=new T.Color().setRGB(.53+noise,.56+noise,.58+noise);cols.push(c.r,c.g,c.b);
  }
  ground.setAttribute('color',new T.Float32BufferAttribute(cols,3));make(ground,mat(0xd0d1d1,.84,.025,{vertexColors:true}),0,0,0,'studio_floor');
  for(let x=-6;x<=6;x+=3)box(x,.002,0,.012,.003,23.6,floorSeam,'floor_joint').castShadow=false;
  for(let z=-9;z<=9;z+=3)box(0,.002,z,15.6,.003,.012,floorSeam,'floor_joint').castShadow=false;
  // Shallow glossy patches at the sides, layered softly with the dry slab.
  for(let k=0;k<12;k++){
    const side=k%2?-1:1,shape=new T.Shape(),cx=side*(4.4+random()*2.9),cz=(random()-.5)*18,r=.30+random()*.72;
    for(let i=0;i<=28;i++){
      const a=i/28*2*Math.PI,rr=r*(1+.12*Math.sin(a*5+k)+.08*Math.sin(a*9.1));const u=Math.cos(a)*rr,v=Math.sin(a)*rr*.68;
      i===0?shape.moveTo(u,v):shape.lineTo(u,v);
    }
    const o=make(new T.ShapeGeometry(shape),floorWet,cx,.006,cz,'damp_surface');o.rotation.x=-Math.PI/2;o.castShadow=false;
  }
  // Central aisle remains entirely clear: walls x±7.8, z±11.8; all large
  // scenery stays beyond x±5.8 or z±9.5. Both sides have real depth.
  for(const s of [-1,1]){
    box(s*7.83,2.9,0,.24,5.8,23.6,concrete,'side_shell');
    box(s*7.65,.45,0,.16,.9,23.6,darkConcrete,'raised_plinth');
    box(s*7.52,.94,0,.13,.075,23.6,rim,'rub_strip');
    for(let j=-10;j<=10;j+=4){
      box(s*7.47,2.84,j,.42,5.55,.37,beam,'steel_upright');
      box(s*7.21,2.84,j,.09,5.52,.48,rim,'steel_flange');
      box(s*7.34,.14,j,.73,.24,.70,zinc,'column_base');
      for(const q of [-1,1])box(s*7.17,.29,j+q*.17,.08,.046,.09,rust,'base_fastener');
    }
    for(let j=-8;j<=8;j+=4){
      // Raised sill, panes, perimeter liner and a genuinely recessed dark bed.
      box(s*7.63,3.98,j,.06,1.48,3.1,black,'clerestory_recess');
      for(let k=-1;k<=1;k++)box(s*7.575,3.98,j+k*.94,.028,1.29,.89,window,'clerestory_panel');
      for(const yy of [3.25,4.71])box(s*7.46,yy,j,.18,.11,3.28,zinc,'window_lintel');
      for(const zz of [-1.57,-.48,.48,1.57])box(s*7.47,3.98,j+zz,.16,1.49,.085,rim,'window_mullion');
      box(s*7.36,3.19,j,.36,.08,3.29,beam,'window_sill');
      box(s*7.64,1.73,j,.12,1.15,3.32,neutral,'wall_panel');
      for(const yy of [1.12,2.33])box(s*7.56,yy,j,.11,.045,3.37,liner,'panel_edge');
    }
    pipe([s*7.26,3.04,-10.9],[s*7.26,3.04,10.9],.055,zinc,'horizontal_service_pipe');
    pipe([s*7.22,2.83,-10.9],[s*7.22,2.83,10.9],.036,rust,'secondary_conduit');
    for(let k=-9;k<=9;k+=3){box(s*7.27,3.04,k,.15,.13,.075,beam,'pipe_bracket');box(s*7.24,2.83,k,.11,.10,.06,rim,'pipe_bracket');}
    for(const z of [-8,8]){
      pipe([s*7.20,3.04,z],[s*7.20,.34,z],.05,zinc,'downpipe');
      box(s*7.12,1.61,z+.40,.20,.49,.39,beam,'unlabelled_switch_box');
      box(s*6.99,1.61,z+.40,.047,.39,.31,zinc,'switch_face');
      for(let i=0;i<3;i++)box(s*6.955,1.49+i*.10,z+.40,.02,.04,.13,rubber,'small_inset');
    }
  }
  // Anonymous roller loading portals and deep structural panels on either
  // end. Camera angles can be mirrored without exposing unfinished voids.
  for(const s of [-1,1]){
    box(0,2.9,s*11.83,15.6,5.8,.26,concrete,'end_wall');
    box(0,2.06,s*11.62,8.0,4.03,.22,black,'loading_recess');
    box(0,2.1,s*11.47,7.40,3.77,.14,liner,'closed_anon_portal');
    for(let i=0;i<29;i++){
      let y=.32+i*.127;box(0,y,s*11.36,7.36,.017,.05,i%5===0?zinc:rim,'roller_section');
    }
    box(0,4.05,s*11.28,7.97,.28,.35,beam,'portal_header');
    for(const x of [-3.88,3.88]){box(x,2.03,s*11.3,.24,4.08,.32,zinc,'portal_jamb');box(x,1.95,s*11.12,.08,3.81,.20,rim,'track_guard');}
    for(const x of [-6.25,6.25]){
      box(x,2.17,s*11.60,1.74,2.43,.17,black,'side_access_recess');
      box(x,2.16,s*11.35,1.62,2.34,.21,liner,'closed_door');
      box(x,2.58,s*11.20,1.20,.67,.06,glass,'opaque_observation_panel');
      box(x+.44,1.88,s*11.16,.19,.055,.09,zinc,'door_handle');
      for(const x2 of [-.85,.85])box(x+x2,2.16,s*11.12,.105,2.50,.27,beam,'door_frame');
      box(x,3.46,s*11.10,1.85,.12,.33,beam,'door_frame');
      pipe([x-.74,.14,s*10.88],[x-.74,1.00,s*10.88],.067,paint,'fixed_bumper');
      pipe([x+.74,.14,s*10.88],[x+.74,1.00,s*10.88],.067,paint,'fixed_bumper');
    }
    box(0,5.15,s*11.62,12.5,.18,.4,rim,'end_crossbeam');
    for(let x=-5.4;x<=5.4;x+=1.8){box(x,4.75,s*11.58,1.58,.65,.08,glass,'upper_recess');box(x,4.75,s*11.53,1.42,.51,.04,window,'upper_pane');}
  }
  // Roof at a useful interior scale. Ribs and paired practical fixtures cast
  // soft pools of warm light, cool daylight comes from each side.
  box(0,5.66,0,15.6,.26,23.6,beam,'ceiling_deck');
  for(let z=-10;z<=10;z+=4){
    box(0,5.19,z,15.32,.37,.28,beam,'cross_girder');box(0,5.04,z,15.32,.09,.46,zinc,'beam_flange');
    for(const x of [-5.0,5.0]){pipe([x,5.13,z],[x*.75,4.67,z],.065,rim,'roof_brace');}
    for(const x of [-3.4,3.4]){
      pipe([x,5.0,z],[x,4.63,z],.036,zinc,'fixture_drop');
      box(x,4.58,z,1.51,.18,.70,beam,'light_housing');box(x,4.48,z,1.35,.055,.55,lamp,'diffused_light');
      box(x,4.46,z,1.37,.024,.035,rim,'fixture_edge');
    }
  }
  pipe([-4.9,4.90,-10.8],[-4.9,4.9,10.8],.12,beam,'overhead_duct');pipe([4.9,4.90,-10.8],[4.9,4.9,10.8],.105,zinc,'overhead_duct');
  // Scenery in the margins only. Simple open shelving, individual slatted
  // shipping cases, board edges and caster details rather than blank cubes.
  function crate(x,y,z,w,h,d){
    box(x,y+h/2,z,w,h,d,wood,'case_body');
    for(const dx of [-1,1]){box(x+dx*(w*.5-.025),y+h/2,z,.05,h+.022,d+.045,liner,'case_corner');for(const dz of [-1,1])box(x+dx*(w*.5-.026),y+h/2,z+dz*d*.5,.087,h+.04,.07,rim,'case_corner');}
    for(const dz of [-1,1])for(let n=1;n<4;n++)box(x,y+h*n/4,z+dz*(d*.5+.008),w,.022,.035,liner,'case_slats');
  }
  for(const s of [-1,1])for(const z of [-7.3,1.9,7.4]){
    const x=s*6.65;for(const zz of [-1,1])for(const xx of [-1,1])box(x+xx*.50,1.13,z+zz*.91,.105,2.26,.105,beam,'shelf_post');
    for(const yy of [.27,1.17,2.10]){box(x,yy,z,1.11,.095,1.98,zinc,'shelf_deck');for(const zz of [-.91,.91])box(x,yy-.095,z+zz,1.1,.10,.12,rim,'shelf_lip');}
    crate(x,.34,z-.5,.82,.59,.78);crate(x,.34,z+.49,.76,.48,.78);crate(x,1.24,z+.4,.80,.69,.74);
    box(x,1.39,z-.47,.62,.31,.74,rust,'covered_storage');
  }
  for(const s of [-1,1])for(const x of [-4.6,4.6]){crate(x,.11,s*10.45,.84,.61,.73);crate(x,.74,s*10.45,.72,.47,.65);box(x,.055,s*10.45,.96,.095,.85,wood,'pallet');}
  // Restrained floating dust, in the deep hall rather than over faces.
  const dustPos=[];for(let i=0;i<180;i++)dustPos.push((random()-.5)*14,2.7+random()*2.0,(random()-.5)*22);
  const dg=new T.BufferGeometry();dg.setAttribute('position',new T.Float32BufferAttribute(dustPos,3));const dp=new T.Points(dg,new T.PointsMaterial({color:0xb8c3c4,size:.025,transparent:true,opacity:.16,depthWrite:false}));dp.name='distant_dust';stage.add(dp);
  const fill=new T.HemisphereLight(0xbcd8eb,0x64594e,1.45);scene.add(fill);
  const cool=new T.DirectionalLight(0xc0d9eb,1.45);cool.position.set(-5.3,5.3,-4);scene.add(cool);
  const warm=new T.DirectionalLight(0xe8c5a5,0.65);warm.position.set(6.6,5.1,4.3);scene.add(warm);
  for(const [x,z] of [[-3.4,-3],[3.4,3]]){const p=new T.PointLight(0xffdfb8,15,12,2);p.position.set(x,4.35,z);scene.add(p);}
  return stage;
}

export function createEffects(T,scene){
  const root=new T.Group();root.name='abstract_cinematic_light_and_dust';scene.add(root);
  const bursts=[];const random=rng(2789);
  // Four local stage-light beats, spaced widely apart, at the announced
  // authored film timestamps. No projectiles or direction of fire exist.
  for(const [i,time,x,z] of [[0,2.1,-1.69,.34],[1,3.8,1.69,-.34],[2,5.5,-1.78,-.31],[3,7.2,1.78,.31]]){
    const group=new T.Group();group.position.set(x,1.43,z);group.name='theatrical_light_'+i;root.add(group);
    const innerMat=new T.MeshBasicMaterial({color:0xffdfaa,transparent:true,opacity:0,depthWrite:false,blending:T.AdditiveBlending});
    const outerMat=new T.MeshBasicMaterial({color:0xc2a076,transparent:true,opacity:0,depthWrite:false,blending:T.AdditiveBlending});
    // Soft, multi-plane geometric glow. Detached from any held prop: a
    // stylized cinematic glint in the environment, not a weapon animation; optional anchoring only locates a decorative theatrical cue.
    const star=(radius,material)=>{const shape=new T.Shape();for(let j=0;j<=16;j++){const v=j/16*Math.PI*2,len=radius*(j%2?.28:(j%4===0?1:.72));const xx=Math.cos(v)*len,yy=Math.sin(v)*len;j===0?shape.moveTo(xx,yy):shape.lineTo(xx,yy);}const hub=new T.Group();for(let j=0;j<3;j++){const q=new T.Mesh(new T.ShapeGeometry(shape),material);q.rotation.set(j===2?Math.PI/2:0,j===1?Math.PI/2:0,0);hub.add(q);}return hub;};innerMat.side=T.DoubleSide;outerMat.side=T.DoubleSide;const a=star(.12,innerMat);group.add(a);const b=star(.27,outerMat);group.add(b);
    const light=new T.PointLight(0xffd5a5,0,3.6,2);group.add(light);
    const flecks=[];
    for(let j=0;j<12;j++){
      const material=new T.MeshBasicMaterial({color:j%3===0?0xc6b7a5:0x989d9a,transparent:true,opacity:0,depthWrite:false});
      const node=new T.Mesh(new T.IcosahedronGeometry(.024+random()*.020,0),material);root.add(node);
      // Small undirected local movement, diffusing in place then fading.
      const angle=random()*2*Math.PI,rad=.08+random()*.16;
      flecks.push({node,material,a:angle,r:rad,h:(random()-.5)*.24,dr:.16+random()*.25,dy:.12+random()*.22});
    }
    bursts.push({group,light,a,b,innerMat,outerMat,time,x,z,flecks,owner:i%2?'b':'a'});
  }
  const state={root,bursts};updateEffects(state,0);return state;
}

export function updateEffects(effects,t,actors){
  let time=Math.max(0,Math.min(12,Number.isFinite(t)?t:0));
  for(const burst of effects.bursts){
    const dt=time-burst.time+.045,peak=envelope(dt,.045,.18);const anchor=actors?.[burst.owner]?.prop;if(anchor?.isObject3D){anchor.getWorldPosition(burst.group.position);}else burst.group.position.set(burst.x,1.43,burst.z);
    burst.group.visible=peak>0.0001;burst.light.intensity=9.0*peak;
    burst.a.scale.setScalar(.78+.36*peak);burst.b.scale.setScalar(.75+.42*peak);
    burst.innerMat.opacity=.70*peak;burst.outerMat.opacity=.15*peak;
    const fdt=Math.max(0,time-burst.time),fade=fdt<=.95&&time>=burst.time?Math.pow(1-fdt/.95,1.8):0;
    for(const f of burst.flecks){f.node.visible=fade>0.0001;f.material.opacity=.32*fade;const spread=f.r+f.dr*clamp(fdt/.95);f.node.position.set(burst.group.position.x+Math.cos(f.a)*spread,burst.group.position.y+f.h+f.dy*Math.sin(Math.PI*clamp(fdt/.95)),burst.group.position.z+Math.sin(f.a)*spread);f.node.scale.setScalar(.72+.75*clamp(fdt/.95));}
  }
}
