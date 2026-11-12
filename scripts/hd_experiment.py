"""Isolated RGB24 trials on native-resolution, controlled-GOP variants."""
import argparse
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import sys
import time

import av
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared_decode.selection import fallback_requests, replay_outputs

STRIDE = 4
SAMPLES = 36
CAP = 2


def static_rule(gop, lag, step):
    return 'recent' if gop > lag * step else 'earliest'


class Reader:
    def __init__(self, path, stack, keys):
        self.container = stack.enter_context(av.open(str(path)))
        self.stream = self.container.streams.video[0]
        self.stream.thread_count = 2
        self.stream.thread_type = 'SLICE'
        self.iterator = self.container.decode(video=0)
        self.keys = keys
        self.position = -1
        self.outputs = 0
        self.convert_cpu = 0.

    def read(self, target):
        key = max(k for k in self.keys if k <= target)
        if key > self.position + 1:
            self.container.seek(self.keys[key], stream=self.stream)
            self.iterator = self.container.decode(video=0)
            self.position = key - 1
        for frame in self.iterator:
            self.position += 1
            self.outputs += 1
            if self.position == target:
                start = time.process_time()
                result = frame.to_ndarray(format='rgb24')
                self.convert_cpu += time.process_time() - start
                return frame.pts, result
        raise ValueError(target)


def verify(item, expected, hash_pixels):
    assert item[0] == expected[0]
    if hash_pixels:
        assert hashlib.sha256(item[1]).hexdigest() == expected[1]


def trial(path, keys, gop, lag, policy, reference, hash_pixels=True, *, samples=SAMPLES, stride=STRIDE, capacity=CAP):
    start = time.process_time()
    if policy == 'selector':
        rule = min(('recent', 'earliest'), key=lambda p: replay_outputs(
            fallback_requests(lag, capacity, p, samples, stride), keys))
    elif policy == 'static':
        rule = static_rule(gop, lag, stride)
    else:
        rule = policy
    plan = time.process_time() - start
    pool = {}
    peak = hits = 0
    with ExitStack() as stack:
        producer = Reader(path, stack, keys)
        follower = None
        for tick in range(samples + lag):
            if tick < samples:
                item = producer.read(tick * stride)
                verify(item, reference[tick], hash_pixels)
                if rule != 'independent':
                    if rule == 'offset':
                        pool[tick] = item
                        if len(pool) > capacity:
                            victim = min(pool, key=lambda i: (i * stride - max(k for k in keys if k <= i * stride), -(i + lag), -i))
                            del pool[victim]
                    if len(pool) == capacity and rule == 'recent':
                        del pool[min(pool)]
                    if rule != 'offset' and len(pool) < capacity:
                        pool[tick] = item
                    peak = max(peak, sum(v[1].nbytes for v in pool.values()))
            index = tick - lag
            if index >= 0:
                if index in pool:
                    item = pool.pop(index)
                    hits += 1
                else:
                    if follower is None:
                        follower = Reader(path, stack, keys)
                    item = follower.read(index * stride)
                verify(item, reference[index], hash_pixels)
        readers = [producer] + ([follower] if follower else [])
        outputs = sum(r.outputs for r in readers)
        convert = sum(r.convert_cpu for r in readers)
    cpu = time.process_time() - start
    return dict(cpu=cpu, planning_cpu=plan, conversion_cpu=convert, outputs=outputs,
                pool_bytes=peak, hits=hits, rule=rule)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--timestamp-only', action='store_true', help='Exclude per-delivery RGB hashing from timed trials')
    args = parser.parse_args()
    variants = json.loads((args.inputs/'variants.json').read_text())
    rows = []
    rng = random.Random(1108)
    for variant in variants:
        path = args.inputs / variant['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == variant['sha']
        keys, reference = {}, []
        with av.open(str(path)) as container:
            for i, frame in enumerate(container.decode(video=0)):
                assert (frame.width, frame.height) == (1920, 1080)
                if frame.key_frame:
                    keys[i] = frame.pts
                if i % STRIDE == 0:
                    reference.append((frame.pts, hashlib.sha256(frame.to_ndarray(format='rgb24')).hexdigest()))
        assert len(reference) == SAMPLES and list(keys) == list(range(0,144,variant['gop']))
        cases = [(lag,p,rep) for lag in (2,6) for p in
                 ('independent','earliest','recent','static','selector') for rep in range(3)]
        rng.shuffle(cases)
        for lag, policy, rep in cases:
            result = trial(path, keys, variant['gop'], lag, policy, reference, not args.timestamp_only)
            rows.append(dict(clip=variant['source'], gop=variant['gop'], lag=lag,
                             policy=policy, rep=rep, **result))
        print(path.name, flush=True)
    args.output.write_text(json.dumps(dict(platform=platform.platform(),av=av.__version__,
        numpy=np.__version__,libraries=av.library_versions,
        affinity=sorted(os.sched_getaffinity(0)), hash_pixels=not args.timestamp_only, variants=variants, rows=rows),indent=1)+'\n')

if __name__ == '__main__':
    main()
