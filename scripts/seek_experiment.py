"""Controlled GOP ablation on reduced-resolution variants of the measured real clips."""
import argparse
from functools import partial
import hashlib
import json
from pathlib import Path
import random
import subprocess
import tempfile
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from shared_decode.selection import select_rule

import av
from retention import Cursor, trial


class Indexed(Cursor):
    def __init__(self, path, stack, *, points):
        self.c = stack.enter_context(av.open(str(path)))
        self.s = self.c.streams.video[0]
        self.s.thread_count = 1
        self.frames = self.c.decode(video=0)
        self.position = -1
        self.emitted = 0
        self.points = points

    def read(self, target):
        key = max(i for i in self.points if i <= target)
        if key > self.position+1:
            self.c.seek(self.points[key], stream=self.s)
            self.frames = self.c.decode(video=0)
            self.position = key-1
        return super().read(target)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('directory',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    inputs=json.loads(Path('benchmarks/retention.json').read_text())['inputs']
    rng=random.Random(22)
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        for name in list(inputs)[:8]:
            source=args.directory/name
            assert hashlib.sha256(source.read_bytes()).hexdigest()==inputs[name]
            for gop in (1,8,48):
                video=Path(tmp)/'clip.mp4'
                subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-an',
                                '-frames:v','48','-vf','scale=320:180','-vsync','0','-c:v','libx264',
                                '-threads','1','-g',str(gop),'-keyint_min',str(gop),'-sc_threshold','0',
                                '-bf','0','-pix_fmt','yuv420p',str(video)],check=True)
                with av.open(str(video)) as c:
                    points={i:f.pts for i,f in enumerate(c.decode(video=0)) if f.key_frame}
                reference=trial(video,6,0,'independent')['sha']
                cases=[(k,p,r) for r in range(3) for k,p in [(0,'independent'),(2,'recent'),(2,'earliest'),(8,'recent'),(2,'selected')]]
                rng.shuffle(cases)
                for cap,policy,rep in cases:
                    start=time.process_time()
                    rule=select_rule(points,6,cap) if policy=='selected' else policy
                    planning=time.process_time()-start
                    result=trial(video,6,cap,rule,partial(Indexed,points=points))
                    result['cpu'] += planning
                    assert result['sha']==reference
                    rows.append(dict(clip=name,gop=gop,keys=list(points),cap=cap,policy=policy,rule=rule,planning_cpu_s=planning,rep=rep,**result))
    args.output.write_text(json.dumps(rows,indent=1)+'\n')
if __name__=='__main__':
    main()
