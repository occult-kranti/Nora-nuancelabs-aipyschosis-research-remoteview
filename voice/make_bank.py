"""Build local, reusable spoken clips. Frozen outputs are supplied in bank.js.
Use Python 3.12, piper-tts 1.4.1, numpy, scipy and ffmpeg with libmp3lame.
Usage: python make_bank.py /path/to/en_US-ljspeech-medium.onnx
"""
from pathlib import Path
import base64,hashlib,sys,json,subprocess,io,wave
import numpy as np
from scipy.signal import resample_poly
from piper import PiperVoice,SynthesisConfig
src=Path(sys.argv[1])
for p,d in [(src,'6f52a751e2349abe7a76735eb09dc1875298c77ea2342ffd2fef79ff81b87f22'),
            (Path(str(src)+'.json'),'141d612cc0a95ed7efc1ca936b845c2364967f2e9217c5dbfcf69fc4d6c65860')]:
    if hashlib.sha256(p.read_bytes()).hexdigest()!=d: raise ValueError('Model or configuration checksum mismatch')
voice=PiperVoice.load(src)
lines={'prefix':'For a blind visual guessing study, the random code is',
       'Analyze':'Consider several possibilities analytically before choosing your best guess.',
       'Intuitive':'Use your first impression without analyzing or comparing possibilities.',
       'end':'Give one short guess describing visible features of the target without explaining.',
       'test':'Audio check. One, two, three. End of audio check.'}
for i,s in enumerate('zero one two three four five six seven eight nine'.split()):lines[str(i)]=s+'.'
out={}
for k,text in lines.items():
    buf=io.BytesIO()
    with wave.open(buf,'wb') as wav:
        voice.synthesize_wav(text,wav,syn_config=SynthesisConfig(length_scale=1.00 if len(k)>1 else .92))
    with wave.open(io.BytesIO(buf.getvalue()),'rb') as wav:
        hz=wav.getframerate()
        pcm=np.frombuffer(wav.readframes(wav.getnframes()),dtype='<i2').astype(float)
    x=resample_poly(pcm,16000,hz)
    active=np.flatnonzero(abs(x)>190)
    x=x[max(0,active[0]-560):active[-1]+720]
    x*=min(26000/np.max(abs(x)),3300/np.sqrt(np.mean(x**2)))
    pcm=np.rint(x).astype('<i2')
    mp3=subprocess.check_output(['ffmpeg','-nostdin','-loglevel','error','-f','s16le','-ar','16000','-ac','1','-i','pipe:0',
             '-c:a','libmp3lame','-b:a','48k','-f','mp3','pipe:1'],input=pcm.tobytes())
    out[k]=dict(text=text,mp3=base64.b64encode(mp3).decode())
    print(k,len(x)/16000,flush=True)
Path(__file__).with_name('bank.js').write_text('// Offline Piper speech. See voice/README.md for provenance.\nconst spokenBank='+json.dumps(out,sort_keys=True,separators=(',',':'))+';\n')
