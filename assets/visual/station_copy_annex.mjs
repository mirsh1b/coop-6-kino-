// Service annex across the station yard. Metre geometry, not an image pasted
// on the blind. The supply trays and bundled forms belong to this particular
// workplace. No foreign-room asset, narrative sheet, label or remote request.
import * as T from './vendor/three.mjs';
const G='patrol52_station_copy_annex', V=(x,y,z)=>new T.Vector3(x,z,-y);
function grain(kind){
 let seed=kind==='kraft'?769:167,n=128,a=new Uint8Array(n*n*4);
 const rand=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  const p=(y*n+x)*4,v=kind==='kraft'?208+30*rand()+8*Math.sin(x*2*Math.PI/6.4)+5*Math.sin((x+y*2)*.34):198+18*rand()+19*Math.sin(y*.19+.9*Math.sin(x*.04))+11*Math.sin(y*.071);
  a[p]=Math.min(255,v);a[p+1]=Math.min(255,v+1);a[p+2]=Math.min(255,v);a[p+3]=255;
 }
 const tex=new T.DataTexture(a,n,n);tex.colorSpace=T.SRGBColorSpace;tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;tex.needsUpdate=true;return tex;
}
export function attachStationCopyAnnex(scenery,extra){
 if(!scenery.getObjectByName('sheet')||!extra.getObjectByName('return_output_tray')||scenery.getObjectByName(G))return false;
 const group=new T.Group();group.name=G;scenery.add(group);
 const fibre=grain('kraft'),wood=grain('wood');
 const names={paint:[0xdedbc3,.87],kick:[0x53756f,.71],steel:[0x627571,.49,.25],dark:[0x263e40,.72],
  pale:[0xe6dfc9,.75],paper:[0xded0ac,.83],kraft:[0xbc9067,.95,0,fibre],tape:[0xc6aa73,.63],
  oak:[0x98704c,.74,0,wood],red:[0xb66e46,.67],blue:[0x587d8d,.69],lamp:[0xffefd2,.54]};
 const mats=Object.fromEntries(Object.entries(names).map(([k,[color,roughness,metalness=0,map=null]])=>[k,new T.MeshStandardMaterial({color,roughness,metalness,map})]));
 mats.lamp.emissive.setHex(0xffecc9);mats.lamp.emissiveIntensity=.85;
 mats.glass=new T.MeshStandardMaterial({color:0xbadad8,roughness:.16,metalness:.06,transparent:true,opacity:.08,depthWrite:false,side:T.DoubleSide});
 const box=new T.BoxGeometry(),cyl=new T.CylinderGeometry(1,1,1,12),batches=new Map(),tmp=new T.Object3D();
 function append(key,shape,point,size,spin=0,q=null){const id=key+'/'+shape;let batch=batches.get(id);if(!batch)batches.set(id,batch=[]);tmp.position.copy(point);tmp.scale.copy(size);tmp.quaternion.identity();if(q)tmp.quaternion.copy(q);else tmp.rotation.y=spin;tmp.updateMatrix();batch.push(tmp.matrix.clone());}
 const b=(m,x,y,z,dx,dy,dz,rot=0)=>append(m,'box',V(x,y,z),new T.Vector3(dx,dz,dy),rot);
 function tube(m,x,y,z,X,Y,Z,r){const v=V(x,y,z),w=V(X,Y,Z),axis=w.clone().sub(v);append(m,'round',v.add(w).multiplyScalar(.5),new T.Vector3(r,axis.length(),r),0,new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),axis.normalize()));}
 // Working wing, raised service slab and roof. The courtyard and original
 // residential outline stay visible on both sides and above the roof.
 const front=6.01,back=8.21,left=-3.27,right=.58;
 b('dark',-1.345,7.13,.53,3.98,2.38,1.06);b('pale',-1.345,7.13,1.09,3.97,2.37,.095);
 b('paint',-1.345,back,2.12,3.84,.12,2.04);b('kick',-1.345,back-.08,1.56,3.84,.055,.86);
 b('paint',left,7.11,2.10,.10,2.25,2.00);b('kick',right,7.11,2.10,.11,2.25,2);
 b('steel',-1.345,7.13,3.13,4.07,2.52,.11);b('dark',-1.345,5.91,3.059,4.04,.13,.066);
 b('kick',-1.345,front,1.33,3.94,.13,.44);b('pale',-1.345,front-.016,1.57,3.97,.16,.062);
 // A front glazed bay and a lifted service sash: a real sightline all the
 // way to the machinery, while jambs, transom and open lip cast a silhouette.
 for(const x of [left,-2.16,-.89,right]){b('steel',x,front,2.32,.052,.09,1.48);b('pale',x-.016,front-.051,2.32,.014,.026,1.42);}
 b('steel',-1.34,front,2.83,3.90,.08,.037);
 for(const [x,w]of [[-2.715,1.02],[-1.525,1.20],[-.155,1.40]]){b('glass',x,front+.024,2.19,w,.005,1.18);b('glass',x,front+.026,2.95,w,.005,.185);}
 // Rack in the middle distance: exposed front lips, support feet and back
 // diagonal. Cartons have closed lids, packing tape and folded overlaps.
 for(const x of [-2.95,-1.30])for(const y of [6.82,7.46]){b('steel',x,y,2.02,.044,.05,1.81);b('dark',x,y,1.15,.095,.085,.047);}
 tube('steel',-2.95,7.44,1.27,-1.30,7.44,2.87,.013);tube('steel',-1.30,7.44,1.27,-2.95,7.44,2.87,.013);
 for(const z of [1.32,1.87,2.39,2.89]){b('oak',-2.125,7.12,z,1.73,.71,.043);b('steel',-2.125,6.78,z-.028,1.76,.033,.059);}
 function carton(x,y,base,w,d,h){b('kraft',x,y,base+h/2,w,d,h);b('kraft',x,y,base+h+.008,w+.019,d+.015,.026);
  b('tape',x+w*.06,y,base+h+.023,w*.135,d+.017,.004);b('tape',x+w*.06,y-d/2-.002,base+h*.77,w*.135,.008,h*.42);
  b('pale',x-w*.20,y-d/2-.004,base+h*.58,w*.33,.006,h*.20);b('dark',x-w*.20,y-d/2-.008,base+h*.58,w*.17,.002,.006);}
 carton(-2.66,6.99,1.35,.49,.36,.33);carton(-2.09,7.10,1.35,.55,.44,.37);carton(-1.60,6.96,1.35,.32,.32,.25);
 carton(-2.62,7.03,1.90,.56,.41,.35);carton(-1.61,6.99,2.42,.49,.34,.26);
 // Clothbound machine manuals and boxed reams, not cutout rectangles.
 for(let i=0;i<7;i++){const x=-2.17+i*.117,h=.285+(i%3)*.035,m=['blue','red','kick','kraft'][i%4];
  b(m,x,7.04,1.92+h/2,.100,.315,h);b('paper',x,7.05,1.92+h-.013,.082,.28,.018);b('pale',x,6.877,2.05,.065,.005,.037);}
 for(let i=0;i<3;i++){b('pale',-2.60,7.02,2.445+i*.06,.53,.36,.051,(i-1)*.025);b('blue',-2.60,6.835,2.446+i*.06,.145,.007,.031);}
 // Counter, guillotine-free paper collator and roller binder: a raised
 // sloping feed throat, two steel drums, output wire and stacked flat reams.
 b('oak',-.34,7.06,1.80,1.63,.88,.084);b('dark',-.34,7.06,1.742,1.54,.80,.036);
 for(const x of [-1.04,.35])for(const y of [6.75,7.38])b('steel',x,y,1.434,.048,.045,.60);
 b('blue',-.49,7.10,1.965,.74,.50,.229);b('pale',-.49,7.10,2.093,.70,.47,.054);
 b('dark',-.49,6.851,2.052,.56,.018,.062);b('pale',-.49,6.737,1.979,.52,.201,.026);
 for(const x of [-.745,-.235]){b('steel',x,7.19,2.211,.035,.28,.219);tube('dark',x,7.205,2.25,x,7.30,2.40,.015);}
 for(const y of [7.17,7.25])tube('dark',-.74,y,2.254,-.24,y,2.254,.038);
 b('paper',-.49,7.25,2.27,.463,.222,.037);b('red',-.185,6.99,2.129,.077,.055,.021);
 // Wall board with genuine depths for spare spools, supply conduits, local task light.
 b('oak',-.28,8.113,2.385,1.37,.05,.79);b('dark',-.28,8.080,2.385,1.27,.027,.69);
 for(let i=0;i<4;i++){const x=-.76+i*.27,z=2.49-.045*(i%2);tube('steel',x,8.055,z,x,7.981,z,.032);tube(i%2?'tape':'blue',x,8.027,z,x,7.985,z,.087);tube('pale',x,7.981,z,x,7.974,z,.029);}
 tube('steel',.39,8.088,1.31,.39,8.088,2.88,.013);tube('steel',.39,8.088,2.88,-1.21,8.088,2.88,.013);
 b('steel',-.28,7.53,2.910,1.06,.22,.07);b('lamp',-.28,7.52,2.865,.98,.18,.018);
 const lamp=new T.PointLight(0xffe6c6,7.0,2.55,2);lamp.name='annex-worklamp';lamp.position.copy(V(-.54,7.24,2.65));group.add(lamp);
 for(const [id,matrices]of batches){const [key,shape]=id.split('/'),o=new T.InstancedMesh(shape==='box'?box:cyl,mats[key],matrices.length);o.name='annex_'+key+'_'+shape;matrices.forEach((v,i)=>o.setMatrixAt(i,v));o.computeBoundingSphere();o.receiveShadow=true;o.castShadow=false;group.add(o);}
 group.userData.release=()=>{for(const child of group.children)if(child.isInstancedMesh)child.dispose();box.dispose();cyl.dispose();for(const m of Object.values(mats))m.dispose();wood.dispose();fibre.dispose();};
 return true;
}
export function releaseStationCopyAnnex(scenery){scenery?.getObjectByName(G)?.userData.release?.();}
