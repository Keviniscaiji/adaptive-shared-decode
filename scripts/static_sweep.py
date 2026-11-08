"""Evaluate the one-comparison rule against the two-candidate frame oracle."""
import json
from itertools import product
from pathlib import Path
from next_use import schedule, simulate
from hd_experiment import static_rule

def evaluate(frames, due, capacity, gop, lag, step):
    keys = range(0, frames[-1]+1, gop)
    outputs = {rule: simulate(frames, due, capacity, rule, keys)[0]
               for rule in ('recent','next')}
    choice = 'recent' if static_rule(gop, lag, step) == 'recent' else 'next'
    return dict(capacity=capacity, gop=gop, lag=lag, step=step, rule=choice,
                outputs=outputs[choice], best=min(outputs.values()), **outputs)

def main():
    rows = []
    for gop, lag, step, capacity in product((1,4,8,16,24,32,48), (1,2,4,6,8), (1,2,4,8), (2,4)):
        frames = [i*step for i in range(36)]
        due = [i+lag for i in range(36)]
        rows.append(dict(family='regular', **evaluate(frames,due,capacity,gop,lag,step)))
    for seed in range(134):
        frames, due = schedule(seed)
        for gop, capacity in product((1,8,48),(2,4)):
            # Nominal metadata shared by all traces. No observation of realized lag or step.
            rows.append(dict(family='original' if seed < 6 else 'additional',seed=seed,
                             **evaluate(frames,due,capacity,gop,5,4)))
    Path('benchmarks/static-sweep.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
    for name in ('regular','original','additional'):
        group = [r for r in rows if r['family']==name]
        print(name,len(group),sum(r['outputs']==r['best'] for r in group),
              sum(r['outputs'] for r in group),sum(r['best'] for r in group))
if __name__=='__main__':
    main()
