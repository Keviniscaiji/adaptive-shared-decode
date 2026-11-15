"""Plot archived exploratory model and CPU-pilot results with their scope visible."""
from pathlib import Path
import json,statistics as st
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':9,'pdf.fonttype':42})
r=json.loads(Path('benchmarks/frontier.json').read_text())['rows']
d=json.loads(Path('benchmarks/frontier-cpu.json').read_text())['rows']
fig,axes=plt.subplots(1,2,figsize=(7.2,2.8))
labels=['Next use','Recent','Distance']
for j,p in enumerate(('next','recent','offset')):
 vals=[(x['producer_outputs']+x['optimal'])/(x['producer_outputs']+x[p]) for x in r]
 axes[0].boxplot([vals],positions=[j],widths=.5,showfliers=False)
axes[0].set_xticks(range(3),labels);axes[0].set_ylabel('Exact / baseline output count')
axes[0].set_title('900 synthetic conditions');axes[0].axhline(1,color='gray',lw=.7,ls='--')
for g,off,color in [(8,-.12,'#1976a3'),(48,.12,'#dc7b28')]:
 for j,p in enumerate(('next','recent','offset','frontier')):
  ratios=[]
  for row in d:
   if row['gop']==g and row['policy']==p:
    anchor=st.mean(x['cpu'] for x in d if x['gop']==g and x['block']==row['block'] and x['policy']=='independent')
    ratios.append(row['cpu']/anchor)
  axes[1].scatter([j+off]*len(ratios),ratios,s=13,color=color,label=f'GOP {g}' if j==0 else None)
axes[1].set_xticks(range(4),['Next','Recent','Distance','Exact']);axes[1].set_ylabel('CPU / bracketed independent')
axes[1].set_title('One-source CPU pilot');axes[1].axhline(1,color='gray',lw=.7,ls='--');axes[1].legend(fontsize=8)
fig.tight_layout();fig.savefig('paper/figures/frontier.pdf');plt.close(fig)
