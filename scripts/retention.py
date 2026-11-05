"""Replay ordered fast/lagged consumers on public clips using persistent PyAV readers."""
import argparse
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import platform
import random
import time

import av
import numpy as np


class Cursor:
    def __init__(self, path, stack):
        container = stack.enter_context(av.open(str(path)))
        container.streams.video[0].thread_count = 1
        self.frames = container.decode(video=0)
        self.position = -1
        self.emitted = 0

    def read(self, target):
        assert target > self.position
        for frame in self.frames:
            self.emitted += 1
            self.position += 1
            if self.position == target:
                return frame.pts, frame.to_ndarray(format='gray')
        raise ValueError(f'clip too short for frame {target}')


def trial(path, lag, cap, policy, cursor=Cursor):
    pool = {}
    summaries = [hashlib.sha256(), hashlib.sha256()]
    start, cpu = time.perf_counter(), time.process_time()
    hits = peak = 0
    with ExitStack() as stack:
        fast = cursor(path, stack)
        slow = None
        for tick in range(12 + lag):
            if tick < 12:
                pts, gray = fast.read(4*tick)
                histogram = np.bincount(gray[::8, ::8].ravel(), minlength=256)
                summaries[0].update(str(pts).encode() + histogram.tobytes())
                if cap and (len(pool) < cap or policy == 'recent'):
                    if len(pool) == cap:
                        del pool[min(pool)]
                    pool[tick] = (pts, gray)
                    peak = max(peak, sum(v.nbytes for _, v in pool.values()))
            idx = tick-lag
            if idx >= 0:
                if idx in pool:
                    pts, gray = pool.pop(idx)
                    hits += 1
                else:
                    if slow is None:
                        slow = cursor(path, stack)
                    pts, gray = slow.read(4*idx)
                # Spatial horizontal contrast, plus a full pixel/PTS identity check.
                contrast = np.abs(np.diff(gray[::8, ::8].astype(np.int16), axis=1)).sum()
                summaries[1].update(str((pts, int(contrast))).encode())
                summaries[1].update(gray.tobytes())
        decoded = fast.emitted + (slow.emitted if slow else 0)
    return dict(elapsed=time.perf_counter()-start,cpu=time.process_time()-cpu,
                hits=hits,decoded=decoded,pool_bytes=peak,
                sha=[s.hexdigest() for s in summaries])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--manifest', type=Path, help='Prior result JSON: replay its exact inputs and verify source hashes')
    args = parser.parse_args()
    paths = sorted(args.directory.glob('video_*.mp4'),
                   key=lambda p: hashlib.sha256(('retention-v1/'+p.name).encode()).digest())[:16]
    if args.manifest:
        expected = json.loads(args.manifest.read_text())['inputs']
        paths = [args.directory / name for name in expected]
        for path in paths:
            if hashlib.sha256(path.read_bytes()).hexdigest() != expected[path.name]:
                raise ValueError(f'Input differs: {path.name}')
    assert len(paths)==16
    rng = random.Random(41)
    data = dict(platform=platform.platform(),av=av.__version__,numpy=np.__version__,
                inputs={},rows=[])
    for p in paths:
        data['inputs'][p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
        reference = trial(p,1,0,'independent')['sha']
        cases = [(lag,cap,policy,rep) for rep in range(3) for lag in (1,6)
                 for cap,policy in [(0,'independent'),(2,'recent'),(2,'earliest'),
                                    (8,'recent'),(8,'earliest')]]
        rng.shuffle(cases)
        for lag,cap,policy,rep in cases:
            result = trial(p,lag,cap,policy)
            assert result['sha']==reference
            data['rows'].append(dict(clip=p.name,lag=lag,cap=cap,policy=policy,rep=rep,**result))
    args.output.write_text(json.dumps(data,indent=1)+'\n')

if __name__=='__main__':
    main()
