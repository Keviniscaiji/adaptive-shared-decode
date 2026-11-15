"""Validate the suffix reduction exhaustively and compare held-out trace policies."""
import itertools
import json
from pathlib import Path
import random
import sys
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared_decode.frontier import plan
from shared_decode.selection import replay_outputs


def cost(frames, keys, kept):
    return replay_outputs([f for i,f in enumerate(frames) if i not in kept], keys)


def feasible(kept, due, capacity):
    return all(sum(i <= t <= due[i] for i in kept) <= capacity for t in range(len(due)))


def baseline(frames, due, keys, capacity, policy):
    pool=set();hits=set()
    for t in range(due[-1]+1):
        if t < len(frames):
            pool.add(t)
            if len(pool)>capacity:
                if policy=='recent': victim=min(pool)
                elif policy=='next': victim=max(pool,key=lambda i:(due[i],i))
                else:
                    victim=min(pool,key=lambda i:(frames[i]-max(k for k in keys if k<=frames[i]),-due[i],-i))
                pool.remove(victim)
        for i,d in enumerate(due):
            if d==t:
                if i in pool:hits.add(i)
                pool.discard(i)
    return cost(frames,keys,hits)


def main():
    rng=random.Random(20261114);checks=0
    for n in range(1,13):
        for case in range(25):
            frames=sorted(rng.sample(range(n*5),n));due=[]
            for i in range(n):due.append(max(i+rng.randrange(9),due[-1] if due else 0))
            keys=sorted({0,*rng.sample(range(1,n*5),min(n,n*5-1))})
            cap=rng.randrange(5)
            exact=plan(frames,due,keys,cap)
            brute=min(cost(frames,keys,{i for i,b in enumerate(bits) if b})
                      for bits in itertools.product((0,1),repeat=n)
                      if feasible({i for i,b in enumerate(bits) if b},due,cap))
            assert exact['follower_outputs']==brute
            assert feasible(exact['retained'],due,cap)
            assert cost(frames,keys,exact['retained'])==brute
            checks+=1
    rows=[]
    for seed in range(100):
        rng=random.Random(90000+seed);n=60
        frames=sorted(rng.sample(range(600),n));due=[]
        for i in range(n):due.append(max(i+rng.randint(1,12),due[-1] if due else 0))
        for gop in (8,24,48):
            keys=list(range(0,600,gop))
            for cap in (1,2,4):
                start=time.process_time();p=plan(frames,due,keys,cap);elapsed=time.process_time()-start
                counts={name:baseline(frames,due,keys,cap,name) for name in ('next','recent','offset')}
                assert p['follower_outputs']<=min(counts.values())
                rows.append(dict(seed=90000+seed,gop=gop,capacity=cap,producer_outputs=replay_outputs(frames,keys),
                                 optimal=p['follower_outputs'],**counts,planning_cpu=elapsed,peak_states=p['peak_states']))
    regular=[]
    for n in (12,36,150,720):
        for gop in (8,48):
            fs=list(range(0,4*n,4));ds=list(range(6,n+6));ks=list(range(0,4*n,gop))
            start=time.process_time();p=plan(fs,ds,ks,2);elapsed=time.process_time()-start
            regular.append(dict(samples=n,gop=gop,planning_cpu=elapsed,**p))
    result=dict(status='Exploratory output-count model; no measured decoder CPU benefit established',
                exhaustive_cases=checks,seed=20261114,held_out_seed_start=90000,rows=rows,regular=regular)
    Path('benchmarks/frontier.json').write_text(json.dumps(result,indent=1)+'\n')
    print('Exhaustive checks:',checks,'Held-out model cases:',len(rows))
    for name in ('next','recent','offset'):
        wins=sum(r['optimal']<r[name] for r in rows)
        total=sum(r[name]-r['optimal'] for r in rows)
        print(name,'strict improvements',wins,'/',len(rows),'avoided follower outputs',total)
    print('Regular cases:',[(r['samples'],r['gop'],r['follower_outputs']) for r in regular])

if __name__=='__main__':main()
