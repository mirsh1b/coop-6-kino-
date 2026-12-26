// Radio press/release and carrier noise belong to the authorized audio file,
// but not to the mouth or subtitles. All timestamps are relative to that file.
export function speechWindow(c){const duration=Math.max(0,Number(c?.durationMs)||0);
 const start=Number.isFinite(c?.speechStartMs)?Math.max(0,Math.min(duration,c.speechStartMs)):0;
 const end=Number.isFinite(c?.speechEndMs)?Math.max(start,Math.min(duration,c.speechEndMs)):duration;
 return {start,end};}
export function hasSpeechAt(c,offset){const w=speechWindow(c);return offset>=w.start&&offset<w.end;}
export function spokenAt(cues,time){let last=null,active=null,lastAt=-Infinity,activeAt=-Infinity;
 for(const c of cues||[]){if(!c.text||c.bus==='ambience'||!Number.isFinite(c.atMs))continue;const w=speechWindow(c),start=c.atMs+w.start;
  if(time<start||w.end<=w.start)continue;if(start>=lastAt){last=c;lastAt=start;}if(time<c.atMs+w.end&&start>=activeAt){active=c;activeAt=start;}}
 return {last,active};}

// Articulation from the *already granted* spoken segment and its actual envelope.
// This is an approximate grapheme-to-viseme performance, not forced alignment:
// the authored segment endpoints and the real playing audio offset remain exact.
// Return only four local morph weights; never retain/project/transport line text.
const visemePlans=new WeakMap();
const amount=x=>Math.max(0,Math.min(1,Number.isFinite(x)?x:0));
const ease=x=>{x=amount(x);return x*x*(3-2*x);};
const SILENT=Object.freeze([0,0,0,0]),OPEN=[.78,.025,.02,.08],ROUND=[.46,.63,.03,.015],NARROW=[.31,.72,.035,.01],SPREAD=[.41,.03,.025,.28],CLOSED=[.025,.018,.82,0],LIP=[.16,.06,.36,.065],TEETH=[.23,.09,.13,.16],OTHER=[.34,.075,.09,.09];
function letterPose(ch){
 if(/[аэя]/.test(ch))return [OPEN,1.38];if(/[оё]/.test(ch))return [ROUND,1.34];if(/[ую]/.test(ch))return [NARROW,1.24];if(/[иеы]/.test(ch))return [SPREAD,1.32];
 if(/[пбм]/.test(ch))return [CLOSED,ch==='м'?.94:.64];if(/[фв]/.test(ch))return [LIP,.86];if(/[сзшжщчц]/.test(ch))return [TEETH,.95];
 if(/[а-я]/.test(ch)&&!/[ъь]/.test(ch))return [OTHER,.76];if(ch===' ')return [SILENT,.35];return null;
}
function planFor(c){if(visemePlans.has(c))return visemePlans.get(c);const out=[];
 for(const row of (Array.isArray(c.segments)?c.segments:[]).slice(0,64)){
  const start=Number(row?.atMs),end=Number(row?.endMs);if(!Number.isFinite(start)||!Number.isFinite(end)||end<=start||typeof row.text!=='string')continue;
  const letters=[];let total=0;for(const ch of row.text.toLocaleLowerCase('ru').slice(0,2048)){const v=letterPose(ch);if(!v)continue;letters.push({shape:v[0],at:total+v[1]/2});total+=v[1];}
  if(total>0&&letters.length){for(const v of letters)v.at=start+(end-start)*v.at/total;out.push({start,end,letters});}
 }
 visemePlans.set(c,out);return out;
}
export function speechExpression(c,offsetMs,mouth){const voice=amount(mouth),result={speaker:c.speaker||null,mouth:voice};if(!Array.isArray(c.segments)||!c.segments.length)return result;
 const row=planFor(c).find(x=>offsetMs>=x.start&&offsetMs<x.end);if(!row){result.viseme=SILENT;return result;}
 const a=row.letters;let i=0;while(i+1<a.length&&a[i+1].at<=offsetMs)i++;
 const lo=offsetMs<a[0].at?{at:row.start,shape:SILENT}:a[i],hi=offsetMs<a[0].at?a[0]:(a[i+1]||{at:row.end,shape:SILENT});
 const f=ease((offsetMs-lo.at)/Math.max(1,hi.at-lo.at));const q=lo.shape.map((v,k)=>v+(hi.shape[k]-v)*f);
 // The actual waveform amplitude gates jaw/round/stretch. Closure may be
 // briefly held at a consonant, but the mouth cannot talk through silence.
 const voiced=Math.pow(voice,.72),close=q[2];result.viseme=[amount(q[0]*voiced*(1-.50*close)),amount(q[1]*voiced),amount(close*(.25+.75*voice)),amount(q[3]*voiced)];return result;
}
