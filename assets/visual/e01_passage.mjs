// Scene-local finish of a real 68 mm office leaf and the old station's mineral floor.
// Original procedural material fields; no external textures, text, tokens or second doorway.
export function makeServicePassage(T,stage,door) {
 const timber=new T.Group(), jamb=new T.Group();timber.name='b_passage_leaf';jamb.name='b_passage_reveal';door.add(timber);stage.add(jamb);
 const originals=[],floor=[],owned=[],remember=x=>(owned.push(x),x),v=(x,y,z)=>new T.Vector3(x,y,z);
 door.traverse(o=>{if(o.isMesh&&['veneer','glass'].includes(o.material?.name))originals.push([o,o.visible]);});
 if(originals.length!==2)throw Error('Missing authored wood and wired-light aperture');
 const n=384, hash=(x,y,z)=>{let b=Math.imul(x|0,0x1bd919ef)^Math.imul(y|0,0x2def8d49)^z;b=Math.imul(b^b>>>15,0x51d7348d);return ((b^b>>>13)>>>0)/4294967296;};
 let seed=12761077;const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)|0)>>>0)/4294967296;
 const tex=(pixels,srgb)=>{const t=remember(new T.DataTexture(pixels,n,n,T.RGBAFormat));t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=4;if(srgb)t.colorSpace=T.SRGBColorSpace;t.needsUpdate=true;return t;};
 const mineral=new Uint8Array(n*n*4),relief=new Uint8Array(n*n*4);
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  const i=(y*n+x)*4, grain=hash(x,y,99);
  const bed=174+7*Math.sin(6.283185*x/n)*Math.cos(6.283185*y/n)+13*(grain-.5);
  mineral.set([bed+2,bed+1,bed-4,255],i);relief.set([139+6*grain,174+12*grain,181,255],i);
 }
 // Embedded limestone, quartz, slate and occasional pale quartz veins, irregular convex shapes.
 const colours=[[208,206,191],[183,181,168],[131,128,116],[99,104,101],[221,219,207],[161,171,167]];
 for(let k=0;k<7900;k++){
  const cx=rand()*n,cy=rand()*n,r=.45+Math.pow(rand(),3)*2.65,ang=rand()*6.283,co=Math.cos(ang),si=Math.sin(ang),s=.35+rand()*.63,c=colours[Math.floor(rand()*colours.length)],int=rand()*.25+.56,skew=(rand()-.5)*.8;
  for(let yy=Math.floor(cy-r-1);yy<=Math.ceil(cy+r+1);yy++)for(let xx=Math.floor(cx-r-1);xx<=Math.ceil(cx+r+1);xx++){
   const dx=(xx-cx)*co+(yy-cy)*si,dy=(yy-cy)*co-(xx-cx)*si;
   const d=(Math.abs(dx+.28*dy)+.75*Math.abs(dy-skew*dx)/s)/r;if(d>=1)continue;
   const i=(((yy+n)%n)*n+(xx+n)%n)*4,a=Math.min(1,(1-d)*2.9)*int;
   for(let q=0;q<3;q++)mineral[i+q]+=(c[q]-mineral[i+q])*a;
   relief[i]=143-23*a;relief[i+1]=170-55*a;
  }
 }
 const floorMap=tex(mineral,true),floorProfile=tex(relief,false);
 const mat=(p)=>remember(new T.MeshStandardMaterial(p));
 const oak=originals.find(([o])=>o.material.name==='veneer')[0].material; // preserve the original CC0 veneer colour, normal and roughness maps
 const edge=mat({color:0x493f32,roughness:.55}),grease=mat({color:0x292c2a,roughness:.72}),satin=mat({color:0xaaa593,metalness:.66,roughness:.47}),enamel=mat({color:0xa8a7a0,roughness:.51,metalness:.13});
 const glass=remember(new T.MeshPhysicalMaterial({color:0xa6c0be,transparent:true,opacity:.22,roughness:.27,metalness:.06,clearcoat:.4,clearcoatRoughness:.23,depthWrite:false,side:T.DoubleSide}));
 const floorM=[0xaab8ad,0xc0c6b1].map(color=>mat({color,map:floorMap,bumpMap:floorProfile,bumpScale:.0011,roughnessMap:floorProfile,roughness:.95,metalness:.02}));
 function projectedUV(g,horizontal=false) {const p=g.attributes.position,q=g.attributes.normal,u=g.attributes.uv;for(let i=0;i<p.count;i++){
    const x=p.getX(i),y=p.getY(i),z=p.getZ(i),nx=Math.abs(q.getX(i)),ny=Math.abs(q.getY(i));const a=ny>.7?x:nx>.7?z:x,b=ny>.7?z:y;
    u.setXY(i,horizontal?b/.45:a/.64,horizontal?a/.72:b/.83);}u.needsUpdate=true;return g;}
 for(const [idx,name] of ['set_tile','set_tilelight'].entries()){
  const m=stage.getObjectByName(name);if(!m?.isMesh)continue;
  const g=remember(m.geometry.clone()),u=g.attributes.uv,p=g.attributes.position;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)/.74,p.getZ(i)/.74);u.needsUpdate=true;
  floor.push({m,g,prevG:m.geometry,prevM:m.material,mat:floorM[idx]});
 }
 // Extrude rounded millwork sections in local real metres (not painted shadow borders).
 function rail(parent,name,x,y,z,w,h,depth,m,bev=.004,horiz=false) {
  const b=Math.min(bev,w*.18,h*.18,depth*.29),S=new T.Shape();S.moveTo(-w/2+b,-h/2+b);S.lineTo(w/2-b,-h/2+b);S.lineTo(w/2-b,h/2-b);S.lineTo(-w/2+b,h/2-b);S.closePath();
  const g=remember(new T.ExtrudeGeometry(S,{depth:depth-2*b,bevelEnabled:b>0,bevelSize:b,bevelThickness:b,bevelSegments:2,steps:1,curveSegments:2}));g.translate(0,0,-depth/2+b);projectedUV(g,horiz);
  if(m===oak){const pp=g.attributes.position,nn=g.attributes.normal,uu=g.attributes.uv;for(let i=0;i<pp.count;i++){
   const X=pp.getX(i)+x,Y=pp.getY(i)+y,Z=pp.getZ(i)+z;const a=Math.abs(nn.getX(i))>.7?Z:X,b=Math.abs(nn.getY(i))>.7?Z:Y;
   uu.setXY(i,2.237+a/1.35,1-b/1.35);}uu.needsUpdate=true;}
  const o=new T.Mesh(g,m);o.name='b_'+name;o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;parent.add(o);return o;
 }
 // Original stock was one solid cuboid under the opaque imitation window. Four rails open the actual cut-out.
 rail(timber,'lower_rail',-.61,.615,0,1.22,1.23,.068,oak,.004,true);
 rail(timber,'upper_rail',-.61,2.01,0,1.22,.28,.068,oak,.004,true);
 rail(timber,'lock_stile',-1.11,1.55,0,.22,.64,.068,oak);
 rail(timber,'hinge_stile',-.11,1.55,0,.22,.64,.068,oak);
 const pane=rail(timber,'wired_glass',-.61,1.55,0,.778,.639,.006,glass,.001);pane.castShadow=false;pane.renderOrder=2;
 // Both sides are weather-sealed. There is a genuine 27 mm reveal behind each lip.
 for(const side of [-1,1]){
  const z=side*.035;
  for(const [x,y,w,h,hor] of [[-.61,1.23,.833,.039,true],[-.61,1.87,.833,.039,true],[-1.001,1.55,.040,.611,false],[-.219,1.55,.040,.611,false]])
   rail(timber,'glazing_bead',x,y,z,w,h,.017,oak,.003,hor);
  for(const [x,y,w,h] of [[-.61,1.25,.737,.009],[-.61,1.85,.737,.009],[-.978,1.55,.008,.599],[-.242,1.55,.008,.599]])
   rail(timber,'glazing_gasket',x,y,side*.018,w,h,.032,grease,.001);
 }
 // Diagonal wired glass built into the middle of the pane. Clip each line to the opening, not a UV decal.
 const wire=[];for(const sign of [-1,1])for(let q=-1.05;q<=1.05;q+=.055){
  const pts=[];for(const x of [-.375,.375]){const y=sign*x+q;if(Math.abs(y)<=.30000001)pts.push([x,y]);}
  for(const y of [-.3,.3]){const x=(y-q)/sign;if(Math.abs(x)<.37499999)pts.push([x,y]);}
  if(pts.length===2)for(const [x,y] of pts)wire.push(x-.61,y+1.55,.0007);
 }
 const wg=remember(new T.BufferGeometry());wg.setAttribute('position',new T.Float32BufferAttribute(wire,3));
 const wm=remember(new T.LineBasicMaterial({color:0x535f5b,opacity:.40,transparent:true,depthWrite:false}));const gl=new T.LineSegments(wg,wm);gl.name='b_embedded_wire';gl.renderOrder=3;timber.add(gl);
 // The actual masonry opening runs x=1.80..3.02, z=-3.67. Outside its clear width: stepped front casing,
 // deep stop returns, metal foot guards, separate mitred cap and a lightly burnished threshold.
 for(const [x,side] of [[1.762,-1],[3.059,1]]){
  rail(jamb,'architrave',x,1.095,-3.629,.078,2.19,.049,enamel,.006);
  rail(jamb,'rebate',x-side*.030,1.081,-3.682,.023,2.162,.172,edge,.003);
  rail(jamb,'heel',x,.154,-3.600,.079,.295,.019,satin,.003);
 }
 rail(jamb,'head_casing',2.410,2.185,-3.629,1.374,.080,.049,enamel,.006,true);
 rail(jamb,'head_return',2.410,2.158,-3.686,1.213,.026,.174,edge,.002,true);
 rail(jamb,'threshold',2.410,.020,-3.688,1.198,.011,.153,satin,.001,true);
 // Convert precisely the 19 disconnected boxes under the window, not the other consolidated cream work.
 // Metres from shipped set01: fin centres (-3.04 + .127 i, .64, -3.37), y=.21..1.07.
 const heater=new T.Group();heater.name='b_cast_radiator';jamb.add(heater);
 const cream=stage.getObjectByName('set_cream'),cg=cream.geometry,src=cg.index,cp=cg.attributes.position,kept=[];
 const inFin=(i)=>cp.getX(i)>=-3.0841&&cp.getX(i)<=-.7099&&cp.getY(i)>=.2099&&cp.getY(i)<=1.0701&&cp.getZ(i)>=-3.4551&&cp.getZ(i)<=-3.2849;
 for(let i=0;i<src.count;i+=3){const a=src.getX(i),b=src.getX(i+1),c=src.getX(i+2);if(!(inFin(a)&&inFin(b)&&inFin(c)))kept.push(a,b,c);}
 if(kept.length===src.count)throw Error('Missing original radiator fins');
 const trimmed=remember(cg.clone());trimmed.setIndex(kept);
 const paint=mat({color:0xb6b6a7,roughness:.48,metalness:.22}),iron=mat({color:0x574e44,roughness:.62,metalness:.49}),alloy=mat({color:0x93806a,roughness:.42,metalness:.72});
 const S=18,P=[],I=[];const stations=[[.211,.010,.025],[.219,.026,.041],[.238,.039,.049],[.265,.042,.053],[.307,.043,.053],[.353,.040,.048],[.405,.033,.039],[.464,.030,.036],[.830,.030,.035],[.907,.033,.039],[.964,.040,.050],[1.015,.043,.054],[1.041,.039,.051],[1.062,.026,.039],[1.070,.010,.023]];
 for(const [h,rx,rz] of stations){for(let i=0;i<S;i++){const a=i*2*Math.PI/S,f=1+.048*Math.cos(a*4);P.push(Math.cos(a)*rx*f,h,Math.sin(a)*rz*f);}}
 for(let j=0;j<stations.length-1;j++)for(let i=0;i<S;i++){const a=j*S+i,b=j*S+(i+1)%S,c=a+S,d=b+S;I.push(a,c,b,b,c,d);}
 for(let i=1;i<S-1;i++){I.push(0,i,i+1);const t=(stations.length-1)*S;I.push(t,t+i+1,t+i);}
 const casting=remember(new T.BufferGeometry());casting.setAttribute('position',new T.Float32BufferAttribute(P,3));casting.setIndex(I);casting.computeVertexNormals();
 const fins=new T.InstancedMesh(casting,paint,38),transform=new T.Matrix4(),colour=new T.Color();fins.name='b_cast_columns';fins.castShadow=fins.receiveShadow=true;heater.add(fins);
 for(let i=0;i<19;i++)for(let j=0;j<2;j++){fins.setMatrixAt(2*i+j,transform.makeTranslation(-3.04+.127*i,0,-3.37+(j?.055:-.055)));const k=.94+.055*hash(i,j,73);fins.setColorAt(2*i+j,colour.setRGB(k,k*.994,k*.977));}
 const tube=remember(new T.CylinderGeometry(1,1,1,16)),axisY=v(0,1,0);function pipe(name,from,to,rad,m,parent=heater){
  const a=v(...from),b=v(...to),d=b.clone().sub(a),len=d.length();const o=new T.Mesh(tube,m);
  o.name='b_'+name;o.position.copy(a).lerp(b,.5);o.scale.set(rad,len,rad);o.quaternion.setFromUnitVectors(axisY,d.normalize());o.castShadow=o.receiveShadow=true;parent.add(o);return o;
 }
 for(const y of [.331,.963])pipe('header',[-3.116,y,-3.37],[-.654,y,-3.37],.0555,paint);
 // Elbow fittings, unions and wall saddles join actual sections to the building.
 for(const x of [-2.914,-1.137])for(const y of [.330,.963])pipe('saddle',[x,y,-3.612],[x,y,-3.395],.022,iron);
 for(const [x,y,z,rad,side] of [[-.66,.331,-3.37,.062,1],[-3.11,.963,-3.37,.059,-1]]){
  pipe('union',[x-.023,y,z],[x+.023,y,z],rad,alloy);pipe('supply',[x,y,z],[x+side*.133,y,z],.024,paint);
  pipe('return',[x+side*.133,.021,z],[x+side*.133,y,z],.023,paint);
  pipe('collar',[x+side*.133,.018,z],[x+side*.133,.042,z],.054,iron);
 }
 const wgr=mat({color:0x93938a,roughness:.63,metalness:.22}),slope=mat({color:0x8a8881,roughness:.50,metalness:.61});
 // One slim wall-mounted louvred box at the end of the short vestibule: dark backing, folded case,
 // angled individual vanes and a real recess. It is not painted over the door sign or in either actor route.
 const bx=1.36,by=1.56,bz=-6.358;rail(jamb,'return_back',bx,by,bz,.516,.335,.027,grease,.003);
 for(const [x,y,w,h] of [[bx-.25,by,.025,.34],[bx+.25,by,.025,.34],[bx,by-.161,.522,.023],[bx,by+.161,.522,.023]])
  rail(jamb,'return_lip',x,y,-6.310,w,h,.099,wgr,.003);
 for(let i=0;i<7;i++){const o=rail(jamb,'return_vane',bx,by-.121+i*.0395,-6.306,.469,.015,.057,slope,.002);o.rotation.x=-.40;}

 return {show(on){cream.geometry=on?trimmed:cg;timber.visible=jamb.visible=on;for(const [m,was] of originals)m.visible=on?false:was;
   for(const f of floor){f.m.geometry=on?f.g:f.prevG;f.m.material=on?f.mat:f.prevM;}
 },dispose(){this.show(false);fins.dispose();timber.removeFromParent();jamb.removeFromParent();for(const x of owned)x.dispose();}};
}
