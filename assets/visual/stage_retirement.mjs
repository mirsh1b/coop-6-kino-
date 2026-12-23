import {releaseStationCopyAnnex} from './station_copy_annex.mjs';

// Only fulfilled GL resources may delay the renderer's disposal. Decoding can
// outlive its chapter (or never finish); a late result never touches renderer.
export function stageRetirement(renderer,shadowTex,environments){
 const worlds=new Set(),assets=new Set(),cards=new Set(),released=new WeakSet();let closed=false;
 const release=v=>{if(v?.dispose&&!released.has(v)){released.add(v);v.dispose();}};
 const releaseMesh=o=>{release(o.geometry);release(o.skeleton);release(o.shadow);
  for(const m of [].concat(o.material||[])){if(!m||released.has(m))continue;for(const v of Object.values(m))if(v?.isTexture)release(v);release(m);}};
 const releaseWorld=w=>{
  releaseStationCopyAnnex(w.scenery);w.trainingYokes?.dispose();release(w.scene.getObjectByName('office-window-transmission')?.map);
  for(const it of w.portraitSurfaces.values())release(it.frame);
  w.readingBox?.dispose();w.aFitting?.dispose();w.serviceB?.dispose();w.scene.traverse(releaseMesh);
 };
 const releaseAsset=o=>o.traverse(releaseMesh);
 return {world:w=>closed?releaseWorld(w):worlds.add(w),asset:o=>closed?releaseAsset(o):assets.add(o),card:t=>closed?release(t):cards.add(t),
  close(){if(closed)return;closed=true;
   // Release all uploaded resources while the renderer's listeners still exist.
   for(const w of worlds)releaseWorld(w);for(const a of assets)releaseAsset(a);for(const t of cards)release(t);
   for(const env of environments.values())release(env);release(shadowTex);renderer.dispose();
   worlds.clear();assets.clear();cards.clear();environments.clear();
  }};
}
