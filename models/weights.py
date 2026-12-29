"""Fetch and verify the two public, pinned base model file sets for an offline run."""
from pathlib import Path
import argparse,json,hashlib,shutil,urllib.request,tempfile
REPOS={'flan-t5-small':'google','SmolLM2-135M-Instruct':'HuggingFaceTB'}
def checksum(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(root):
    sources=json.loads(Path(__file__).with_name('sources.json').read_text())
    for name,files in sources.items():
        d=root/name
        d.mkdir(parents=True,exist_ok=True)
        for fn,expected in files.items():
            path=d/fn
            if not path.exists():
                url=f'https://huggingface.co/{REPOS[name]}/{name}/resolve/main/{fn}'
                with tempfile.TemporaryDirectory(dir=d) as temp:
                    buf=Path(temp)/fn
                    with urllib.request.urlopen(url,timeout=180) as r,buf.open('wb') as out:
                        shutil.copyfileobj(r,out)
                    if checksum(buf)!=expected:raise ValueError(f'Upstream bytes changed for {name}/{fn}. Use a matching snapshot.')
                    buf.rename(path)
            if checksum(path)!=expected:raise ValueError(f'File mismatch for {path}')
            print('Verified',path)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('model_dir',type=Path)
    main(parser.parse_args().model_dir)
