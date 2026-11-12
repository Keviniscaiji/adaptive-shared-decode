"""Re-encode contiguous native 1080p sources; never loop or concatenate clips."""
import argparse, hashlib, json, subprocess
from pathlib import Path

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(2**20), b''): h.update(block)
    return h.hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('perception',type=Path);p.add_argument('bbb',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    manifest=json.loads(Path('benchmarks/retention.json').read_text())['inputs']
    sources=[(a.perception/n,600,manifest[n]) for n in list(manifest)[:3]]+[(a.bbb,2880,sha(a.bbb))]
    records=[]
    for source,frames,digest in sources:
        assert sha(source)==digest
        for gop in (8,48):
            dest=a.output/f'{source.stem}-g{gop}-long.mp4'
            cmd=['ffmpeg','-v','error','-y','-i',str(source),'-an','-frames:v',str(frames),'-c:v','libx264','-preset','veryfast','-threads','2','-g',str(gop),'-keyint_min',str(gop),'-sc_threshold','0','-bf','0','-pix_fmt','yuv420p',str(dest)]
            subprocess.run(cmd,check=True)
            records.append(dict(file=dest.name,source=source.name,source_sha=digest,sha=sha(dest),frames=frames,gop=gop,command=cmd))
            print(dest.name,flush=True)
    (a.output/'variants.json').write_text(json.dumps(records,indent=2)+'\n')
if __name__=='__main__':main()
