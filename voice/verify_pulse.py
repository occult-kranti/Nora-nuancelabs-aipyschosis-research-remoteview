"""Test only isolated software audio. Requires PulseAudio, pactl, paplay, parec and numpy.
This creates a new local server with no hardware modules. No actual calls or devices.
"""
from pathlib import Path
import os, socket, tempfile, time, wave, subprocess
import numpy as np
from scipy.signal import correlate

def verify(files):
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)
        # A short-lived cookie-authenticated endpoint bound solely to IPv4 loopback.
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0))
            port=sock.getsockname()[1]
        env=dict(os.environ,XDG_RUNTIME_DIR=work,PULSE_RUNTIME_PATH=work,
                 PULSE_SERVER=f'tcp:127.0.0.1:{port}',PULSE_COOKIE=str(path/'cookie'))
        (path/'cookie').write_bytes(os.urandom(256))
        args=['pulseaudio','-n','--daemonize=no','--use-pid-file=no','--exit-idle-time=-1','--log-level=error',
              '-L',f'module-native-protocol-tcp listen=127.0.0.1 port={port} auth-cookie={path}/cookie',
              '-L','module-null-sink sink_name=LabOut rate=16000 channels=1',
              '-L','module-remap-source master=LabOut.monitor source_name=BlindLabMic']
        server=subprocess.Popen(args,env=env)
        try:
            time.sleep(1.5)
            if server.poll() is not None:raise RuntimeError('Isolated server unavailable')
            subprocess.run(['pactl','list','short','sources'],env=env,check=True,timeout=5)
            for file in files:record(file,env,path)
        finally:
            server.terminate();server.wait(timeout=6)

def record(file,env,path):
    with wave.open(str(file)) as w:
        assert w.getparams()[:3]==(1,2,16000)
        x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)
    raw=path/'capture.pcm'
    with raw.open('wb') as out:
        p=subprocess.Popen(['parec','-d','BlindLabMic','--format=s16le','--rate=16000',
                            '--channels=1','--latency-msec=1800','--raw'],env=env,stdout=out)
        try:
            time.sleep(4.5)
            subprocess.run(['paplay','--device=LabOut','--latency-msec=1800',str(file)],env=env,check=True,timeout=35)
            time.sleep(4.0)
        finally:
            p.terminate();p.wait(timeout=4)
    y=np.fromfile(raw,dtype='<i2').astype(float)
    if len(y)<len(x):raise ValueError('Incomplete mic audio')
    lag=int(correlate(y,x,mode='valid',method='fft').argmax())
    z=y[lag:lag+len(x)]
    print(file.stem,'samples',len(x),'correlation',float(np.corrcoef(x,z)[0,1]),flush=True)
    if not np.array_equal(x,z):raise ValueError('Loopback PCM differs from input')
