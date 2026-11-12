"""Rank pixels by distance from the preceding keyframe, breaking ties by next use."""
from pathlib import Path
import json
from shared_decode.selection import replay_outputs

def outputs(frames,due,gop,cap):
    keys=range(0,frames[-1]+1,gop)
    pool=set()
    missing=[]
    for t in range(due[-1]+1):
        if t<len(frames):
            pool.add(t)
            if len(pool)>cap:
                pool.remove(min(pool,key=lambda i:(frames[i]%gop,-due[i],-i)))
        for i,when in enumerate(due):
            if t==when:
                if i not in pool:
                    missing.append(frames[i])
                pool.discard(i)
    return replay_outputs(frames,keys)+replay_outputs(missing,keys)

if __name__=='__main__':
    from next_use import schedule
    original={g:outputs(list(range(0,45,4)),list(range(6,18)),g,2) for g in (1,8,48)}
    rows=json.loads(Path('benchmarks/static-sweep.json').read_text())
    compared=[]
    for r in rows:
        if r['family']=='additional':
            work=outputs(*schedule(r['seed']),r['gop'],r['capacity'])
            compared.append((work,r['best']))
    print(original,'offset vs two-rule selector (lower/tie/higher):',
          sum(x<y for x,y in compared),sum(x==y for x,y in compared),sum(x>y for x,y in compared))
