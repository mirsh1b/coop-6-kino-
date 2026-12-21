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
