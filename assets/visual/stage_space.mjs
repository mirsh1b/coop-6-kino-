// Shared authored metre coordinates: Blender (x,y,z) → Three (x,z,-y).
import * as T from './vendor/three.mjs';

export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),B=(x=0,y=0,z=0)=>V(x,z,-y);
export const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
export const H=(t,a,b)=>{let v=clamp((t-a)/(b-a));return v*v*(3-2*v);};
export const mix=(a,b,t)=>a+(b-a)*t,PI=Math.PI;
export const world=(node)=>node.getWorldPosition(V());
export const frame=(node)=>node.getWorldQuaternion(new T.Quaternion());
