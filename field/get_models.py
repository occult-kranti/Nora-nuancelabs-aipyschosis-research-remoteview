"""Acquire only the two required local encoders. Check each file before use."""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'replication'))
from weights import obtain

if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('directory', type=Path)
    root = cli.parse_args().directory
    smol = 'SmolLM2-135M-Instruct'
    bge = 'bge-base-en-v1.5'
    obtain(root/smol, 'HuggingFaceTB/'+smol,
           json.loads((HERE.parent/'models/sources.json').read_text())[smol])
    obtain(root/bge, 'BAAI/'+bge,
           json.loads((HERE.parent/'replication/bge-files.json').read_text()))
