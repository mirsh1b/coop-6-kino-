// Shared authored metre coordinates: Blender (x,y,z) → Three (x,z,-y).
import * as T from './vendor/three.mjs';

export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),B=(x=0,y=0,z=0)=>V(x,z,-y);
export const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
export const H=(t,a,b)=>{let v=clamp((t-a)/(b-a));return v*v*(3-2*v);};
export const mix=(a,b,t)=>a+(b-a)*t,PI=Math.PI;
export const world=(node)=>node.getWorldPosition(V());
export const frame=(node)=>node.getWorldQuaternion(new T.Quaternion());

// Pace genuine scene samples, not browser refreshes. Carry the fractional frame
// period forward so a 50/75/144 Hz screen does not round every shot down to the
// nearest refresh divisor. Choice idles get the same budget as the live film;
// forced seek/recovery samples still bypass the budget outside an active idle.
export function stageCadence(){
 const step=1000/30,epsilon=.7;let clip=null,idle=false,last=-Infinity,due=0,wall=-Infinity;
 return (next,ms,ctx,t)=>{
  const waiting=!!ctx.waiting,stamp=ms+(waiting?(ctx.idleMs||0):0);
  const reset=next!==clip||waiting!==idle||stamp<last||t-wall>=250;
  const exact=ctx.finalFrame&&!waiting;
  if(!reset&&!exact&&stamp+epsilon<due)return false;
  due=reset||exact?stamp+step:due+(1+Math.floor((stamp+epsilon-due)/step))*step;
  clip=next;idle=waiting;last=stamp;wall=t;return true;
 };
}

// Source cameras, meshes, skinning, lights, shadow type, animation cadence and
// CSS layout stay identical. Only a deliberate choice can lower raster work.
export function stageRaster(canvas,renderer,camera,software){
 const nativeShadows=new WeakMap(),worldModes=new WeakMap();let mode='native',last='';
 function applyShadows(scene){
  if((worldModes.get(scene)||'native')===mode)return;
  const cap=software?384:768;
  scene.traverse(light=>{
   const sh=light.castShadow&&light.shadow;if(!sh?.mapSize)return;
   if(!nativeShadows.has(sh))nativeShadows.set(sh,[sh.mapSize.x,sh.mapSize.y]);
   const [ow,oh]=nativeShadows.get(sh),k=mode==='smooth'?Math.min(1,cap/Math.max(ow,oh)):1;
   const w=Math.max(1,Math.floor(ow*k)),h=Math.max(1,Math.floor(oh*k));
   if(sh.mapSize.x===w&&sh.mapSize.y===h)return;
   // This is a new size, not a new light: Three creates a shadow target only
   // when map is null. Dispose both targets, and keep the original lens/bias.
   sh.map?.dispose();sh.map=null;sh.mapPass?.dispose();sh.mapPass=null;sh.mapSize.set(w,h);sh.needsUpdate=true;
  });worldModes.set(scene,mode);
 }
 return {
  set(value){const next=value==='smooth'?'smooth':'native';if(next===mode)return false;mode=next;last='';return true;},
  apply(scene){
   const w=Math.max(16,Math.round(canvas.clientWidth||canvas.width||1280)),h=Math.max(9,Math.round(canvas.clientHeight||canvas.height||720));
   const key=w+','+h;if(key!==last){
    const scale=mode==='smooth'?Math.min(software ? .5 : .75,Math.sqrt((software?480*270:1280*720)/(w*h))):1;
    // One resize, including the first: setPixelRatio/setSize separately allocated
    // and cleared an intermediate framebuffer before the real first frame.
    renderer.setDrawingBufferSize(w,h,scale);camera.aspect=w/h;camera.updateProjectionMatrix();last=key;
    canvas.dataset.stageBuffer=canvas.width+'x'+canvas.height;canvas.dataset.stageQuality=mode==='smooth'?'smooth':'high';
   }
   applyShadows(scene);
  }
 };
}
