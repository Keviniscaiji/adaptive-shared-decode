"""Encode controlled GOPs from the first three native 1080p manifest clips."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

def prepare(source, target):
    manifest = json.loads(Path('benchmarks/retention.json').read_text())['inputs']
    target.mkdir(exist_ok=True, parents=True)
    records = []
    for name in list(manifest)[:3]:
        path = source / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest[name]
        for gop in (8, 48):
            output = target / f'{path.stem}-g{gop}.mp4'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(path), '-an',
                            '-frames:v', '144', '-c:v', 'libx264', '-preset', 'veryfast',
                            '-threads', '2', '-g', str(gop), '-keyint_min', str(gop),
                            '-sc_threshold', '0', '-bf', '0', '-pix_fmt', 'yuv420p',
                            str(output)], check=True)
            records.append(dict(file=output.name, source=name, source_sha=manifest[name],
                                sha=hashlib.sha256(output.read_bytes()).hexdigest(), gop=gop))
    (target/'variants.json').write_text(json.dumps(records))
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('target', type=Path)
    args = parser.parse_args()
    prepare(args.source, args.target)
