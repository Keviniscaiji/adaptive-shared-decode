"""Matched persistent-reader comparison on declared irregular ordered requests."""
import argparse
from contextlib import ExitStack
import hashlib
import json
import random
import subprocess
import tempfile
import time
from pathlib import Path
import av
from seek_experiment import Indexed
from shared_decode.selection import replay_outputs


def schedule(seed):
    rng = random.Random(seed)
    frames = sorted(rng.sample(range(48), 12))
    # Ordered follower with variable delay; allow bursts of deliveries on the same tick.
    due = []
    for i in range(len(frames)):
        due.append(max(i + rng.randint(1, 8), due[-1] if due else 0))
    return frames, due


def simulate(frames, due, cap, rule, keys, path=None):
    pool, missed, hits = {}, [], 0
    hashes = [hashlib.sha256(), hashlib.sha256()]
    with ExitStack() as stack:
        fast = Indexed(path, stack, points=keys) if path else None
        slow = None
        for t in range(due[-1]+1):
            if t < len(frames):
                value = fast.read(frames[t]) if fast else None
                if fast:
                    hashes[0].update(str(value[0]).encode()+value[1].tobytes())
                pool[t] = value
                if len(pool) > cap:
                    # For simultaneous uses, the smaller frame index is consumed first.
                    victim = max(pool, key=lambda i: (due[i], i)) if rule=='next' else min(pool)
                    del pool[victim]
            for i, tick in enumerate(due):
                if t != tick:
                    continue
                if i in pool:
                    hits += 1
                    value = pool.pop(i)
                else:
                    missed.append(frames[i])
                    if fast:
                        if slow is None:
                            slow = Indexed(path, stack, points=keys)
                        value = slow.read(frames[i])
                if fast:
                    hashes[1].update(str(value[0]).encode()+value[1].tobytes())
        predicted = replay_outputs(frames, keys)+replay_outputs(missed, keys)
        if fast:
            assert fast.emitted+(slow.emitted if slow else 0)==predicted
        return predicted, hits, [h.hexdigest() for h in hashes]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    manifest=json.loads(Path('benchmarks/retention.json').read_text())['inputs']
    rng=random.Random(731)
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'clip.mp4'
        for name in list(manifest)[:8]:
            source=args.directory/name
            assert hashlib.sha256(source.read_bytes()).hexdigest()==manifest[name]
            for g in (1,8,48):
                subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(source),'-an','-frames:v','48','-vf','scale=320:180','-vsync','0','-c:v','libx264','-threads','1','-g',str(g),'-keyint_min',str(g),'-sc_threshold','0','-bf','0','-pix_fmt','yuv420p',str(path)],check=True)
                with av.open(str(path)) as c:
                    decoded=list(c.decode(video=0))
                    keys={i:f.pts for i,f in enumerate(decoded) if f.key_frame}
                    refs=[(f.pts,f.to_ndarray(format='gray')) for f in decoded]
                cases=[(s,cap,p,r) for s in range(6) for cap in (2,4) for p in ('next','recent','selected') for r in range(3)]
                rng.shuffle(cases)
                for s,cap,p,r in cases:
                    frames,due=schedule(s)
                    expected=hashlib.sha256()
                    for i in frames:
                        pts,gray=refs[i]
                        expected.update(str(pts).encode()+gray.tobytes())
                    start=time.process_time()
                    rule=min(('recent','next'),key=lambda k:simulate(frames,due,cap,k,keys)[0]) if p=='selected' else p
                    work,hits,digests=simulate(frames,due,cap,rule,keys,path)
                    cpu=time.process_time()-start
                    assert digests==[expected.hexdigest()]*2
                    rows.append(dict(clip=name,gop=g,seed=s,cap=cap,policy=p,rep=r,rule=rule,outputs=work,hits=hits,cpu=cpu,digest=digests[0]))
    args.output.write_text(json.dumps(dict(schedules={s:schedule(s) for s in range(6)},rows=rows),separators=(',',':'))+'\n')
if __name__=='__main__':
    main()
