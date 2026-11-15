"""Exploratory CPU pilot for offline GOP-suffix retention on irregular requests."""
import argparse
from contextlib import ExitStack
import hashlib,json,os,platform,random,sys,time
from pathlib import Path
import av
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hd_experiment import Reader,verify
from shared_decode.frontier import plan
from shared_decode.selection import replay_outputs


def trial(path,keys,frames,due,cap,policy,reference,hash_pixels):
    start=time.process_time();p=plan(frames,due,list(keys),cap) if policy=='frontier' else None
    planning=time.process_time()-start;selected=set(p['retained']) if p else set()
    pool={};hits=0;peak=0;misses=[]
    with ExitStack() as stack:
        fast=Reader(path,stack,keys);slow=None
        for t in range(due[-1]+1):
            if t<len(frames):
                item=fast.read(frames[t]);verify(item,reference[t],hash_pixels)
                if policy=='frontier':
                    if t in selected:pool[t]=item
                elif policy!='independent':
                    pool[t]=item
                    if len(pool)>cap:
                        if policy=='next':victim=max(pool,key=lambda i:(due[i],i))
                        elif policy=='recent':victim=min(pool)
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


def main():
    parser=argparse.ArgumentParser();parser.add_argument('inputs',type=Path);parser.add_argument('output',type=Path);a=parser.parse_args()
    rng=random.Random(91000);frames=sorted(rng.sample(range(600),60));due=[]
    for i in range(60):due.append(max(i+rng.randint(1,12),due[-1] if due else 0))
    variants=[v for v in json.loads((a.inputs/'variants.json').read_text()) if v['source']=='video_2900.mp4']
    assert len(variants)==2
    data=dict(status='Exploratory single-source irregular-trace pilot',platform=platform.platform(),av=av.__version__,libraries=av.library_versions,
              affinity=sorted(os.sched_getaffinity(0)),frames=frames,due=due,capacity=2,schedule_seed=91000,order_seed=91001,validation=[],rows=[],variants=variants)
    def save():a.output.write_text(json.dumps(data,indent=1)+'\n')
    order_rng=random.Random(91001)
    for v in variants:
        path=a.inputs/v['file']
        with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==v['sha']
        keys={};ref={}
        with av.open(str(path)) as c:
            for i,f in enumerate(c.decode(video=0)):
                if f.key_frame:keys[i]=f.pts
                if i in frames:ref[frames.index(i)]=(f.pts,hashlib.sha256(f.to_ndarray(format='rgb24')).hexdigest())
        for policy in ('independent','next','recent','offset','frontier'):
            r=trial(path,keys,frames,due,2,policy,ref,True)
            data['validation'].append(dict(gop=v['gop'],policy=policy,pixel_hashes_match=True,**r));save()
        for block in range(3):
            policies=['next','recent','offset','frontier'];order_rng.shuffle(policies)
            for order,policy in enumerate(['independent',*policies,'independent']):
                r=trial(path,keys,frames,due,2,policy,ref,False)
                data['rows'].append(dict(gop=v['gop'],block=block,order=order,policy=policy,**r));save()
            print(v['file'],block,flush=True)
    data['complete']=True;save()
if __name__=='__main__':main()
