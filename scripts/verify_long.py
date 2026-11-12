"""Audit every archived long-video trial against independent output-count models."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from shared_decode.selection import fallback_requests,replay_outputs
from offset_baseline import outputs

def main():
 d=json.loads(Path('benchmarks/long.json').read_text());assert d['complete']
 assert len(d['rows'])==240 and len(d['validation'])==80
 assert len({(r['clip'],r['gop'],r['frames'],r['policy'],r['rep']) for r in d['rows']})==240
 for r in d['rows']:
  n=r['frames']//4;g=r['gop'];fs=list(range(0,n*4,4));ks=range(0,n*4,g);prod=replay_outputs(fs,ks)
  candidates={p:prod+replay_outputs(fallback_requests(6,2,p,n,4),ks) for p in ('earliest','recent')}
  expected={'independent':2*prod,**candidates,'selector':min(candidates.values()),'offset':outputs(fs,list(range(6,n+6)),g,2)}
  assert r['outputs']==expected[r['policy']],r
  assert 0<=r['planning_cpu']<=r['cpu'] and 0<r['conversion_cpu']<=r['cpu']
  assert r['pool_bytes'] in (0,12441600)
  assert 0<=r['hits']<=n
 assert len({(r['clip'],r['gop'],r['frames'],r['policy']) for r in d['validation']})==80
 for r in d['validation']:assert r['pixel_hashes_match']
 print('240 real-decoder trials match replay models; 80 pixel validations; all conditions and repetitions present.')
 b=json.loads(Path('benchmarks/blocked-film.json').read_text());assert b['complete'] and len(b['rows'])==36
 for g in (8,48):
  for block in range(3):
   rs=[r for r in b['rows'] if r['gop']==g and r['block']==block]
   assert [r['order'] for r in rs]==list(range(6))
   assert rs[0]['policy']==rs[-1]['policy']=='independent'
   assert {r['policy'] for r in rs[1:-1]}=={'earliest','recent','offset','selector'}
   for r in rs:
    reference=next(x for x in d['rows'] if x['clip']=='bbb.mov' and x['gop']==g and x['frames']==2880 and x['policy']==r['policy'])
    assert (r['outputs'],r['hits'],r['pool_bytes'])==(reference['outputs'],reference['hits'],reference['pool_bytes'])
    assert 0<r['conversion_cpu']<=r['cpu']
 print('36 bracketed film trials match the previously pixel-verified outputs, hits and payloads; no blocks excluded.')
if __name__=='__main__':main()
