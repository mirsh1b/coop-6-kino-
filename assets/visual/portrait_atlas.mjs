/** A per-ticket physical 16:9 archive texture. No video clock or network of its own. */
export function atlasFrame(meta,ms){
 if(!meta||meta.cols!==10||meta.rows!==12||meta.fps!==12||meta.frames!==120)throw Error('Повреждена разметка учебной записи.');
 const t=Number.isFinite(ms)?Math.max(0,ms):0;
 return Math.min(meta.frames-1,Math.floor(t*meta.fps/1000+1e-8));
}
export function archiveSurface(image,meta){
 const width=image.naturalWidth||image.width,height=image.naturalHeight||image.height;
 if(width!==3200||height!==2160)throw Error('Неверные размеры физической записи.');
 atlasFrame(meta,0);
 const canvas=document.createElement('canvas'),fixed=canvas.getContext('2d',{alpha:false});
 canvas.width=640;canvas.height=266;
 const w=width/meta.cols,h=height/meta.rows,scale=Math.min((640-12)/w,(266-8)/h),ow=w*scale,oh=h*scale;
 let previous=-1;
 const refresh=ms=>{
  const f=atlasFrame(meta,ms);if(f===previous)return false;previous=f;
  fixed.fillStyle='#182328';fixed.fillRect(0,0,640,266);fixed.drawImage(image,(f%meta.cols)*w,Math.floor(f/meta.cols)*h,w,h,(640-ow)/2,(266-oh)/2,ow,oh);return true;
 };
 refresh(0);return {canvas,refresh};
}

// A licensed still is already a display-referred image. Fit its entire frame to
// the physical panel, not to an arbitrary 16:10 intermediate: a circle must
// stay circular on both the wider monitor and the narrower mounted print.
// The UV Jacobian gives metres per U/V even for rotated, scaled, or indexed
// imports. Ignore degenerate UVs and choose the largest physical triangle.
export function mountAspect(mesh){
 const geo=mesh.geometry,p=geo?.getAttribute('position'),uv=geo?.getAttribute('uv');
 if(!p||!uv)return 1.6;
 mesh.updateWorldMatrix(true,false);const e=mesh.matrixWorld.elements,idx=geo.index;
 let best=0,result=1.6;
 for(let i=0,n=idx?.count??p.count;i+2<n;i+=3){
  const indices=[i,i+1,i+2].map(j=>idx?idx.getX(j):j),[a,b,c]=indices;
  const edge=j=>{const x=p.getX(j)-p.getX(a),y=p.getY(j)-p.getY(a),z=p.getZ(j)-p.getZ(a);
   return [e[0]*x+e[4]*y+e[8]*z,e[1]*x+e[5]*y+e[9]*z,e[2]*x+e[6]*y+e[10]*z];};
  const u1=uv.getX(b)-uv.getX(a),v1=uv.getY(b)-uv.getY(a),u2=uv.getX(c)-uv.getX(a),v2=uv.getY(c)-uv.getY(a);
  if(Math.abs(u1*v2-u2*v1)<1e-8)continue;
  const x=edge(b),y=edge(c),area=Math.hypot(x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]);
  if(area<=best)continue;
  const ratio=Math.hypot(...x.map((v,k)=>v*v2-y[k]*v1))/Math.hypot(...x.map((v,k)=>y[k]*u1-v*u2));
  if(ratio>=.25&&ratio<=4){best=area;result=ratio;}
 }
 return result;
}
export function stillSurface(image,aspect){
 const w=image.naturalWidth||image.width,h=image.naturalHeight||image.height;
 if(!(w>0&&h>0&&aspect>=.25&&aspect<=4))throw Error('Неверные размеры неподвижной вставки.');
 const c=document.createElement('canvas');
 // Preserve original samples if possible; a bounded texture per active
 // mount, allocated at prepare only. No upsampling or new network assets.
 const width=Math.min(Math.max(w+12,(h+8)*aspect),1024,768*aspect);
 c.width=Math.round(width);c.height=Math.round(width/aspect);
 const g=c.getContext('2d',{alpha:false}),k=Math.min(1,(c.width-12)/w,(c.height-8)/h);
 g.fillStyle='#182328';g.fillRect(0,0,c.width,c.height);g.imageSmoothingQuality='high';
 g.drawImage(image,(c.width-w*k)/2,(c.height-h*k)/2,w*k,h*k);return c;
}
