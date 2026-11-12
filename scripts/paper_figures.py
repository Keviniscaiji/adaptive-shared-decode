"""Build vector figures and paired clip-bootstrap summaries from measured trials."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
out = root/'paper/figures'
out.mkdir(exist_ok=True, parents=True)
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,
                     'pdf.fonttype':42,'font.family':'DejaVu Sans'})
colors=['#343c47','#197b80','#cb663c']
window=json.loads((root/'benchmarks/window-trials.json').read_text())['trials']
fig,axes=plt.subplots(1,2,figsize=(6,3.3))
modes=['independent','fixed15','fixed30','fixed60','adaptive']
for case,color in zip(['burst','urgent_then_late','separated'],colors):
    for ax,field in zip(axes,['decoder_cpu_s','seconds']):
        groups=[[1000*r[field] for r in window if r['mode']==m and r['case']==case] for m in modes]
        y=np.median(groups,axis=1)
        ax.plot(y,'o-',label=case.replace('_',' '),color=color)
        ax.set_xticks(range(5),['Ind.','15','30','60','Slack'])
        ax.set_xlabel('Policy\n(fixed windows in ms)')
        ax.set_ylabel('Decoder CPU (ms)' if field=='decoder_cpu_s' else 'Completion time (ms)')
fig.legend(*axes[0].get_legend_handles_labels(),frameon=False,fontsize=10.5,loc='upper center',ncol=3)
fig.tight_layout(rect=(0,0,1,.88))
fig.savefig(out/'window.pdf')
plt.close(fig)

data=json.loads((root/'benchmarks/retention.json').read_text())
rows=data['rows']
clips=sorted(data['inputs'])
summary={}
fig,axes=plt.subplots(1,2,figsize=(6,3.6),layout='constrained')
labels=['Ind.','Recent/2','Earliest/2','Recent/8','Earliest/8']
for ax,lag in zip(axes,[1,6]):
    cpu0={}
    for i,(policy,cap) in enumerate([('independent',0),('recent',2),('earliest',2),('recent',8),('earliest',8)]):
        a=[r for r in rows if (r['lag'],r['cap'],r['policy'])==(lag,cap,policy)]
        vec=[]
        for clip in clips:
            t=np.median([r['cpu'] for r in a if r['clip']==clip])
            if not cap: cpu0[clip]=t
            vec.append(t/cpu0[clip])
        rng=np.random.default_rng(87)
        ci=np.percentile(np.median(rng.choice(vec,(10000,len(vec))),axis=1),[2.5,97.5])
        y=np.median(vec)
        ax.errorbar(i,y,yerr=[[y-ci[0]],[ci[1]-y]],fmt='o',color=colors[bool(cap)+int(policy=='earliest')])
        summary[f'{lag}-{policy}-{cap}']=dict(ratio=y,ci=ci.tolist(),hits=np.median([r['hits'] for r in a]),
                                             decoded=np.median([r['decoded'] for r in a]))
    ax.axhline(1,color='#aaa',lw=.8)
    ax.set_xticks(range(5),labels,rotation=45,ha='right'); ax.set_title(f'Lag: {lag} sampled step(s)')
    ax.set_ylabel('CPU / paired independent CPU')
fig.savefig(out/'retention.pdf')
plt.close(fig)
fig,ax=plt.subplots(figsize=(6,2.7),layout='constrained')
for i,k in enumerate(['6-independent-0','6-recent-2','6-earliest-2','6-recent-8','6-earliest-8']):
    v=summary[k]
    ax.bar(i,v['decoded'],color='#197b80')
    ax.text(i,v['decoded']+1,f"{int(v['hits'])}/12 hits",ha='center',fontsize=10.5)
ax.set_xticks(range(5),labels); ax.set_ylim(0,110); ax.set_ylabel('Decoded output frames')
fig.savefig(out/'work.pdf')
(root/'paper/summary.json').write_text(json.dumps(summary,indent=2)+'\n')
# Check the per-GOP replay model for every indexed trial before plotting.
seek=json.loads((root/'benchmarks/seek.json').read_text())
import sys
sys.path.insert(0,str(root))
from shared_decode.selection import replay_outputs as prefixes, fallback_requests as fallback
for r in seek:
    predicted=prefixes(range(0,45,4),r['keys'])+prefixes(fallback(6,r['cap'],r.get('rule',r['policy'])),r['keys'])
    assert predicted==r['decoded']
fig,ax=plt.subplots(figsize=(6,2.8),layout='constrained')
for i,(label,pol,cap) in enumerate([('Independent','independent',0),('Recent / 2','recent',2),('Earliest / 2','earliest',2)]):
    vals=[np.median([r['decoded'] for r in seek if (r['gop'],r['policy'],r['cap'])==(g,pol,cap)]) for g in (1,8,48)]
    ax.bar(np.arange(3)+.23*(i-1),vals,width=.23,color=colors[i],label=label)
ax.set_ylabel('Decoded output frames')
ax.set_xticks(range(3),['1 frame','8 frames','48 frames'])
ax.set_xlabel('Keyframe interval'); ax.legend(frameon=False,ncol=3,fontsize=10.5,loc='lower center',bbox_to_anchor=(.5,1.02))
fig.savefig(out/'gop.pdf')
