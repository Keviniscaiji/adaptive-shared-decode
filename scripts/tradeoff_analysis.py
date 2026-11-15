"""Compute exact surrogate stability boundaries for the evaluated schedules."""
import json,time
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from shared_decode.tradeoff import pareto_plan
from shared_decode.frontier import weighted_plan

def main():
    d=json.loads(Path('benchmarks/calibrated-cpu.json').read_text());assert d['complete']
    rows=[]
    for g in (8,48):
        for seed in d['evaluation_seeds']:
            f,due=d['schedules'][str(seed)];keys=list(range(0,600,g));start=time.process_time()
            p=pareto_plan(f,due,keys,2);elapsed=time.process_time()-start
            base=p['frontier'][0];t=p['stable_until'];evaluations=[]
            for c in [c for c in d['calibration'] if c['gop']==g]:
                weight=c['weight'];q=weighted_plan(f,due,keys,2,weight)
                inside=t is None or weight*t['denominator']<=t['numerator']
                optimal=min(x['outputs']+weight*x['misses'] for x in p['frontier'])
                assert abs(q['objective']-optimal)<1e-8
                if inside:assert abs(base['outputs']+weight*base['misses']-optimal)<1e-8
                evaluations.append(dict(clip=c['clip'],weight=weight,inside_stability_interval=inside,
                  weighted_pair=[q['follower_outputs'],q['misses']]))
            rows.append(dict(gop=g,seed=seed,planning_cpu=elapsed,**p,evaluations=evaluations))
    Path('benchmarks/tradeoff.json').write_text(json.dumps(dict(status='Exact linear-surrogate certificates; not CPU guarantees',rows=rows),indent=1)+'\n')
    print([(r['gop'],r['seed'],r['stable_until']) for r in rows])
    print('Calibrated weights inside:',sum(e['inside_stability_interval'] for r in rows for e in r['evaluations']),'of 12')
if __name__=='__main__':main()
