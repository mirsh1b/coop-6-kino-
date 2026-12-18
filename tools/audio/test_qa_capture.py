"""isolated fixture; verifies independent page audio, content, timestamps and muxer flush."""
import asyncio,base64,os,shutil,subprocess,tempfile
from pathlib import Path
import numpy as np
from playwright.async_api import async_playwright
async def main():
    hook=Path(__file__).with_name('qa-capture.mjs')
    async with async_playwright() as pw:
        browser=await pw.chromium.launch(executable_path=os.environ.get('P52_CHROMIUM'),headless=True,
                args=['--disable-dev-shm-usage'])
        async def sample(freq):
            c=await browser.new_context();packet=[];p=await c.new_page()
            await p.expose_binding('__p52AudioChunk',lambda _,d: packet.append(d))
            await p.add_init_script(path=hook)
            await p.goto('data:text/html,<button>Start</button><script>window.calledMic=0;'
              'window.seats=[];document.querySelector("button").onclick=()=>null;</script>')
            await p.evaluate('''() => {document.querySelector('button').onclick=() => {
              const ctx=window.actual=new AudioContext(); const g=ctx.createGain();g.gain.value=.2;
              const a=window.ton=ctx.createOscillator();a.type='sine';a.connect(g);g.connect(ctx.destination);
              a.frequency.value=window.f; a.start();window.g=g;
              const other=ctx.createOscillator(), h=ctx.createGain();h.gain.value=.09;other.frequency.value=window.f+119;
              other.connect(h);h.connect(ctx.destination);other.start();window.h=h;};
              if(navigator.mediaDevices) {
              for(const k of ['getUserMedia','getDisplayMedia']) navigator.mediaDevices[k]=()=>{window.calledMic++;throw Error('forbidden');};
              }}''')
            await p.evaluate('(x)=>window.f=x',freq);await p.get_by_role('button').click()
            await p.wait_for_timeout(700)
            await p.evaluate('()=>{window.g.disconnect(actual.destination);window.h.disconnect(actual.destination);}')
            await p.wait_for_timeout(450)
            await p.evaluate('()=>{window.g.connect(actual.destination);window.g.connect(actual.destination);window.h.connect(actual.destination);}')
            await p.wait_for_timeout(650)
            summary=await p.evaluate('()=>window.__p52StopAudio()')
            assert await p.evaluate('()=>window.calledMic')==0
            assert not summary['lost'] and not summary['error'] and summary['graphCount']==1,summary
            assert [x['seq'] for x in packet]==list(range(len(packet)))
            assert packet[0]['kind']=='start' and packet[-1]['kind']=='stop'
            assert len({x['t0EpochMs'] for x in packet})==1
            data=b''.join(base64.b64decode(x['base64']) for x in packet if x['kind']=='chunk')
            w=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','-','-ac','1','-ar','24000','-f','f32le','-'],
                          input=data),dtype='<f4')
            # Detect two distinct tone runs separated by silence on this real PCM stream.
            wins=[w[i:i+480] for i in range(0,len(w)-480,480)]
            active=[np.max(np.abs(v))>.08 for v in wins]; groups=[b for i,b in enumerate(active) if not i or b!=active[i-1]]
            assert groups.count(True)==2, (groups,summary)
            good=np.concatenate([v for v,a in zip(wins,active) if a]);pwr=abs(np.fft.rfft(good*np.hanning(len(good))))
            peak=round(np.argmax(pwr)*24000/len(good));assert abs(peak-freq)<=2, (freq,peak)
            # Check that a second real output is present, and neither of the OTHER page's tones leaks.
            def energy(f):
                hz=np.fft.rfftfreq(len(good),1/24000);return float(np.max(pwr[abs(hz-f)<5]))
            other=740 if freq==440 else 440
            assert .18<energy(freq+119)/energy(freq)<.70
            leakage=20*np.log10(max(1.e-9,energy(other),energy(other+119))/energy(freq))
            assert leakage< -32,(freq,leakage)
            await c.close();return (freq,peak,len(packet),len(w)/24000,round(leakage,1))
        print(await asyncio.gather(sample(440),sample(740)));await browser.close()
if __name__=='__main__':asyncio.run(main())
