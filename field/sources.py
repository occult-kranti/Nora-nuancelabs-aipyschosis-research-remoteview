"""Download only public archival files to a private working directory."""
from pathlib import Path
import hashlib,urllib.request,argparse
FILES={
'gtransform.zip':('https://zenodo.org/records/14165838/files/Transform%20Cleaned%20GK%20Data.zip?download=1','a3f7209b113d3b6f2f9c60db198aa38e3787daf6d504407ed67549556b54439c'),
'fs.jsonl':('https://huggingface.co/datasets/courtnoski/Farsight-SRV-Transcripts/resolve/main/Farsight_SRV_Transcripts.jsonl','8f25ee89c1fe9249760666bda27910cd6a6d21ab749fce6e1f1ad7d6f878ae68'),
'bial.xlsx':('https://ndownloader.figshare.com/files/35959550','7fbc2b5f16a017737dfc86c75174edc07628f5cbf1e0e3d46d4940b40b6f47c3'),
'greg.csv':('https://zenodo.org/records/14165916/files/GregsARVdata2-dates-fixed.csv?download=1','cd4d7a63796d1433de180876f2edb578b70c98c8574859c664a7c4578f7e501a'),
'greg_session.csv':('https://zenodo.org/records/14165838/files/GregK-Session-Data.csv?download=1','d2d22911e27c02ebe2fb0c37425b0a82b6efda35dde65605c48756bbe8bb8dd8')}
def digest(b):return hashlib.sha256(b).hexdigest()
def get(folder,name,download=False):
    p=folder/name
    url,expected=FILES[name]
    if not p.exists() and download:
        folder.mkdir(exist_ok=True,parents=True)
        with urllib.request.urlopen(url,timeout=150) as r: data=r.read()
        if digest(data)!=expected:raise ValueError('Source changed. Obtain the cited snapshot: '+name)
        with p.open('xb') as f:f.write(data)
    if digest(p.read_bytes())!=expected:raise ValueError('Unexpected source bytes: '+name)
    return p
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('private_folder',type=Path);folder=a.parse_args().private_folder
    for f in FILES:print(get(folder,f,True))
