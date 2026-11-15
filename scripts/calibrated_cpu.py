"""Held-out-schedule CPU evaluation of calibrated retention references."""
import argparse
from contextlib import ExitStack
import hashlib,json,os,platform,random,sys,time
from pathlib import Path
import av
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hd_experiment import Reader,verify
from shared_decode.frontier import plan, weighted_plan
from shared_decode.selection import replay_outputs


def trial(path,keys,frames,due,cap,policy,reference,hash_pixels,weight=0.):
    start=time.process_time()
    if policy=='frontier':p=plan(frames,due,list(keys),cap)
    elif policy in ('weighted','lex'):p=weighted_plan(frames,due,list(keys),cap,weight if policy=='weighted' else 1/(len(frames)+1))
    else:p=None
    planning=time.process_time()-start;selected=set(p['retained']) if p else set()
    pool={};hits=0;peak=0;misses=[]
    with ExitStack() as stack:
        fast=Reader(path,stack,keys);slow=None
        for t in range(due[-1]+1):
            if t<len(frames):
                item=fast.read(frames[t]);verify(item,reference[t],hash_pixels)
                if p is not None:
                    if t in selected:pool[t]=item
                elif policy!='independent':
                    pool[t]=item
                    if len(pool)>cap:
                        if policy=='next':victim=max(pool,key=lambda i:(due[i],i))
                        elif policy=='recent':victim=min(pool)
                        elif policy=='cursor':
                            position=slow.position if slow is not None else -1
                            victim=min(pool,key=lambda i:(frames[i]-max(max(k for k in keys if k<=frames[i]),position+1)+1+weight,-due[i],-i))
                        else:victim=min(pool,key=lambda i:(frames[i]-max(k for k in keys if k<=frames[i]),-due[i],-i))
                        del pool[victim]
                assert len(pool)<=cap
                peak=max(peak,len(pool))
            for i,d in enumerate(due):
                if d!=t:continue
                if i in pool:item=pool.pop(i);hits+=1
                else:
                    if slow is None:slow=Reader(path,stack,keys)
                    item=slow.read(frames[i]);misses.append(frames[i])
                verify(item,reference[i],hash_pixels)
        outputs=fast.outputs+(slow.outputs if slow else 0)
        assert outputs==replay_outputs(frames,keys)+replay_outputs(misses,keys)
        if p:assert outputs==replay_outputs(frames,keys)+p['follower_outputs']
        conversion=fast.convert_cpu+(slow.convert_cpu if slow else 0)
    return dict(cpu=time.process_time()-start,planning_cpu=planning,conversion_cpu=conversion,outputs=outputs,hits=hits,peak_slots=peak)


POLICIES=('next','offset','cursor','frontier','lex','weighted')

def schedule(seed):
    rng=random.Random(seed);frames=sorted(rng.sample(range(600),60));due=[]
    for i in range(60):due.append(max(i+rng.randint(1,12),due[-1] if due else 0))
    return frames,due

def main():
    import statistics as st
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('inputs',type=Path);parser.add_argument('output',type=Path);a=parser.parse_args()
    variants=[v for v in json.loads((a.inputs/'variants.json').read_text()) if v['source']!='bbb.mov']
    assert len(variants)==6
    schedules={seed:schedule(seed) for seed in (93000,93001,93002)}
    data=dict(complete=False,design='Three sources; two GOPs; calibration seed 93000; evaluation seeds 93001 and 93002; three bracketed blocks per condition',
      platform=platform.platform(),av=av.__version__,libraries=av.library_versions,affinity=sorted(os.sched_getaffinity(0)),capacity=2,
      calibration_seed=93000,evaluation_seeds=[93001,93002],order_seed=93003,schedules=schedules,variants=variants,
      calibration=[],validation=[],rows=[],source_sha256={})
    for name in ('scripts/calibrated_cpu.py','shared_decode/frontier.py','scripts/hd_experiment.py','shared_decode/selection.py'):
        data['source_sha256'][name]=hashlib.sha256(Path(name).read_bytes()).hexdigest()
    def save():
        tmp=a.output.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=1)+'\n');tmp.replace(a.output)
    order_rng=random.Random(93003)
    for v in variants:
        path=a.inputs/v['file']
        with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==v['sha']
        keys={};reference={seed:{} for seed in schedules}
        maps={seed:{frame:i for i,frame in enumerate(fs)} for seed,(fs,ds) in schedules.items()}
        with av.open(str(path)) as c:
            for i,f in enumerate(c.decode(video=0)):
                assert (f.width,f.height)==(1920,1080)
                if f.key_frame:keys[i]=f.pts
                selected=[seed for seed in schedules if i in maps[seed]]
                if selected:
                    value=(f.pts,hashlib.sha256(f.to_ndarray(format='rgb24')).hexdigest())
                    for seed in selected:reference[seed][maps[seed][i]]=value
        fs,ds=schedules[93000];cal=[]
        for rep in range(2):
            r=trial(path,keys,fs,ds,2,'independent',reference[93000],False)
            alpha=(r['cpu']-r['conversion_cpu'])/r['outputs'];beta=r['conversion_cpu']/(2*len(fs))
            cal.append(dict(rep=rep,alpha=alpha,beta=beta,**r))
        weight=st.median(x['beta'] for x in cal)/st.median(x['alpha'] for x in cal)
        data['calibration'].append(dict(clip=v['source'],gop=v['gop'],weight=weight,records=cal));save()
        for seed in (93001,93002):
            fs,ds=schedules[seed]
            for policy in ('independent',*POLICIES):
                r=trial(path,keys,fs,ds,2,policy,reference[seed],True,weight)
                data['validation'].append(dict(clip=v['source'],gop=v['gop'],seed=seed,policy=policy,pixel_hashes_match=True,weight=weight,**r));save()
            for block in range(3):
                policies=list(POLICIES);order_rng.shuffle(policies)
                for order,policy in enumerate(['independent',*policies,'independent']):
                    r=trial(path,keys,fs,ds,2,policy,reference[seed],False,weight)
                    data['rows'].append(dict(clip=v['source'],gop=v['gop'],seed=seed,block=block,order=order,policy=policy,weight=weight,**r));save()
                print(v['file'],seed,block,len(data['rows']),flush=True)
    data['complete']=True;save()
if __name__=='__main__':main()
