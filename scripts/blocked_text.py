"""Generate the timing-follow-up table and diagnostic text from retained blocks."""
import json,statistics as st
from pathlib import Path
s=json.loads(Path('benchmarks/blocked-film-summary.json').read_text());assert len(s)==6
policies=('earliest','recent','offset','selector')
def group(g):return [r for r in s if r['gop']==g]
def med(g,p):return st.median(r['ratios'][p] for r in group(g))
text=r'''\begin{table}[ht]
\caption{Bracketed two-minute film follow-up. Entries are medians of three within-block CPU ratios. Drift is the largest percentage difference between a block's two independent anchors, relative to its smaller anchor. All blocks are retained.}
\label{tab:blocked}
\centering\small
\begin{tabular}{rrrrrr}
\toprule
$G$ & Earliest & Recent & Distance & Selector & Max. drift \\
\midrule
'''
for g in (8,48):text+=' & '.join([str(g)]+[f'{med(g,p):.3f}' for p in policies]+[f"{100*max(r['anchor_ratio']-1 for r in group(g)):.1f}"+r'\%'])+r' \\'+'\n'
text+=r'''\bottomrule
\end{tabular}
\end{table}
\begin{figure}[ht]
\centering\includegraphics[width=\linewidth]{figures/blocked-film.pdf}
\caption{Every point is one block on the same film, normalized to its own bracketing independent-reader mean. Symbol shapes distinguish blocks; Dist. denotes keyframe-distance admission. These repetitions characterize timing variation on one asset; they are not independent content samples or population confidence intervals.}
\label{fig:blocked}
\end{figure}

Table~\ref{tab:blocked} and Figure~\ref{fig:blocked} report the follow-up. '''
text+=f"At intervals 8 and 48, median distance/independent ratios are {med(8,'offset'):.3f} and {med(48,'offset'):.3f}. "
se=[r['ratios']['selector']/r['ratios']['earliest'] for r in group(8)]
text+=f"For the identical-rule negative control at interval 8, within-block selector/earliest ratios range from {min(se):.3f} to {max(se):.3f}, compared with the initial unblocked ratio of 1.391. "
if med(8,'offset')>med(8,'earliest'):
 text+=f"Distance still emits fewer frames at interval 8 (2,880 versus 3,136 for earliest), but its median normalized CPU is higher than earliest's {med(8,'earliest'):.3f}. "
else:
 text+='The distance rule saves both outputs and median normalized CPU relative to earliest in this interval, but the CPU reduction is not proportional to output reduction. '
text+='Small differences among retention policies overlap the residual same-rule timing variation, so these runs do not establish significant CPU separation between those policies. In the bracketed interval-eight trials, distance has 180 hits versus 206 for earliest, requiring 26 extra follower conversions. Its conversion-call CPU exceeds earliest by 53--78 ms within a block, while total CPU differs by 322--465 ms. These process-wide timer intervals do not isolate all causes of the gap. Seek frequency, picture-dependent decode cost and conversions are candidate explanations for differences between count and CPU; these trials do not isolate their causal contributions. Bracketing improves the visibility of baseline variation, but does not establish physical-core isolation or transferability to another machine.\n'
Path('paper/blocked-measurements.tex').write_text(text)
