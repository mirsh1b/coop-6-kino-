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
