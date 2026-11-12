"""Real CPU comparison with separate pixel validation and matched duration prefixes."""
import argparse, hashlib, json, os, platform, random, time
from pathlib import Path
import av, numpy as np
from hd_experiment import trial

POLICIES=('independent','earliest','recent','offset','selector')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args()
    if not hasattr(os,'sched_getaffinity'):p.error('Run this benchmark inside the documented Linux container; host macOS timings are a different experiment.')
    variants=json.loads((a.inputs/'variants.json').read_text());rng=random.Random(1111)
    result=dict(platform=platform.platform(),av=av.__version__,numpy=np.__version__,libraries=av.library_versions,affinity=sorted(os.sched_getaffinity(0)),seed=1111,lag=6,stride=4,capacity=2,hash_pixels_in_timing=False,variants=variants,validation=[],rows=[])
    def save():
        tmp=a.output.with_suffix('.tmp');tmp.write_text(json.dumps(result,indent=1)+'\n');tmp.replace(a.output)
    for variant in variants:
        path=a.inputs/variant['file']
        with path.open('rb') as source:
            assert hashlib.file_digest(source,'sha256').hexdigest()==variant['sha']
        keys={};ref=[];count=0
        with av.open(str(path)) as c:
            fps=float(c.streams.video[0].average_rate)
            for i,f in enumerate(c.decode(video=0)):
                assert (f.width,f.height)==(1920,1080)
                if f.key_frame:keys[i]=f.pts
                if i%4==0:ref.append((f.pts,hashlib.sha256(f.to_ndarray(format='rgb24')).hexdigest()))
                count+=1
        assert count==variant['frames'];assert list(keys)==list(range(0,count,variant['gop']))
        expected={}
        for frames in (144,count):
            for policy in POLICIES:
                r=trial(path,keys,variant['gop'],6,policy,ref,True,samples=frames//4)
                expected[frames,policy]=r['outputs']
                result['validation'].append(dict(clip=variant['source'],gop=variant['gop'],frames=frames,policy=policy,outputs=r['outputs'],pixel_hashes_match=True))
        cases=[(frames,policy,rep) for frames in (144,count) for policy in POLICIES for rep in range(3)]
        rng.shuffle(cases)
        for frames,policy,rep in cases:
            start=time.perf_counter()
            r=trial(path,keys,variant['gop'],6,policy,ref,False,samples=frames//4)
            assert r['outputs']==expected[frames,policy]
            result['rows'].append(dict(clip=variant['source'],gop=variant['gop'],frames=frames,duration=frames/fps,fps=fps,policy=policy,rep=rep,wall=time.perf_counter()-start,**r));save()
        print(variant['file'],len(result['rows']),flush=True)
    result['complete']=True;save()
if __name__=='__main__':main()
