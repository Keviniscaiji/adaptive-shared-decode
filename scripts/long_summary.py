"""Reduce randomized repeats within clip; preserve single-film case-study status."""
import json, statistics as st
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({'font.size':10.5,'pdf.fonttype':42})

def main():
 Path('paper/figures').mkdir(parents=True,exist_ok=True)
 d=json.loads(Path('benchmarks/long.json').read_text());assert d['complete']
 rows=d['rows'];policies=('earliest','recent','offset','selector');groups={}
 for r in rows:groups.setdefault((r['clip'],r['gop'],r['frames'],r['policy']),[]).append(r)
 summaries=[]
 for (clip,g,frames,p),v in groups.items():
  assert len(v)==3
  base=groups[clip,g,frames,'independent']
  summaries.append(dict(clip=clip,gop=g,frames=frames,policy=p,duration=v[0]['duration'],cpu=st.median(x['cpu'] for x in v),cpu_ratio=st.median(x['cpu'] for x in v)/st.median(x['cpu'] for x in base),outputs=v[0]['outputs'],hits=v[0]['hits'],conversion_cpu=st.median(x['conversion_cpu'] for x in v),planning_cpu=st.median(x['planning_cpu'] for x in v)))
 Path('benchmarks/long-summary.json').write_text(json.dumps(summaries,indent=2)+'\n')
 fig,axs=plt.subplots(1,2,figsize=(6.2,4.2),sharey=True)
 colors=['#4378a8','#c47b2a','#287d5b','#89569c'];labels=['Earliest','Recent','Keyframe distance','Selector']
 for ax,g in zip(axs,(8,48)):
  for j,(p,col,label) in enumerate(zip(policies,colors,labels)):
   for k,(family,frames) in enumerate((('natural',144),('natural',600),('bbb',144),('bbb',2880))):
    vals=[x['cpu_ratio'] for x in summaries if x['gop']==g and x['frames']==frames and x['policy']==p and ((x['clip']=='bbb.mov')==(family=='bbb'))]
    xpos=k+(j-1.5)*.16
    ax.scatter([xpos]*len(vals),vals,s=18,facecolors='none',edgecolors=col,alpha=.8,marker=('o','s','^','D')[j],label=label if k==0 else None)
    ax.plot([xpos-.055,xpos+.055],[st.median(vals)]*2,color=col,lw=2.5)
  ax.axhline(1,color='gray',ls='--',lw=.8);ax.set_title(f'Keyframe interval {g}');ax.set_xticks(range(4),['Natural\n144\nframes','Natural\n600\nframes','Film\n6 s','Film\n120 s']);ax.grid(axis='y',alpha=.2)
 axs[0].set_ylabel('Process CPU / independent readers');fig.legend(*axs[0].get_legend_handles_labels(),fontsize=10.5,loc='upper center',ncol=2,frameon=False);fig.tight_layout(rect=(0,0,1,.84))
 fig.savefig('paper/figures/long.pdf');fig.savefig('paper/figures/long.png',dpi=180);plt.close(fig)
 for family in ('natural','bbb'):
  for frames in ((144,600) if family=='natural' else (144,2880)):
   for g in (8,48):
    v=[x for x in summaries if x['gop']==g and x['frames']==frames and ((x['clip']=='bbb.mov')==(family=='bbb'))]
    print(family,frames,g,[(p,round(st.median(x['cpu_ratio'] for x in v if x['policy']==p),4),next(x['outputs'] for x in v if x['policy']==p)) for p in ('independent',)+policies])
if __name__=='__main__':main()
