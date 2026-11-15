"""Validate a conversion-aware offline reference, without claiming CPU optimality."""
import itertools,json,random,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from shared_decode.frontier import plan,weighted_plan
from frontier_experiment import feasible,cost,baseline

rng=random.Random(20261115);checked=0;witness=None
for n in range(1,11):
 for case in range(20):
  frames=sorted(rng.sample(range(5*n),n));due=[]
  for i in range(n):due.append(max(i+rng.randint(0,8),due[-1] if due else 0))
  keys=sorted({0,*rng.sample(range(1,5*n),min(n,5*n-1))});cap=rng.randrange(4)
  subsets=[{i for i,b in enumerate(bits) if b} for bits in itertools.product((0,1),repeat=n)]
  subsets=[x for x in subsets if feasible(x,due,cap)]
  for weight in (0,1,4,16):
   p=weighted_plan(frames,due,keys,cap,weight)
   best=min(cost(frames,keys,x)+weight*(n-len(x)) for x in subsets)
   assert p['objective']==best
   assert feasible(p['retained'],due,cap)
   assert p['follower_outputs']==cost(frames,keys,p['retained'])
   if weight==0:assert p['follower_outputs']==plan(frames,due,keys,cap)['follower_outputs']
   checked+=1
   suffix=plan(frames,due,keys,cap)
   if witness is None and weight>0 and p['objective']<suffix['follower_outputs']+weight*(n-len(suffix['retained'])):
    witness=dict(frames=frames,due=due,keys=keys,capacity=cap,weight=weight,weighted=p,suffix=suffix)
rows=[]
for seed in range(92000,92020):
 rng=random.Random(seed);frames=sorted(rng.sample(range(600),60));due=[]
 for i in range(60):due.append(max(i+rng.randint(1,12),due[-1] if due else 0))
 for g in (8,48):
  keys=list(range(0,600,g));suffix=plan(frames,due,keys,2)
  for weight in (0,1,4,16):
   start=time.process_time();p=weighted_plan(frames,due,keys,2,weight);elapsed=time.process_time()-start
   rows.append(dict(seed=seed,gop=g,weight=weight,planning_cpu=elapsed,**p,
     suffix_objective=suffix['follower_outputs']+weight*(60-len(suffix['retained']))))
r=dict(status='Exact linear-surrogate reference; weights are synthetic, not fitted CPU costs',exhaustive_cases=checked,witness=witness,rows=rows)
Path('benchmarks/weighted-frontier.json').write_text(json.dumps(r,indent=1)+'\n')
print('Exhaustive weighted cases:',checked,'Sensitivity cases:',len(rows))
print('Witness:',witness)
print('Strict improvement over suffix-only:',sum(x['objective']<x['suffix_objective'] for x in rows))
