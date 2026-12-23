// Source authoring for three physical reaction lenses only. No FOV, duration, grants or actor changes.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),rawid='room/field/denis/denis';
const shots=process.argv.includes('--rows-stdin')?JSON.parse(fs.readFileSync(0,'utf8')):JSON.parse(fs.readFileSync(root+'/art/units/E10.json')).shots;
const src=fs.readFileSync(root+'/tools/art_units/e05_transfer_metric_helpers.mjs','utf8')
 .replace("j('art/units/E05.json').shots[sid]","sid.row").replace("?'everyday':'trainee'","?'everyday':'elite'").replace("t,t,'measured','base'","t,t+sid.offset,'measured','base'");
const {T,setup,world,B}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),up=new T.Vector3(0,1,0),b=p=>[p.x,-p.z,p.y],sm=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
for(const n of [1,2,6]){
 const row=(shots['E10.S04.P0'+n].callTakes||shots['E10.S04.P0'+n])[rawid];assert.equal(row.clip,'assets/visual/clips/e10_call_room_field_denis_denis_0'+n+'.json');
 const h=await setup({row,offset:n===6?30:0}),a=h.actors.denis,frames=[];
 for(const raw of h.raw.camera){
  const [t,x,y,z,tx,ty,tz,mm]=raw,w=n===1?sm((t-7)/1.15)*(1-sm((t-11.35)/.65)):n===2?sm((t-7)/2.05):1-sm((t-10.6)/2.8);
  if(w===0){frames.push(raw);continue;}h.present(t);
  const H=world(a.bones.head),R=world(a.bones.upperarm_r).sub(world(a.bones.upperarm_l)).setY(0).normalize(),F=up.clone().cross(R).normalize(),P=B(x,y,z),target=B(tx,ty,tz);
  if(n===1){
   // A first-person look down must leave the face mesh before tilting to the handset.
   P.lerp(H.clone().addScaledVector(F,.232).addScaledVector(R,.06).addScaledVector(up,.047),w);
   target.lerp(h.pt('call_phone_receiver',0,.016,.018),.72*w*(1-sm((t-9.9)/.95)));
  }else{
   // Partner remains on the original camera side. Offset slightly toward the front of the work
   // so the caller's lifted elbow no longer divides the lens and the receiver.
   const viewpoint=H.clone().addScaledVector(R,.65).addScaledVector(F,.49).addScaledVector(up,.13);
   const C=h.pt('call_phone_receiver',0,.016,.018);
   const look=H.clone().addScaledVector(R,.02).addScaledVector(F,.061).addScaledVector(up,.024).lerp(C,n===2?.35:.23);
   P.lerp(viewpoint,w);target.lerp(look,w);
  }
  frames.push([t,...[...b(P),...b(target)].map(x=>+x.toFixed(7)),mm]);
 }
 h.raw.camera=frames;const f=path.join(root,row.clip);fs.writeFileSync(f+'.new',JSON.stringify(h.raw)+'\n');fs.renameSync(f+'.new',f);
}
