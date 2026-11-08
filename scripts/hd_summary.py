"""Print paired clip medians, planning cost and RGB pool footprint."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from statistics import median

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('records', nargs='?', type=Path, default=Path('benchmarks/hd.json'))
rows = json.loads(parser.parse_args().records.read_text())['rows']
groups = defaultdict(list)
for row in rows:
    groups[row['gop'], row['lag'], row['policy'], row['clip']].append(row)
clips = sorted({r['clip'] for r in rows})
assert len(rows) == 180 and len(clips) == 3 and all(len(v) == 3 for v in groups.values())
for gop in (8,48):
    for lag in (2,6):
        def clip_medians(policy, field):
            return [median(r[field] for r in groups[gop,lag,policy,c]) for c in clips]
        def paired(policy, baseline):
            return median(a/b for a,b in zip(clip_medians(policy,'cpu'),clip_medians(baseline,'cpu')))
        print(gop, lag, clip_medians('static','outputs')[0],clip_medians('selector','outputs')[0],
              *(round(paired('static',p),3) for p in ('independent','earliest','selector')),
              round(median(clip_medians('static','conversion_cpu'))*1000,1))
for p in ('static','selector'):
    print(p,'median timed decision (us)', median(r['planning_cpu'] for r in rows if r['policy']==p)*1e6)
print('max retained RGB bytes',max(r['pool_bytes'] for r in rows))
