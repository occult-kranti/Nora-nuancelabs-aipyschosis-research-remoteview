"""Local software tests only. No provider page, microphone hardware or live study.
BROWSER_BIN=/path/to/chromium python voice/test_speech.py [--file-mic]
"""
import argparse, base64, json, os, tempfile, wave
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
app = Path(os.environ.get("LAB_FILE",root/'Blind-Image-Lab.html')).resolve()
opts = {"executable_path":os.environ["BROWSER_BIN"]} if os.environ.get("BROWSER_BIN") else {}
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--file-mic',action='store_true',help='Test local Chromium WAV capture with two dummy prompts')
parser.add_argument('--pulse',action='store_true',help='Use a private software-only PulseAudio server for a byte comparison')
args=parser.parse_args()

def page_for(browser, microphone=False):
    p=browser.new_page(permissions=['microphone'] if microphone else [], accept_downloads=True)
    p.context.set_offline(True)
    p.goto(app.as_uri()+'#record')
    return p

def rendering(browser,folder):
    p=page_for(browser)
    # Fixed demonstration seed is never used for a study.
    report=p.evaluate("""async()=>{
      const set=design(keys,seeded(203055)), hashes=new Set(), seconds=[], cells={};
      let low=1,high=0;
      for(const {mode,id,first} of set){
        let prev;
        for(let i=0;i<2;i++){
          const persona=['Emma','Nora'][first^i], k=persona+' '+mode;
          const raw=await voiceDesk.samples({id,mode,persona,prompt:trialPrompt(id,mode)});
          const h=hex(new Uint8Array(await crypto.subtle.digest('SHA-256',raw.buffer)));
          if(i===1)check(prev===h,'Matched audio differs');
          prev=h; hashes.add(h);cells[k]=(cells[k]||0)+1;
          let energy=0;for(const v of raw){energy+=v*v;high=Math.max(high,Math.abs(v))}
          low=Math.min(low,Math.sqrt(energy/raw.length)/32768);
          seconds.push(raw.length/16000)
        }
      }
      let rejected=false;try{await voiceDesk.samples({id:'123456',mode:'Analyze',prompt:'changed'})}
      catch(e){rejected=true}
      check(rejected&&hashes.size===200&&seconds.length===400&&Object.keys(cells).length===4&&
       Object.values(cells).every(v=>v===100)&&low>.02&&high<32767,'Bad prompt bank or schedule');
      return {dry_run_only:true,seed:203055,cells,distinct:hashes.size,
         matched:200,min_seconds:Math.min(...seconds),max_seconds:Math.max(...seconds),
         total_seconds:seconds.reduce((s,v)=>s+v,0),min_rms:low,peak_16bit:high}
    }""")
    print(json.dumps(report,indent=2),flush=True)
    paths=[]
    for mode in ['Analyze','Intuitive']:
        with p.expect_download() as event:
            p.evaluate("""async mode=>{
              const id='765128',r={id,mode,prompt:trialPrompt(id,mode)};
              save('example.wav',voiceDesk.wav(await voiceDesk.samples(r)))
            }""",mode)
        path=folder/(mode+'.wav')
        event.value.save_as(path)
        paths.append(path)
    # Confirm checkpoint remains unrun, even after downloading a WAV.
    trial=p.evaluate('async()=>(await launch(keys)).roster')
    p.locator('#operator').set_input_files(dict(name='dummy.json',mimeType='application/json',buffer=json.dumps(trial).encode()))
    assert p.locator('#state').input_value()=='unrun'
    assert p.locator('#speakOne').is_disabled()
    with p.expect_download():p.locator('#exportOne').click()
    with p.expect_download() as event:p.locator('#checkpoint').click()
    checkpoint=json.loads(event.value.path().read_text())
    assert len(checkpoint['rows'])==400 and all(r['status']=='unrun' for r in checkpoint['rows'])
    assert not checkpoint['playback']['events']
    print("PASS untouched checkpoint, speak disabled before verification, no inferred delivery",flush=True)
    return paths

def check_input(api,path):
    import numpy as np
    from scipy.signal import correlate
    with wave.open(str(path)) as f:
        assert f.getparams()[:3]==(1,2,16000)
        x=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)
    browser=api.chromium.launch(**opts,ignore_default_args=['--mute-audio'],
        args=['--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture='+str(path)+'%noloop',
              '--autoplay-policy=no-user-gesture-required'])
    try:
        p=page_for(browser,True)
        data=p.evaluate("""async duration=>{
          const ctx=new AudioContext({sampleRate:16000});await ctx.resume();
          const stream=await navigator.mediaDevices.getUserMedia({audio:{
            echoCancellation:false,noiseSuppression:false,autoGainControl:false},video:false});
          const src=ctx.createMediaStreamSource(stream),node=ctx.createScriptProcessor(1024,1,1),v=[];
          node.onaudioprocess=e=>{for(const f of e.inputBuffer.getChannelData(0))v.push(Math.round(32767*f))};
          src.connect(node);node.connect(ctx.destination);
          await new Promise(r=>setTimeout(r,duration+1500));
          stream.getTracks().forEach(t=>t.stop());node.disconnect();await ctx.close();
          return pack64(new Uint8Array(Int16Array.from(v).buffer))
        }""",len(x)/16)
    finally:
        browser.close()
    y=np.frombuffer(base64.b64decode(data),'<i2').astype(float)
    lag=int(correlate(y,x,'full',method='fft').argmax())-len(x)+1
    i=max(0,-lag)
    j=min(len(x),len(y)-lag)
    assert i<=2400 and j>=len(x)-3200, 'Clipped beyond silence margins'
    coeff=float(np.corrcoef(x[i:j],y[i+lag:j+lag])[0,1])
    print(json.dumps(dict(mode=path.stem,input='offline Chromium test WAV',seconds=len(x)/16000,
                          correlation=coeff,lag_samples=lag)),flush=True)
    assert coeff>.94, 'Check capture setup and clipping'

if __name__=='__main__':
    with sync_playwright() as api, tempfile.TemporaryDirectory() as temp:
        browser=api.chromium.launch(**opts)
        paths=rendering(browser,Path(temp))
        browser.close()
        if args.pulse:
            from verify_pulse import verify
            verify(paths)
        if args.file_mic:
            for path in paths:check_input(api,path)
