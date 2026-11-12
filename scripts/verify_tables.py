"""Check published long-video tables directly against raw per-trial records."""
import json,statistics as st
from pathlib import Path
rows=json.loads(Path('benchmarks/long.json').read_text())['rows'];count=0
for line in Path('paper/long-measurements.tex').read_text().splitlines():
 if not line.startswith(('Natural &','Film &')):continue
 fields=[v.strip() for v in line.rstrip().removesuffix('\\\\').split('&')]
 family,frames,g=fields[:3];frames,g=int(frames),int(g)
 selected=[r for r in rows if r['frames']==frames and r['gop']==g and ((r['clip']=='bbb.mov')==(family=='Film'))]
 clips=sorted({r['clip'] for r in selected});expected=[]
 for p in ('earliest','recent','offset','selector'):
  ratios=[]
  for c in clips:
   t=lambda policy:st.median(r['cpu'] for r in selected if r['clip']==c and r['policy']==policy)
   ratios.append(t(p)/t('independent'))
  expected.append(f'{st.median(ratios):.3f}')
 assert fields[3:]==expected,(fields,expected);count+=1
assert count==8
rows=json.loads(Path('benchmarks/blocked-film.json').read_text())['rows'];count=0
for line in Path('paper/blocked-measurements.tex').read_text().splitlines():
 if not line.startswith(('8 &','48 &')):continue
 fields=[v.strip() for v in line.rstrip().removesuffix('\\\\').split('&')];g=int(fields[0]);ratios={p:[] for p in ('earliest','recent','offset','selector')};drifts=[]
 for b in range(3):
  rs=[r for r in rows if r['gop']==g and r['block']==b];a=[r['cpu'] for r in rs if r['policy']=='independent'];drifts.append(max(a)/min(a)-1)
  for p in ratios:ratios[p].append(next(r['cpu'] for r in rs if r['policy']==p)/st.mean(a))
 expected=[f'{st.median(v):.3f}' for v in ratios.values()]+[f'{100*max(drifts):.1f}'+r'\%']
 assert fields[1:]==expected,(fields,expected);count+=1
assert count==2
print('Both published tables match raw-trial medians, normalization, rounding and drift values.')
