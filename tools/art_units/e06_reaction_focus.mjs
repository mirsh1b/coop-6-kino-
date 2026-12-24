/** Existing fictional ensemble, E06.S03 R2/R3 only.
 * Reframe the existing non-graphic consequence with an authored lateral lens
 * and a brief acted look. No changes to branch conditions, injury, body pose,
 * mechanics, sound or dialogue. Run once after e06_wait_company.py. */
import fs from 'node:fs';
import path from 'node:path';
const root=path.resolve(process.argv[2]||'.'),id=Number(process.argv[3]);
if(![3,4,5,6].includes(id))throw Error('only the four authorized consequence cuts');
const s=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]","j('art/units/E06.json').shots[sid]");
const H=await import('data:text/javascript;base64,'+Buffer.from(s).toString('base64')),h=await H.setup('E06.S03.P0'+id);
const c=h.raw,loss=id>=5,left=id%2===1;if(c.cameraRoll)throw Error('lens reaction has already been authored; rebuild the underlying company clip first');
const off=left?[-.35,.45,.4]:loss?[0,-.8,.4]:[.12,-.75,.28];
const ease=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x);};
const w=t=>ease((t-.35)/1.70)*ease((25.5-t)/3.7);
const round=x=>+x.toFixed(5);
const times=[0,1.3,1.9,2.4,2.8,3.55,4.6,5.3,6.2,7.4,8.2,10.6,11.3,14.4,16.3,18.3,19.5,20.7,21.5,22.3,23.1,24.3,25.4,27];
const aim=[];
for(const t of times){h.present(t);const an=h.actors.anton,helper=h.actors[t<11.3?'asya':'worker'];const f=H.world(an.bones.head).lerp(H.world(an.bones.pelvis||an.bones.spine),.47).lerp(H.world(helper.bones.head),.17);aim.push([t,f.x,-f.z,f.y]);}
const lin=(k,t)=>{let i=0;while(i+1<k.length&&k[i+1][0]<=t)i++;const p=k[i],q=k[Math.min(i+1,k.length-1)],f=q[0]===p[0]?0:(t-p[0])/(q[0]-p[0]);return p.slice(1).map((x,j)=>x+(q[j+1]-x)*f);};
const origin=c.camera.map(k=>[...k]);c.camera=c.camera.map(k=>{const [t,x,y,z,a,b,h,lens]=k,bw=w(t),tar=lin(aim,t);return [t,...[x+bw*off[0],y+bw*off[1],z+bw*off[2],a+bw*(tar[0]-a),b+bw*(tar[1]-b),h+bw*(tar[2]-h),lens+bw*(23-lens)].map(round)];});c.camera[0]=origin[0];c.camera[c.camera.length-1]=origin.at(-1);
// A single late confirmation reframe on Vera's side. Turn the lens back
// along an unwrapped azimuth, instead of blending two opposing target
// vectors close to the camera. This prevents a nearly vertical yaw flip.
if(id===6){
 const from=23.1,to=25.5;
 c.camera=c.camera.map(k=>{const [t,x,y,z,a,b,h,lens]=k,bw=ease((t-15.15)/3.15)*ease((to-t)/(to-from)),tar=lin(aim,t);if(bw===0)return k;
  return [t,...[x-.55*bw,y-.25*bw,z+.10*bw,a+bw*(tar[0]-a),b+bw*(tar[1]-b),h+bw*(tar[2]-h),lens+bw*(23-lens)].map(round)];
 });
 const angles=k=>{const dx=k[4]-k[1],dy=k[5]-k[2],dz=k[6]-k[3];return [Math.atan2(dx,dy),Math.atan2(dz,Math.hypot(dx,dy)),Math.hypot(dx,dy,dz)];};
 const first=c.camera.find(k=>Math.abs(k[0]-from)<1e-6),last=origin.find(k=>Math.abs(k[0]-to)<1e-6);
 if(!first||!last)throw Error('missing mounted continuity marks');
 const a=angles(first),b=angles(last),delta=Math.atan2(Math.sin(b[0]-a[0]),Math.cos(b[0]-a[0]));
 c.camera=c.camera.map(k=>{const [t,x,y,z,A,B,C,L]=k;if(t<=from||t>=to)return k;
  const f=ease((t-from)/(to-from)),yaw=a[0]+delta*f,pitch=a[1]+(b[1]-a[1])*f,dist=a[2]+(b[2]-a[2])*f;
  return [t,x,y,z,round(x+dist*Math.cos(pitch)*Math.sin(yaw)),round(y+dist*Math.cos(pitch)*Math.cos(yaw)),round(z+dist*Math.sin(pitch)),L];
 });
}
// A restrained operator reaction around the already-present motion. Roll
// resolves before the quiet aftermath, preserving the existing handoff.
const sign=left?-1:1,amp=loss?1.35:.8;
c.cameraRoll=[[0,0],[1.9,0],[2.8,sign*amp],[3.55,sign*amp*.4],[4.6,0],[27,0]];
function glance(role,add){
 const k=c.actors[role].neck,old=k.map(r=>[...r]),ts=[...new Set([...k.map(r=>r[0]),...add.map(r=>r[0])])].sort((a,b)=>a-b);
 c.actors[role].neck=ts.map(t=>{const a=H.sample(old,t),d=lin(add,t);return [t,...a.map((v,i)=>round(v+d[i]))];});
}
// Existing fictional helpers only. The patient and all hand/foot targets
// (including the held final pose) remain untouched.
glance('asya',[[0,0,0,0],[1.9,0,0,0],[2.8,3,-8,3],[4.6,4,0,0],[6.2,0,0,0],[19.5,0,0,0],[21.5,loss?2:-2,loss?8:3,-2],[22.3,loss?12:-3,loss?-4:4,loss?-4:0],[23.1,loss?10:1,0,loss?-2:0],[25.4,0,0,0],[27,0,0,0]]);
glance('worker',[[0,0,0,0],[19.5,0,0,0],[21.5,loss?2:-2,loss?5:3,0],[22.3,loss?6:-4,loss?-2:5,-1],[23.1,loss?4:0,loss?4:0,0],[25.4,0,0,0],[27,0,0,0]]);
// Keep the single preexisting dark floor trace and its original onset.
// Slightly enlarge the mark for an overview; no new bleeding simulation.
for(const row of c.props.quiet_floor_mark.transform)row[7]=loss?1.38:1.24;
fs.writeFileSync(path.join(root,h.row.clip),JSON.stringify(c)+'\n');
console.log(id,'authored',c.camera.length,'camera keys; opt-in reaction');
