// Anonymous adult performers for the isolated, silent, fictional bonus plate.
// Only expressive movement/rhythm. Nothing here operates a weapon, acts upon a
// target, simulates a hit, or changes character/game state.
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const smooth=x=>{x=clamp(x);return x*x*(3-2*x);};
const blend=(a,b,t)=>a+(b-a)*t;
const ease=(t,a,b)=>smooth((t-a)/(b-a));
const reaction=(t,at)=>ease(t,at+.035,at+.26)*(1-ease(t,at+.34,at+1.12));
const FLASH=Object.freeze({a:[2.1,5.5],b:[3.8,7.2]});

function clothTexture(T) {
  const size=64,d=new Uint8Array(size*size*4);
  for(let y=0;y<size;y++)for(let x=0;x<size;x++){
    const i=4*(y*size+x),f=234+Math.round(10*Math.sin(x*2.7+y*.8)+6*Math.cos(y*2.3-x*.4));
    d[i]=d[i+1]=d[i+2]=f;d[i+3]=255;
  }
  const m=new T.DataTexture(d,size,size,T.RGBAFormat);
  m.wrapS=m.wrapT=T.RepeatWrapping;m.repeat.set(3,3);
  m.colorSpace=T.SRGBColorSpace;m.needsUpdate=true;return m;
}

function buildAdult(T,scene,key,texture) {
  const isA=key==='a',skin=isA?0xa57455:0xd9aa88;
  const root=new T.Group();root.name='anonymous adult '+key;scene.add(root);
  const materials={
    cloth:new T.MeshStandardMaterial({color:isA?0x31464b:0x654340,map:texture,roughness:.82}),
    clothDark:new T.MeshStandardMaterial({color:isA?0x222e35:0x413037,map:texture,roughness:.87}),
    seam:new T.MeshStandardMaterial({color:isA?0x61757a:0x967771,roughness:.87}),
    trousers:new T.MeshStandardMaterial({color:isA?0x253039:0x353639,map:texture,roughness:.9}),
    shoe:new T.MeshStandardMaterial({color:0x24262b,roughness:.63}),
    sole:new T.MeshStandardMaterial({color:0x11151a,roughness:.92}),
    skin:new T.MeshStandardMaterial({color:skin,roughness:.77}),
    crease:new T.MeshStandardMaterial({color:isA?0x634737:0x9c6d55,roughness:.85}),
    hair:new T.MeshStandardMaterial({color:isA?0x231e21:0x402c28,roughness:.88}),
    eye:new T.MeshStandardMaterial({color:0xb8b4aa,roughness:.46}),
    iris:new T.MeshStandardMaterial({color:0x363330,roughness:.53}),
    plate:new T.MeshStandardMaterial({color:0x4e5658,roughness:.74,metalness:.08}),
  };
  const G=(parent,name,x=0,y=0,z=0)=>{const a=new T.Group();a.name=name;a.position.set(x,y,z);parent.add(a);return a;};
  const mesh=(p,n,geom,mat,x=0,y=0,z=0)=>{
    const m=new T.Mesh(geom,materials[mat]);m.name=n;m.position.set(x,y,z);
    m.castShadow=true;m.receiveShadow=true;p.add(m);return m;
  };
  const ball=(p,n,mat,x,y,z,sx,sy,sz)=>{
    let m=mesh(p,n,new T.SphereGeometry(1,20,14),mat,x,y,z);m.scale.set(sx,sy,sz);return m;
  };
  const box=(p,n,mat,x,y,z,sx,sy,sz)=>
    mesh(p,n,new T.BoxGeometry(sx,sy,sz),mat,x,y,z);
  function seam(p,n,points,mat='seam',radius=.003){
    return mesh(p,n,new T.TubeGeometry(new T.CatmullRomCurve3(points.map(q=>new T.Vector3(...q))),12,radius,6,false),mat);
  }

  const pelvis=G(root,'pelvis'),upper=G(pelvis,'jacket shoulders');
  ball(pelvis,'tail of jacket','clothDark',0,.028,0,.199,.16,.132);
  const profile=[[0,.178],[.055,.186],[.14,.176],[.24,.185],[.37,.219],[.46,.236],[.515,.204],[.55,.14]];
  const shirt=mesh(upper,'shaped cloth torso',new T.LatheGeometry(profile.map(([y,r])=>new T.Vector2(r,y)),28),'cloth');
  shirt.scale.z=.60;
  ball(upper,'shirt collar','clothDark',0,.536,.010,.13,.065,.09);
  seam(upper,'front seam',[[-.006,.095,.113],[-.006,.24,.122],[-.005,.42,.144],[0,.49,.125]],'clothDark',.006);
  for(const s of [-1,1]){
    seam(upper,'collar fold',[[s*.085,.523,.065],[s*.111,.47,.12],[s*.079,.423,.133]],'seam',.005);
    seam(upper,'stitched pocket lip',[[s*.064,.29,.135],[s*.13,.29,.127],[s*.145,.29,.117]],'clothDark',.004);
  }
  for(let i=0;i<5;i++)ball(upper,'jacket button','plate',.014,.135+i*.064,.126,.008,.008,.004);
  ball(upper,'neck','skin',0,.577,0,.065,.095,.063);
  const head=G(upper,'head',0,.631,.004);
  // Distinct anonymous geometric faces, no photos or likeness model.
  ball(head,'cranium','skin',0,.133,-.006,.136,.174,.116);
  ball(head,'jaw','skin',0,.065,.034,.105,.094,.086);
  for(const s of [-1,1]){
    ball(head,'ear','skin',s*.136,.13,-.003,.024,.044,.025);
    ball(head,'ear shadow','crease',s*.143,.131,.010,.010,.026,.008);
    ball(head,'eye socket','crease',s*.049,.145,.096,.037,.020,.013);
    ball(head,'eye','eye',s*.049,.145,.108,.029,.012,.007);
    ball(head,'iris','iris',s*.049,.145,.114,.010,.010,.004);
    ball(head,'brow','hair',s*.050,.178,.098,.039,.009,.009).rotation.z=s*.07;
  }
  ball(head,'nose bridge','skin',0,.125,.11,.025,.048,.025);
  ball(head,'nose tip','skin',0,.101,.132,.029,.018,.021);
  seam(head,'mouth',[[-.034,.061,.099],[0,.057,.108],[.034,.061,.099]],'crease',.0045);
  const hair=mesh(head,'short hair cap',new T.SphereGeometry(1,28,18,0,Math.PI*2,0,1.92),'hair',0,.174,-.013);
  hair.scale.set(.143,.15,.117);
  for(let i=0;i<9;i++){
    const x=(i-4)*.025,sy=.065+(.012*Math.cos(i));
    const lock=ball(head,'sculpted hair strand','hair',x,.242+.013*Math.cos(i*.9),.064,.026,sy,.025);
    lock.rotation.z=(isA?-.38:.34)+(i-4)*.055;
  }

  const arms={};
  for(const s of [-1,1]){
    const side=s<0?'r':'l';
    const shoulder=G(upper,side+' shoulder',s*.218,.463,0);
    ball(shoulder,side+' shoulder fabric','cloth',0,-.045,0,.095,.135,.102);
    ball(shoulder,side+' upper sleeve','cloth',0,-.165,0,.077,.173,.077);
    const elbow=G(shoulder,side+' elbow',0,-.29,0);
    ball(elbow,side+' elbow fabric','clothDark',0,-.015,0,.074,.081,.075);
    ball(elbow,side+' forearm sleeve','cloth',0,-.134,0,.062,.141,.064);
    const cuff=mesh(elbow,side+' cuff',new T.CylinderGeometry(.062,.061,.045,18),'clothDark',0,-.253,0);
    const hand=G(elbow,side+' hand',0,-.28,0);
    ball(hand,side+' palm','skin',0,-.047,.005,.041,.067,.028);
    for(let i=0;i<4;i++)ball(hand,side+' fingers','skin',(-.024+i*.016),-.104,.011,.010,.032,.011);
    ball(hand,side+' relaxed thumb','skin',s*.038,-.045,.017,.015,.035,.014).rotation.z=s*.32;
    arms[side]={shoulder,elbow,hand};
  }
  // An inert, deliberately abstract fantasy foam prop. Fixed to the palm and
  // kept low; no barrel, trigger, handling animation or game function.
  materials.foam=new T.MeshStandardMaterial({color:isA?0x86b9c9:0xcfa77b,roughness:.88});
  materials.foamAccent=new T.MeshStandardMaterial({color:isA?0x283c53:0x68424f,roughness:.79});
  const prop=G(arms.r.hand,'inert fantasy block',-.018,-.062,.035);
  const bloc=box(prop,'solid theatrical foam shape','foam',0,0,0,.087,.164,.062);
  bloc.rotation.z=-.11;
  box(prop,'closed colored inlay','foamAccent',0,-.013,.034,.071,.072,.009);
  ball(prop,'rounded solid cap','foam',0,.071,0,.045,.026,.032);
  ball(prop,'rounded solid foot','foam',0,-.075,0,.045,.026,.032);

  const up=new T.Vector3(0,1,0),legs=[];
  for(const s of [-1,1]){
    const thigh=mesh(root,'upper trouser leg',new T.CapsuleGeometry(.094,.255,6,16),'trousers');
    const shin=mesh(root,'lower trouser leg',new T.CapsuleGeometry(.073,.29,6,16),'trousers');
    const knee=ball(root,'trouser knee','trousers',0,0,0,.085,.092,.090);
    const boot=ball(root,'boot upper','shoe',s*.13,.094,.04,.084,.080,.147);
    const out=box(root,'boot sole','sole',s*.13,.021,.047,.158,.032,.269);
    legs.push({s,thigh,shin,knee,boot,out});
  }
  function segment(obj,a,b,length) {
    const d=b.clone().sub(a);obj.position.copy(a).add(b).multiplyScalar(.5);
    obj.quaternion.setFromUnitVectors(up,d.clone().normalize());
    obj.scale.y=d.length()/length;
  }
  function updateLegs(h){
    for(const l of legs){
      const H=new T.Vector3(l.s*.126,h-.035,0),F=new T.Vector3(l.s*.142,.118,l.s*.053);
      const D=F.clone().sub(H),dist=D.length(),A=.422,B=.432;
      const dir=D.normalize(),along=clamp((A*A-B*B+dist*dist)/(2*dist),.005,A-.001);
      const fwd=new T.Vector3(0,0,1).addScaledVector(dir,-dir.z).normalize();
      const K=H.clone().addScaledVector(dir,along).addScaledVector(fwd,Math.sqrt(Math.max(0,A*A-along*along)));
      segment(l.thigh,H,K,.443);segment(l.shin,K,F,.436);l.knee.position.copy(K);
      l.boot.position.set(F.x,.094,F.z+.055);l.out.position.set(F.x,.021,F.z+.062);
    }
  }
  const a={root,group:root,pelvis,upper,head,arms,legs,prop,updateLegs,isA,baseHip:isA?.98:.955};
  return a;
}
export function createActors(THREE,scene){
  if(!THREE?.Group||!scene?.add)throw new TypeError('bonus actors need a Three scene');
  const texture=clothTexture(THREE),actors={a:buildAdult(THREE,scene,'a',texture),b:buildAdult(THREE,scene,'b',texture)};
  updateActors(actors,0);return actors;
}
export function updateActors(actors,seconds){
  const t=clamp(Number.isFinite(seconds)?seconds:0,0,12);
  for(const key of ['a','b']){
    const a=actors[key],s=a.isA?1:-1;
    const reflex=FLASH[key].reduce((z,x)=>Math.max(z,reaction(t,x)),0);
    const settle=ease(t,8.0,10.3),low=a.isA?0:ease(t,7.45,8.8);
    const breath=Math.sin(t*2.05+(a.isA?0:1.9))*.012;
    a.root.position.set(-2.3*s,0,0);
    // Both feet remain on this studio floor; the other adult lowers themselves,
    // a nonfatal crouch after a startled reaction, never a hit simulation.
    a.root.rotation.set(0,s*Math.PI*.48,0);
    const hip=a.baseHip-.042*reflex-.41*low;
    a.pelvis.position.set(0,hip,0);
    a.upper.rotation.set(.035+breath-.12*reflex+.23*low,-.26*s*reflex+.08*s*settle,.065*s*reflex);
    a.head.rotation.set(.04+.15*reflex+.18*low-.08*settle,.12*s*reflex-.14*s*settle,.08*s*reflex);
    for(const side of ['r','l']){
      const k=side==='r'?-1:1,arm=a.arms[side];
      const lift=.12+reflex*.55+low*.25-settle*.06;
      // The arms stay near the chest/side with a relaxed, open-handed reflex.
      arm.shoulder.rotation.set(-lift,.11*k,.12*k+.12*k*reflex);
      arm.elbow.rotation.set(-.26-.58*reflex-.23*low,.02*k,0);
      arm.hand.rotation.set(.03*Math.sin(t*1.6+k)+.02*settle,0,.035*k);
    }
    a.updateLegs(hip);
    a.root.updateMatrixWorld(true);
  }
  return t;
}
