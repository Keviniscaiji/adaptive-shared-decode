"""Summarize paired comparisons; do not treat repetitions as independent clips."""
import json
from collections import defaultdict
from statistics import median
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({'font.size':11,'pdf.fonttype':42})
Path('paper/figures').mkdir(parents=True,exist_ok=True)
rows=json.loads(Path('benchmarks/next-use.json').read_text())['rows']
times=defaultdict(list)
outputs={}
for r in rows:
    k=(r['clip'],r['gop'],r['seed'],r['cap'],r['policy'])
    times[k].append(r['cpu'])
    kk=k[1:]
    assert outputs.setdefault(kk,r['outputs'])==r['outputs']
assert len(times)==8*3*6*2*3 and all(len(v)==3 for v in times.values())
clips=sorted({k[0] for k in times})
fig,axes=plt.subplots(1,2,figsize=(6,3.1),layout='constrained')
summary=[]
for x,g in enumerate((1,8,48)):
    reductions=[]; ratios=[]
    for s in range(6):
        for c in (2,4):
            n=outputs[g,s,c,'next']
            reductions.append(100*(1-outputs[g,s,c,'selected']/n))
    for clip in clips:
        ratios.append(median(median(times[clip,g,s,c,'selected'])/median(times[clip,g,s,c,'next']) for s in range(6) for c in (2,4)))
    for ax,values in zip(axes,(reductions,ratios)):
        ax.scatter([x+(i-(len(values)-1)/2)*.032 for i in range(len(values))],values,s=15,color='#367696')
        ax.plot([x-.22,x+.22],[median(values)]*2,lw=2,color='#ac4e28')
    summary.append(dict(gop=g,fewer=sum(v>0 for v in reductions),equal=reductions.count(0),more=sum(v<0 for v in reductions),median_reduction=median(reductions),max_reduction=max(reductions),cpu_median=median(ratios),clip_ratios=ratios))
for ax,ref,lab in zip(axes,(0,1),('Emitted frames saved (%)','Host CPU ratio')):
    ax.axhline(ref,ls=':',color='gray',lw=1)
    ax.set(xticks=range(3),xticklabels=['1','8','48'],xlabel='Keyframe interval',ylabel=lab)
    ax.spines[['top','right']].set_visible(False)
fig.savefig('paper/figures/next-use.pdf')
Path('paper/next-use-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary))
