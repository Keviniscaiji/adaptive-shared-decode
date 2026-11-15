"""Exact nondominated output/miss pairs and conversion-weight stability intervals.

This is classical multiobjective dynamic programming for the declared retention
model. No priority claim for Pareto optimization or parametric sensitivity is made.
"""
from bisect import bisect_right
from fractions import Fraction


def pareto_plan(frames,due,keys,capacity):
    """Enumerate nondominated (follower outputs, misses) pairs with witnesses."""
    if (not frames or len(frames)!=len(due) or capacity<0 or
        frames!=sorted(set(frames)) or due!=sorted(due) or
        any(d<i for i,d in enumerate(due)) or not keys or
        keys!=sorted(set(keys)) or keys[0]>frames[0]):
        raise ValueError('Invalid ordered trace, keyframes or capacity')
    # State: outstanding releases, last miss, total misses -> (outputs, hits).
    states={((),-1,0):(0,())};previous_key=None;peak=1
    for i,frame in enumerate(frames):
        key=keys[bisect_right(keys,frame)-1];normalized={}
        for (releases,last,misses),value in states.items():
            state=(tuple(d for d in releases if d>=i),key-1 if key!=previous_key else last,misses)
            if state not in normalized or value[0]<normalized[state][0]:normalized[state]=value
        updated={}
        for (releases,last,misses),(outputs,kept) in normalized.items():
            choices=[((releases,frame,misses+1),(outputs+frame-last,kept))]
            if len(releases)<capacity:
                choices.append(((tuple(sorted((*releases,due[i]))),last,misses),(outputs,kept+(i,))))
            for state,value in choices:
                if state not in updated or value[0]<updated[state][0]:updated[state]=value
        states=updated;previous_key=key;peak=max(peak,len(states))
    by_misses={}
    for (_,_,misses),(outputs,kept) in states.items():
        if misses not in by_misses or outputs<by_misses[misses][0]:by_misses[misses]=(outputs,kept)
    candidates=[dict(outputs=o,misses=m,retained=list(k)) for m,(o,k) in by_misses.items()]
    frontier=[p for p in candidates if not any(q['outputs']<=p['outputs'] and q['misses']<=p['misses'] and
                  (q['outputs'],q['misses'])!=(p['outputs'],p['misses']) for q in candidates)]
    frontier.sort(key=lambda p:(p['outputs'],p['misses']))
    best=frontier[0];thresholds=[Fraction(p['outputs']-best['outputs'],best['misses']-p['misses']) for p in frontier[1:]]
    threshold=min(thresholds) if thresholds else None
    return dict(frontier=frontier,peak_states=peak,
                stable_until=None if threshold is None else dict(numerator=threshold.numerator,denominator=threshold.denominator))
