"""Report all bracketing controls; never exclude blocks based on their outcome."""
import json,statistics as st
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({'font.size':10.5,'pdf.fonttype':42})

def main():
 Path('paper/figures').mkdir(parents=True,exist_ok=True)
 d=json.loads(Path('benchmarks/blocked-film.json').read_text());assert d['complete'] and len(d['rows'])==36
 out=[]
 for g in (8,48):
  for b in range(3):
   rs=[r for r in d['rows'] if r['gop']==g and r['block']==b];assert len(rs)==6
   anchors=[r['cpu'] for r in rs if r['policy']=='independent'];assert len(anchors)==2
   baseline=st.mean(anchors)
   out.append(dict(gop=g,block=b,anchors=anchors,anchor_ratio=max(anchors)/min(anchors),ratios={r['policy']:r['cpu']/baseline for r in rs if r['policy']!='independent'},outputs={r['policy']:r['outputs'] for r in rs if r['policy']!='independent'}))
 Path('benchmarks/blocked-film-summary.json').write_text(json.dumps(out,indent=2)+'\n')
 fig,axs=plt.subplots(1,2,figsize=(6,3.2),sharey=True)
 policies=('earliest','recent','offset','selector');labels=('Earliest','Recent','Dist.','Selector')
 for ax,g in zip(axs,(8,48)):
  for b,mark in zip(range(3),('o','s','^')):
   r=next(x for x in out if x['gop']==g and x['block']==b)
   ax.plot([i+(b-1)*.12 for i in range(4)],[r['ratios'][p] for p in policies],linestyle='none',marker=mark,markersize=5,label=f'Block {b+1}')
  ax.axhline(1,color='gray',ls='--',lw=.8);ax.set_title(f'Keyframe interval {g}');ax.set_xticks(range(4),labels);ax.grid(axis='y',alpha=.2)
 axs[0].set_ylabel('CPU / bracketing independent mean');fig.legend(*axs[1].get_legend_handles_labels(),fontsize=10,loc='upper center',ncol=3,frameon=False);fig.tight_layout(rect=(0,0,1,.85));fig.savefig('paper/figures/blocked-film.pdf');fig.savefig('paper/figures/blocked-film.png',dpi=180)
 for g in (8,48):
  group=[x for x in out if x['gop']==g]
  print(g,'CPU medians',{p:round(st.median(x['ratios'][p] for x in group),4) for p in policies},'anchor drift',[round(x['anchor_ratio']-1,4) for x in group])
if __name__=='__main__':main()
