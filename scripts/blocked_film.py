"""Timing-drift follow-up: randomized policy blocks bracketed by independent readers."""
import argparse,hashlib,json,os,random,time,platform
from pathlib import Path
import av
from hd_experiment import trial
from offset_baseline import outputs
from shared_decode.selection import fallback_requests,replay_outputs

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 if not hasattr(os,'sched_getaffinity'):p.error('Use the documented Linux container.')
 variants=[v for v in json.loads((a.inputs/'variants.json').read_text()) if v['source']=='bbb.mov']
 rng=random.Random(1112);result=dict(seed=1112,platform=platform.platform(),affinity=sorted(os.sched_getaffinity(0)),av=av.__version__,normalization='policy CPU / arithmetic mean of before and after independent CPU within block; no exclusions',rows=[])
 for v in variants:
  path=a.inputs/v['file']
  with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==v['sha']
  keys={};ref=[]
  with av.open(str(path)) as c:
   for i,f in enumerate(c.decode(video=0)):
    if f.key_frame:keys[i]=f.pts
    if i%4==0:ref.append((f.pts,None))
  n=len(ref);assert n==720 and list(keys)==list(range(0,2880,v['gop']))
  fs=list(range(0,n*4,4));prod=replay_outputs(fs,keys)
  expected={rule:prod+replay_outputs(fallback_requests(6,2,rule,n,4),keys) for rule in ('recent','earliest')}
  expected.update(independent=2*prod,selector=min(expected.values()),offset=outputs(fs,list(range(6,n+6)),v['gop'],2))
  for block in range(3):
   policies=['earliest','recent','offset','selector'];rng.shuffle(policies)
   for order,policy in enumerate(['independent']+policies+['independent']):
    begin=time.perf_counter();r=trial(path,keys,v['gop'],6,policy,ref,False,samples=n);end=time.perf_counter()
    assert r['outputs']==expected[policy]
    result['rows'].append(dict(gop=v['gop'],block=block,order=order,policy=policy,wall=end-begin,midpoint=(begin+end)/2,**r))
    a.output.write_text(json.dumps(result,indent=1)+'\n')
   print(v['gop'],block,flush=True)
 result['complete']=True;a.output.write_text(json.dumps(result,indent=1)+'\n')
if __name__=='__main__':main()
