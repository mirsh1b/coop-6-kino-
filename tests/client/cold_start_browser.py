"""Cold-start regression: real host, complete zero-pose and two browser outputs.
Only the synthetic early tone is used. Network delivery to one synthetic seat
can be held past a real server GO; neither role can press a skip or seek.
"""
import os,sys,time,json
from playwright.sync_api import sync_playwright
from player_browser import host
PROBE='''(()=>{const q=window.__coldTest={starts:[],loads:[],plans:[],recover:[],late:[],frames:[]};let firstDraw=null,firstBeat=null;
const paint=CanvasRenderingContext2D.prototype.fillRect;CanvasRenderingContext2D.prototype.fillRect=function(...args){if(this.canvas.id==='stage'&&firstDraw===null){firstDraw=performance.now();requestAnimationFrame(()=>{firstBeat=performance.now()})}return paint.apply(this,args)};
const play=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...args){q.starts.push({queuedAt:this.context.currentTime,when:args[0],offset:args[1],duration:args[2],wall:Date.now()});return play.apply(this,args)};
const original=window.fetch;window.fetch=async(...args)=>{const body=args[1]?.body?JSON.parse(args[1].body):null;if(body?.type==='loaded')q.loads.push({startReady:!!body.startReady,draw:firstDraw,beat:firstBeat,at:performance.now()});if(body?.startId)q.late.push(body.type);const response=await original(...args);if(!String(args[0]).includes('/api/'))return response;const d=await response.clone().json().catch(()=>({}));if(d.startPlan){q.plans.push(d.startPlan.stage);if(d.startPlan.stage==='go'&&LATE){const wait=d.startPlan.atServerMs+400-Date.now();if(wait>0)await new Promise(r=>setTimeout(r,wait));}}if(d.self?.recovery)q.recover.push([d.self.recovery.fromMs,d.self.recovery.toMs]);return response;};})();'''
def run(late):
 with host(early_shared=True) as (origin,g),sync_playwright() as pw:
  o={'args':['--disable-dev-shm-usage'],'headless':True}
  if os.getenv('P52_BROWSER'):o['executable_path']=os.environ['P52_BROWSER']
  bs=[pw.chromium.launch(**o) for _ in range(2)];pages=[];errors=[]
  try:
   for i,b in enumerate(bs):
    c=b.new_context(viewport={'width':640,'height':360});c.add_init_script(script=PROBE.replace('LATE',str(late and i==1).lower()));p=c.new_page();p.set_default_timeout(16000);p.on('pageerror',lambda e:errors.append(str(e)));p.goto(origin);p.locator('#nick').fill('QA '+str(i));p.locator('.seat').nth(i).click();p.locator('#join').click();pages.append(p)
   for p in pages:p.locator('#choice-sheet').wait_for(state='visible')
   q=[p.evaluate('window.__coldTest') for p in pages];assert not errors,errors
   for row in q:
    assert row['loads'][0]['startReady'] and row['loads'][0]['draw'] is not None and row['loads'][0]['beat'] is not None,row['loads'];assert row['loads'][0]['at']>=row['loads'][0]['beat']>=row['loads'][0]['draw'];assert 'offer' in row['plans'] and 'go' in row['plans'];assert row['starts'] and row['starts'][0]['offset']==0,row['starts']
   lead=q[0]['starts'][0];assert lead['when']-lead['queuedAt']>1.0,lead
   if late:assert not q[0]['recover'] and q[1]['late'] and any(start==0 and end>200 for start,end in q[1]['recover']),q
   else:assert not q[0]['recover'] and not q[1]['recover'] and q[1]['starts'][0]['when']-q[1]['starts'][0]['queuedAt']>1,q
   print(json.dumps({'scenario':'late-peer' if late else 'on-time','twoVisibleFirstFrames':True,'firstSourceOffsets':[x['starts'][0]['offset'] for x in q],'scheduledAheadMs':[round(1000*(x['starts'][0]['when']-x['starts'][0]['queuedAt'])) for x in q], 'recoveryRanges':[x['recover'][:1] for x in q],'bothAtDecision':True,'errors':errors}),flush=True)
  finally:
   for b in bs:b.close()
if __name__=='__main__':run('--late' in sys.argv)
