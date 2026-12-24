/** Deterministic editorial camera for the optional, wholly fictional 12-second
 * stage. Both views are external film cameras, never a participant's aim or
 * interactive first-person view. Time is absolute; seeking/replay is stable.
 */
const DURATION=12;
const CUTS=[4.65,8.55];
const track={
 a:[
  [[0,-3.15,2.24,7.85,-.06,1.00,0,39],[1.8,-2.98,2.10,7.52,-.04,1.03,0,39],[4.65,-2.50,1.92,7.15,.04,1.08,0,38]],
  [[4.65,-1.30,1.77,6.45,.06,1.02,0,43],[6.4,-1.10,1.80,6.32,.08,1.02,0,43],[8.55,-.77,1.88,6.65,.02,1.04,0,42]],
  [[8.55,-2.65,2.08,7.5,0,1.00,0,39],[10.45,-2.81,2.16,7.73,0,1.04,0,39],[12,-2.92,2.21,7.86,0,1.06,0,39]]
 ],
 b:[
  [[0,3.24,2.13,7.64,.04,1.02,0,40],[1.8,3.08,2.01,7.4,.02,1.06,0,40],[4.65,2.60,1.90,7.03,-.04,1.09,0,39]],
  [[4.65,1.50,1.86,6.60,-.04,1.04,0,43],[6.4,1.21,1.72,6.37,-.08,1.04,0,43],[8.55,.92,1.91,6.70,-.06,1.06,0,42]],
  [[8.55,2.75,2.16,7.35,0,1.03,0,40],[10.45,2.91,2.20,7.65,0,1.04,0,40],[12,3.06,2.25,7.82,0,1.06,0,40]]
 ]
};
const clamp=(x,lo,hi)=>Math.max(lo,Math.min(hi,x));
const ease=x=>{x=clamp(x,0,1);return x*x*(3-2*x);};
function sample(keys,t){
 let i=0;
 while(i+1<keys.length&&keys[i+1][0]<=t)i++;
 const a=keys[i],b=keys[Math.min(i+1,keys.length-1)];
 const f=a[0]===b[0]?0:ease((t-a[0])/(b[0]-a[0]));
 return a.slice(1).map((v,j)=>v+(b[j+1]-v)*f);
}
// A tiny, single-peaked operator sway lets the dramatic accents breathe,
// without rapid shake, targeting feedback, weapon sight or input response.
function roll(t,view){
 const side=view==='b'?-1:1;
 return side*[2.1,3.8,5.5,7.2].reduce((r,onset)=>{
  const u=(t-onset)/.52;
  if(u<0||u>1)return r;
  return r+.008*Math.sin(Math.PI*u)**2;
 },0);
}
export function createCamera(THREE,aspect=16/9){
 const ratio=Number.isFinite(aspect)&&aspect>0?aspect:16/9;
 const camera=new THREE.PerspectiveCamera(39,ratio,.06,90);
 return updateCamera(camera,0,'a');
}
export function updateCamera(camera,t,view='a'){
 const time=clamp(Number.isFinite(t)?t:0,0,DURATION);
 const editorial=track[view==='b'?'b':'a'];
 const segment=time<CUTS[0]?0:time<CUTS[1]?1:2;
 const [x,y,z,lookX,lookY,lookZ,lens]=sample(editorial[segment],time);
 camera.position.set(x,y,z);
 camera.up.set(0,1,0);
 camera.lookAt(lookX,lookY,lookZ);
 camera.rotateZ(roll(time,view));
 // On a narrow viewport preserve the two-shot rather than cropping a performer.
 // On ordinary landscape clients the authored frame is unchanged.
 const aspect=Number.isFinite(camera.aspect)&&camera.aspect>0?camera.aspect:16/9;
 const minHorizontal=62*Math.PI/180;
 const required=2*Math.atan(Math.tan(minHorizontal/2)/aspect)*180/Math.PI;
 camera.fov=Math.min(110,Math.max(lens,required));
 camera.updateProjectionMatrix();camera.updateMatrixWorld(true);
 return camera;
}
