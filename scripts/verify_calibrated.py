"""Audit the calibrated experiment without importing a decoder or trusting summaries."""
import hashlib,json,math,statistics as st
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from shared_decode.frontier import plan,weighted_plan
from shared_decode.selection import replay_outputs

POLICIES=('next','offset','cursor','frontier','lex','weighted')

def predicted(frames,due,keys,cap,policy,weight):
    if policy in ('frontier','lex','weighted'):
        p=plan(frames,due,keys,cap) if policy=='frontier' else weighted_plan(frames,due,keys,cap,weight if policy=='weighted' else 1/(len(frames)+1))
        return replay_outputs(frames,keys)+p['follower_outputs'],len(p['retained'])
    pool=set();misses=[];hits=0;cursor=-1
    for t in range(due[-1]+1):
        if t<len(frames) and policy!='independent':
            pool.add(t)
            if len(pool)>cap:
                if policy=='next':victim=max(pool,key=lambda i:(due[i],i))
                elif policy=='offset':victim=min(pool,key=lambda i:(frames[i]-max(k for k in keys if k<=frames[i]),-due[i],-i))
                elif policy=='cursor':victim=min(pool,key=lambda i:(frames[i]-max(max(k for k in keys if k<=frames[i]),cursor+1)+1+weight,-due[i],-i))
                else:raise ValueError(policy)
                pool.remove(victim)
        for i,d in enumerate(due):
            if d!=t:continue
            if i in pool:hits+=1;pool.remove(i)
            else:misses.append(frames[i]);cursor=frames[i]
    return replay_outputs(frames,keys)+replay_outputs(misses,keys),hits


def verify(data):
    assert data['complete'] and len(data['rows'])==288 and len(data['validation'])==84 and len(data['calibration'])==6
    assert data['calibration_seed'] not in data['evaluation_seeds']
    assert len({(r['clip'],r['gop'],r['seed'],r['block'],r['order']) for r in data['rows']})==288
    assert len({(r['clip'],r['gop'],r['seed'],r['policy']) for r in data['validation']})==84
    for name,digest in data['source_sha256'].items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest,name
    for c in data['calibration']:
        assert len(c['records'])==2
        for r in c['records']:
            assert r['alpha']>0 and r['beta']>0
            assert math.isclose(r['alpha'],(r['cpu']-r['conversion_cpu'])/r['outputs'])
            assert math.isclose(r['beta'],r['conversion_cpu']/120)
        weight=st.median(r['beta'] for r in c['records'])/st.median(r['alpha'] for r in c['records'])
        assert math.isclose(weight,c['weight'])
        for seed in data['evaluation_seeds']:
            fs,ds=data['schedules'][str(seed)];keys=list(range(0,600,c['gop']))
            for policy in ('independent',*POLICIES):
                expected=predicted(fs,ds,keys,2,policy,weight)
                rows=[r for r in data['rows']+data['validation'] if (r['clip'],r['gop'],r['seed'],r['policy'])==(c['clip'],c['gop'],seed,policy)]
                assert len(rows)==(7 if policy=='independent' else 4)
                for r in rows:
                    assert (r['outputs'],r['hits'])==expected,(c['clip'],seed,policy,r,expected)
                    assert 0<=r['planning_cpu']<=r['cpu'] and 0<r['conversion_cpu']<=r['cpu'] and 0<=r['peak_slots']<=2
                    if 'pixel_hashes_match' in r:assert r['pixel_hashes_match']
            for b in range(3):
                rows=[r for r in data['rows'] if (r['clip'],r['gop'],r['seed'],r['block'])==(c['clip'],c['gop'],seed,b)]
                assert [r['order'] for r in rows]==list(range(8))
                assert rows[0]['policy']==rows[-1]['policy']=='independent'
                assert {r['policy'] for r in rows[1:-1]}==set(POLICIES)
    return True

if __name__=='__main__':
    verify(json.loads(Path('benchmarks/calibrated-cpu.json').read_text()))
    print('PASS: 288 timed runs, 84 pixel validations, 12 calibration probes, all modeled outputs/hits, block structure and source hashes.')
