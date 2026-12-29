"""Compare an independently generated directory to the reference run."""
from pathlib import Path
from hashlib import sha256
import argparse

def hashes(path):
    if not path.is_dir():
        raise NotADirectoryError(path)
    return {p.name: sha256(p.read_bytes()).hexdigest() for p in path.iterdir() if p.is_file()}

if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('run',type=Path)
    ref = hashes(Path(__file__).resolve().parent/'run')
    actual = hashes(cli.parse_args().run)
    errors = [k for k in sorted(ref.keys() | actual.keys()) if ref.get(k) != actual.get(k)]
    if not ref or errors:
        raise SystemExit('Missing, extra or changed files: ' + ', '.join(errors))
    print(f'{len(ref)} result files matched byte for byte.')
