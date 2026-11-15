"""Audit archived exploratory exact-planner and real-decoder pilot records."""
import json
from pathlib import Path
import statistics as st
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from shared_decode.frontier import plan
from shared_decode.selection import replay_outputs
from frontier_experiment import baseline,feasible,cost

m=json.loads(Path('benchmarks/frontier.json').read_text())
assert m['exhaustive_cases']==300 and len(m['rows'])==900
assert len({(r['seed'],r['gop'],r['capacity']) for r in m['rows']})==900
for r in m['rows']:assert r['optimal']<=min(r[p] for p in ('next','recent','offset'))
d=json.loads(Path('benchmarks/frontier-cpu.json').read_text())
assert d['complete'] and len(d['validation'])==10 and len(d['rows'])==36
assert len({(r['gop'],r['policy']) for r in d['validation']})==10
for g in (8,48):
 fs=d['frames'];due=d['due'];ks=list(range(0,600,g));p=plan(fs,due,ks,d['capacity']);producer=replay_outputs(fs,ks)
 assert feasible(p['retained'],due,d['capacity']) and cost(fs,ks,p['retained'])==p['follower_outputs']
 expected={'independent':2*producer,'frontier':producer+p['follower_outputs']}
 expected.update({name:producer+baseline(fs,due,ks,d['capacity'],name) for name in ('next','recent','offset')})
 for r in [r for r in d['validation']+d['rows'] if r['gop']==g]:
  assert r['outputs']==expected[r['policy']]
  assert 0<=r['planning_cpu']<=r['cpu'] and 0<=r['peak_slots']<=d['capacity']
 for r in d['validation']:assert r['pixel_hashes_match']
 for b in range(3):
  rows=[r for r in d['rows'] if r['gop']==g and r['block']==b]
  assert [r['order'] for r in rows]==list(range(6))
  assert rows[0]['policy']==rows[-1]['policy']=='independent'
  assert {r['policy'] for r in rows[1:-1]}=={'next','recent','offset','frontier'}
 ratios={name:[] for name in ('next','recent','offset','frontier')}
 for r in [r for r in d['rows'] if r['gop']==g and r['policy']!='independent']:
  anchor=st.mean(x['cpu'] for x in d['rows'] if x['gop']==g and x['block']==r['block'] and x['policy']=='independent')
  ratios[r['policy']].append(r['cpu']/anchor)
 print('GOP',g,'median bracket-normalized CPU:',{k:round(st.median(v),4) for k,v in ratios.items()})
print('900 model records, 10 pixel validations and 36 timed records pass structural/count checks.')
