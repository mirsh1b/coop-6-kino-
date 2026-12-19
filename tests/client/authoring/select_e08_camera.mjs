// Build-time ONLY. Invoke only after host selection of a span and its actual
// world variant. Player assets contain an optical slice, not this lookup table.
import fs from 'node:fs';import {fileURLToPath} from 'node:url';
const read=s=>JSON.parse(fs.readFileSync(fileURLToPath(new URL(`./e08_take_${s}.json`,import.meta.url)),'utf8')).tracks;
const banks={opening:read('opening'),middle:read('middle'),terminal:read('terminal')};
export function selectBodycam(cam,variant,span){const name=typeof cam==='string'?cam.replace(/^E08\.T01\./,''):'';if(!Object.hasOwn(banks.opening,name))throw Error('Unknown permitted physical camera');const m=/^N(pre|safe|wound|loss)_T(pre|safe|wound|loss)$/.exec(variant);if(!m)throw Error('Unknown observed variant');
 const ranges={S02:[0,45,'opening'],S03:[45,90,'middle'],S04:[90,135,'terminal'],archiveE08:[109,127,'terminal'],archiveE09:[85,90,'middle']};if(!Object.hasOwn(ranges,span))throw Error('Invalid authorized time span');const [lo,hi,part]=ranges[span];if(part==='opening'&&variant!=='Npre_Tpre'||part==='middle'&&m[1]==='pre'||span==='S03'&&m[2]!=='pre'||part==='terminal'&&m[2]==='pre')throw Error('Unsettled or future world state');
 const bank=banks[part][name],d=part==='opening'?bank:part==='middle'?bank.variants[m[1]]:bank.variants[variant];if(!d)throw Error('No matching take');const only=rows=>rows.filter(k=>k[0]>=lo&&k[0]<=hi).map(k=>[...k]);return {version:1,duration:135,clock:'take',camera:only(d.camera),cameraRoll:only(d.cameraRoll)};}
