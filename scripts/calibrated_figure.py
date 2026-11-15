"""Plot every source/schedule CPU ratio in the calibrated experiment."""
from pathlib import Path
import json,statistics as st
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from verify_calibrated import POLICIES

r=json.loads(Path('benchmarks/calibrated-summary.json').read_text())
plt.rcParams.update({'font.size':11,'pdf.fonttype':42})
fig,axes=plt.subplots(1,2,figsize=(6.4,3.4),sharey=True)
clips=sorted({x['clip'] for x in r['cells']});colors=['#2474a4','#d97d22','#43974b']
for ax,g in zip(axes,(8,48)):
    for j,p in enumerate(POLICIES):
        for i,c in enumerate(clips):
            rows=[x for x in r['cells'] if (x['clip'],x['gop'],x['policy'])==(c,g,p)]
            for k,row in enumerate(rows):
                ax.scatter(j+(i-1)*.17+(k-.5)*.04,row['median_ratio'],s=20,facecolors=colors[i] if k else 'none',edgecolors=colors[i],linewidths=.9)
        value=next(x['median_ratio'] for x in r['groups'] if (x['gop'],x['policy'])==(g,p))
        ax.plot([j-.28,j+.28],[value,value],color='black',lw=1.2)
    ax.axhline(1,color='gray',lw=.8,ls='--');ax.set_title(f'Keyframe interval {g}')
    ax.set_xticks(range(6),['Next','Distance','Cursor','Output','Lex.','Weighted'],rotation=45,ha='right')
axes[0].set_ylabel('CPU / bracketed independent')
from matplotlib.lines import Line2D
handles=[Line2D([],[],marker='o',color='none',markerfacecolor=color,markeredgecolor=color,label=c.replace('video_','').replace('.mp4','')) for c,color in zip(clips,colors)]
fig.legend(handles=handles,loc='upper center',ncol=3,frameon=False,bbox_to_anchor=(.5,1.02),fontsize=9)
fig.tight_layout(rect=(0,0,1,.92));fig.savefig('paper/figures/calibrated.pdf');plt.close(fig)
