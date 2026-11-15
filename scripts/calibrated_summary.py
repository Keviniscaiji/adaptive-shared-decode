"""Reduce all calibrated CPU blocks without dropping unstable observations."""
import json,statistics as st
from pathlib import Path
from verify_calibrated import verify,POLICIES


def summarize(data):
    cells=[]
    for c in data['calibration']:
        for seed in data['evaluation_seeds']:
            for policy in POLICIES:
                ratios=[];drifts=[];plans=[];costs=[]
                for b in range(3):
                    block=[r for r in data['rows'] if (r['clip'],r['gop'],r['seed'],r['block'])==(c['clip'],c['gop'],seed,b)]
                    anchors=[r['cpu'] for r in block if r['policy']=='independent']
                    row=next(r for r in block if r['policy']==policy)
                    ratios.append(row['cpu']/st.mean(anchors));drifts.append(max(anchors)/min(anchors)-1)
                    plans.append(row['planning_cpu']);costs.append(row['cpu'])
                cells.append(dict(clip=c['clip'],gop=c['gop'],seed=seed,policy=policy,weight=c['weight'],
                    ratios=ratios,median_ratio=st.median(ratios),max_drift=max(drifts),planning_cpu=st.median(plans),
                    cpu=st.median(costs),outputs=row['outputs'],hits=row['hits']))
    groups=[]
    for g in (8,48):
        for policy in POLICIES:
            perclip=[]
            for clip in sorted({r['clip'] for r in cells}):
                perclip.append(st.median(r['median_ratio'] for r in cells if (r['clip'],r['gop'],r['policy'])==(clip,g,policy)))
            groups.append(dict(gop=g,policy=policy,median_ratio=st.median(perclip),clip_ratios=perclip))
    eq=[]
    for c in data['calibration']:
        for seed in data['evaluation_seeds']:
            rows={r['policy']:r for r in cells if (r['clip'],r['gop'],r['seed'])==(c['clip'],c['gop'],seed)}
            eq.append(dict(clip=c['clip'],gop=c['gop'],seed=seed,
              weighted_same_counts_as_lex=(rows['weighted']['outputs'],rows['weighted']['hits'])==(rows['lex']['outputs'],rows['lex']['hits']),
              weighted_more_outputs=rows['weighted']['outputs']>rows['lex']['outputs']))
    return dict(cells=cells,groups=groups,comparisons=eq,
                max_drift=max(r['max_drift'] for r in cells),
                calibration_cpu=sum(r['cpu'] for c in data['calibration'] for r in c['records']),
                weight_range=[min(c['weight'] for c in data['calibration']),max(c['weight'] for c in data['calibration'])])


def main():
    data=json.loads(Path('benchmarks/calibrated-cpu.json').read_text());verify(data);out=summarize(data)
    Path('benchmarks/calibrated-summary.json').write_text(json.dumps(out,indent=1)+'\n')
    lines=[r'\begin{table}[ht]',r'\caption{Calibrated experiment: median CPU ratios to bracketed independent readers. Three block ratios are reduced per source/schedule, then the two schedules per source, then the three sources. All 36 blocks are retained.}',r'\label{tab:calibrated}',r'\centering\small',r'\begin{tabular}{rrrrrrr}',r'\toprule',r'GOP & Next & Distance & Cursor & Output & Lex. & Weighted \\',r'\midrule']
    for g in (8,48):
        vals=[next(r['median_ratio'] for r in out['groups'] if (r['gop'],r['policy'])==(g,p)) for p in POLICIES]
        lines.append(str(g)+' & '+' & '.join(f'{x:.3f}' for x in vals)+r' \\')
    lines.extend([r'\bottomrule',r'\end{tabular}',r'\end{table}'])
    Path('paper/calibrated-measurements.tex').write_text('\n'.join(lines)+'\n')
    print(json.dumps({k:out[k] for k in ('groups','max_drift','calibration_cpu','weight_range')},indent=1))
    print('Weighted and lexicographic equal output/hit counts:',sum(r['weighted_same_counts_as_lex'] for r in out['comparisons']),'of',len(out['comparisons']))

if __name__=='__main__':main()
