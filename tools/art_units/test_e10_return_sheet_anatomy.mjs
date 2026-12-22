// All 20s, including the approach, with true posed shoulder/forearm/hand positions.
// Local art regression for this authored paper grip, NOT general anatomical limits.
// Run separately for MB / VD / DC / HDA. Physical camera and hearing are separately reviewed.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),check=process.argv.includes('--report-only');
let s=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8')
 .replace("j('art/units/E05.json').shots[sid]","j('art/catalog.json').shots[sid]")
 .replace("?'everyday':'trainee'","?'everyday':'elite'").replace("t,t,'measured','base'","t,t,row.setup,'MB'");
const has=fs.readFileSync(path.join(root,'assets/visual/stage.mjs'),'utf8').includes('function refineReturnSheet(');
if(has) s=s.replace('export {curve,footing,still,actorFrom,perform,dressVisible,B};','export {curve,footing,still,actorFrom,perform,dressVisible,B,refineReturnSheet};')
 .replace('B,attachDressing}','B,attachDressing,refineReturnSheet}')
 .replace('applyProps(ctx,c,t,T,B);frameCamera','applyProps(ctx,c,t,T,B);for(const g of c.props.get("sheet").edgePinch||[])refineReturnSheet(actors[g.actor],ctx.n.sheet.o,g.hand,g.x,t);frameCamera');
const {setup,T}=await import('data:text/javascript;base64,'+Buffer.from(s).toString('base64'));const plan=process.argv.find(arg=>arg.startsWith('--plan='))?.slice(7)||'MB';
assert(['MB','VD','DC','HDA'].includes(plan));const h=await setup('E10.PR.'+plan),leaf=h.obj('sheet'),sheet=leaf.children[0];
sheet.geometry.computeBoundingBox();const {min,max}=sheet.geometry.boundingBox;

const RAD=180/Math.PI,point=n=>n.getWorldPosition(new T.Vector3()),ang=(a,b,c)=>point(b).sub(point(a)).angleTo(point(c).sub(point(b)))*RAD;
for(let [id,a]of Object.entries(h.actors)){let side=id==='denis'?'l':'r',B=a.bones,S='_'.concat(side),max={},min={},times={};
 for(let i=0;i<=200;i++){let t=i*.1;h.present(t);let args={elbow:[B['upperarm'+S],B['lowerarm'+S],B['hand'+S]],wrist:[B['lowerarm'+S],B['hand'+S],B['middle_01'+S]]};
 for(let finger of ['index','thumb','middle','ring','pinky'])args[finger]=[B[finger+'_01'+S],B[finger+'_02'+S],B[finger+'_03'+S]];
 args.raise=[B['neck_01'],B['spine_01'],B['upperarm'+S]];const BQ=point(B['lowerarm'+S]).sub(point(B['upperarm'+S])),DN=point(B['spine_01']).sub(point(B['neck_01']));for(let [key,tr]of Object.entries(args)){let q=key==='raise'?BQ.angleTo(DN)*RAD:ang(...tr);if(q>(max[key]??-1)){max[key]=q;times[key]=+t.toFixed(2);}min[key]=Math.min(min[key]??999,q);}
 }console.log(id,JSON.stringify({min,max,times}));if(!check){assert(max.wrist<76,'wrist over-fold');assert(max.index<98,'index folds backward during approach');assert(max.raise<110,'elbow rises to shoulder/head');assert(max.middle<85&&max.ring<85&&max.pinky<85,'free fingers collapse');}}
