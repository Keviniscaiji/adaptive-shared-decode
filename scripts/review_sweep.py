"""Compare two same-tick orders and three thresholds on longer irregular schedules."""
from itertools import product
from pathlib import Path
from random import Random
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from shared_decode.selection import replay_outputs

def misses(frames, due, cap, recent, read_first):
    pool, missing = set(), []
    for t in range(due[-1]+1):
        def produce():
            if t < len(frames):
                if recent and len(pool)==cap:
                    pool.remove(min(pool))
                if len(pool)<cap:
                    pool.add(t)
        if not read_first:
            produce()
        for i,when in enumerate(due):
            if when==t:
                if i not in pool:
                    missing.append(frames[i])
                pool.discard(i)
        if read_first:
            produce()
    return missing

def main():
    rows=[]
    for seed,lag,step,cap in product(range(32),(2,6,10),(2,4,8),(2,4)):
        rng=Random(seed)
        frames=[0]
        for _ in range(59):
            frames.append(frames[-1]+rng.randint(1,2*step-1))
        due=[]
        for i in range(60):
            due.append(max(i+rng.randint(1,2*lag-1),due[-1] if due else 0))
        for read_first in (False,True):
            missed=[misses(frames,due,cap,recent,read_first) for recent in (False,True)]
            for g in (8,16,24,32,48):
                keys=range(0,frames[-1]+1,g)
                counts=[replay_outputs(frames,keys)+replay_outputs(m,keys) for m in missed]
                rows.append(dict(seed=seed,lag=lag,step=step,cap=cap,gop=g,read_first=read_first,
                                 earliest=counts[0],recent=counts[1]))
    result={}
    for read_first in (False,True):
        group=[r for r in rows if r['read_first']==read_first]
        contested=[r for r in group if r['earliest']!=r['recent']]
        stats={}
        for name in ('static','capacity','gop_only'):
            correct=extra=0
            for r in contested:
                threshold={'static':r['lag']*r['step'],'capacity':max(1,r['lag']-r['cap']+1)*r['step'],'gop_only':20}[name]
                cost=r['recent' if r['gop']>threshold else 'earliest']
                best=min(r['recent'],r['earliest'])
                correct+=cost==best
                extra+=cost-best
            stats[name]=dict(matches=correct,excess_frames=extra)
        result[str(read_first)]=dict(conditions=len(group),contested=len(contested),rules=stats)
    Path('benchmarks/review-sweep.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
if __name__=='__main__':
    main()
