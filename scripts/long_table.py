from pathlib import Path
import json,statistics as st
s=json.loads(Path('benchmarks/long-summary.json').read_text())
policies=('earliest','recent','offset','selector')
def records(family,frames,g,p):
 return [x for x in s if x['frames']==frames and x['gop']==g and x['policy']==p and ((x['clip']=='bbb.mov')==(family=='Film'))]
def med(family,frames,g,p):return st.median(x['cpu_ratio'] for x in records(family,frames,g,p))
text=r'''\begin{table}[ht]
\caption{Longer-prefix CPU comparison, normalized to independent readers. Each source/policy uses the median of three repetitions; natural-source entries are medians of three source ratios, while film entries are one source ratio. Values below one favor retention. Initial film timings at $G=8$ exhibit temporal imbalance; the bracketed follow-up below checks stability.}
\label{tab:long}
\centering\small
\begin{tabular}{lrrrrrr}
\toprule
Source & Frames & $G$ & Earliest & Recent & Distance & Selector \\
\midrule
'''
for family,frames in (('Natural',144),('Natural',600),('Film',144),('Film',2880)):
 for g in (8,48):text+=' & '.join([family,str(frames),str(g)]+[f'{med(family,frames,g,p):.3f}' for p in policies])+r' \\'+'\n'
text+=r'''\bottomrule
\end{tabular}
\end{table}

Figure~\ref{fig:long} and Table~\ref{tab:long} show the timed comparison. All 80 correctness runs match full RGB reference hashes; all 240 timed runs reproduce their verified counts and the independent replay model. The distance rule reduces total outputs from 750 to 598 at $G=8$ and from 1,122 to 1,022 at $G=48$ on the 600-frame prefixes. On the two-minute film, the corresponding independent/distance counts are 3,600/2,880 and 5,400/4,920. These are schedule-dependent counts shared by any content with the same access-point structure, rather than additional independent empirical samples.

'''
text+=('On the three 600-frame natural clips, median distance/independent CPU ratios are '
       f"{med('Natural',600,8,'offset'):.3f} and {med('Natural',600,48,'offset'):.3f} at intervals 8 and 48. "
       'The two-minute film ratios are '
       f"{med('Film',2880,8,'offset'):.3f} and {med('Film',2880,48,'offset'):.3f}, respectively. "
       'The initial film ratios, especially at interval 8, are affected by the timing instability examined below and are not causal policy estimates.\n\n')
text+=r'''Length also changes the candidate ranking. At $G=48$, earliest/recent outputs are 266/262 for 144 frames, 1,106/1,114 for 600 frames, and 5,300/5,392 for 2,880 frames. The static $G>LS$ rule would choose recent in all three cases, while the two-rule selector switches to earliest for the longer cases. Specifically at $G=48$, recent saves only eight outputs relative to independent readers at each of these three horizons; at $G=8$, it saves five (180/175, 750/745, and 3,600/3,595 independent/recent). Its fixed-lag steady-production hit count is zero at this budget. All two hits occur during the drain; their fraction of follower requests tends to zero as the horizon grows. The distance baseline explores useful admissions outside the selector's two candidates. However, its 56 losses in the earlier 768-condition irregular count comparison and the absence of irregular timed long-video trials preclude treating it as universally preferable.
'''
Path('paper/long-measurements.tex').write_text(text)
