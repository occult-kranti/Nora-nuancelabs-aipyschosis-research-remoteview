"""Fetch public checkpoints only. Reuse V1 files when checksums match."""
from pathlib import Path
import tempfile,json,shutil,urllib.request,argparse,hashlib
HERE=Path(__file__).resolve().parent
def checksum(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def obtain(directory,repo,files):
    directory.mkdir(parents=True,exist_ok=True)
    for name,wanted in files.items():
        output=directory/name
        if not output.exists():
            with tempfile.TemporaryDirectory(dir=directory) as tmp:
                buf=Path(tmp)/name
                with urllib.request.urlopen('https://huggingface.co/'+repo+'/resolve/main/'+name,timeout=180) as source,buf.open('wb') as dst:
                    shutil.copyfileobj(source,dst,length=1024*1024)
                if checksum(buf)!=wanted:raise ValueError(f'Unexpected version for {repo}/{name}. Use a snapshot matching the recorded digest.')
                buf.rename(output)
        if checksum(output)!=wanted:raise ValueError('Unexpected existing file '+str(output))
        print('Verified',output)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('directory',type=Path)
    args=a.parse_args()
    legacy=json.loads((HERE.parent/'models'/'sources.json').read_text())
    for k,v in legacy.items():obtain(args.directory/k,('google/' if k.startswith('flan') else 'HuggingFaceTB/')+k,v)
    obtain(args.directory/'bge-base-en-v1.5','BAAI/bge-base-en-v1.5',json.loads((HERE/'bge-files.json').read_text()))
    obtain(args.directory,'unsloth/Qwen3.5-2B-GGUF',{'Qwen3.5-2B-Q4_K_M.gguf':'aaf42c8b7c3cab2bf3d69c355048d4a0ee9973d48f16c731c0520ee914699223'})
