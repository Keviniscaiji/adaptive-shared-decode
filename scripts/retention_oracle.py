"""Enumerate feasible retention decisions for the manuscript's 12 sampled frames."""
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared_decode.selection import replay_outputs, fallback_requests

def compare(gop, capacity=2, lag=6):
    frames = list(range(0,45,4))
    keys = list(range(0,45,gop))
    candidates = []
    for bits in product((0,1), repeat=len(frames)):
        # Production precedes consumption on every tick, including the last tick of retention.
        if any(sum(bits[max(0,t-lag):t+1]) > capacity for t in range(len(bits))):
            continue
        missing = [f for f, keep in zip(frames,bits) if not keep]
        candidates.append((replay_outputs(frames, keys)+replay_outputs(missing,keys), sum(bits)))
    maxhits = max(h for _,h in candidates)
    selected = min(replay_outputs(frames,keys)+replay_outputs(fallback_requests(lag,capacity,p),keys)
                   for p in ('earliest','recent'))
    return (gop, maxhits, min(w for w,h in candidates if h==maxhits),
            selected, min(w for w,h in candidates))
if __name__=='__main__':
    for g in (1,8,48):
        print(*compare(g))
