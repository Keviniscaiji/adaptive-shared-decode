"""Exact local grouping oracle for <=8 ready requests.

Closed-GOP, constant-frame-rate approximation. Group costs are analytical;
there is no resource-constrained global schedule or deadline guarantee.
"""
from __future__ import annotations
import argparse
from dataclasses import dataclass
import json
import math
from itertools import combinations


@dataclass(frozen=True)
class Request:
    id: str
    asset: str
    version: str
    stream: str
    decode_config: str
    frames: tuple[int, ...]
    ready_ms: float
    deadline_ms: float

    @property
    def key(self):
        return self.asset, self.version, self.stream, self.decode_config


@dataclass(frozen=True)
class Costs:
    gop_frames: int = 30
    decode_ms_per_frame: float = 1.0
    setup_ms: float = 2.0
    copy_ms_per_frame: float = 0.1
    bytes_per_frame: int = 691200
    group_memory_bytes: int = 64 * 1024 * 1024
    max_wait_ms: float = 20.0
    late_penalty: float = 10.0


def dependency_frames(frames, gop):
    """All frames from each closed-GOP start to its last requested frame."""
    ends = {}
    for f in frames:
        start = f // gop * gop
        ends[start] = max(ends.get(start, start), f)
    return frozenset(f for start, end in ends.items() for f in range(start, end + 1))


def group_cost(group, c):
    if len({r.key for r in group}) != 1:
        return None
    start = max(r.ready_ms for r in group)
    if start - min(r.ready_ms for r in group) > c.max_wait_ms:
        return None
    outputs = set().union(*(set(r.frames) for r in group))
    # Conservative full retention of selected output frames for one group.
    memory = len(outputs) * c.bytes_per_frame
    if memory > c.group_memory_bytes:
        return None
    decoded = len(dependency_frames(outputs, c.gop_frames))
    # Charge one materialization/copy for every consumer-frame delivery.
    deliveries = sum(len(r.frames) for r in group)
    service = c.setup_ms + decoded * c.decode_ms_per_frame + deliveries * c.copy_ms_per_frame
    finish = start + service
    lateness = sum(max(0.0, finish - r.deadline_ms) for r in group)
    return dict(ids=[r.id for r in group], decoded_frames=decoded,
                output_frames=len(outputs), deliveries=deliveries,
                retained_bytes=memory, estimated_service_ms=service,
                estimated_finish_ms=finish,
                score=service + c.late_penalty * lateness)


def partitions(items):
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for n in range(len(rest) + 1):
        for indices in combinations(range(len(rest)), n):
            selected = set(indices)
            group = (first,) + tuple(rest[i] for i in indices)
            tail = tuple(x for i, x in enumerate(rest) if i not in selected)
            for other in partitions(tail):
                yield [group] + other


def plan(requests, costs=Costs()):
    if not requests or len(requests) > 8:
        raise ValueError('Provide 1..8 requests; this is an exponential reference planner.')
    if len({r.id for r in requests}) != len(requests):
        raise ValueError('Request IDs must be unique.')
    positive = (costs.gop_frames, costs.bytes_per_frame, costs.group_memory_bytes)
    nonnegative = (costs.decode_ms_per_frame, costs.setup_ms, costs.copy_ms_per_frame,
                   costs.max_wait_ms, costs.late_penalty)
    if any(v <= 0 or not math.isfinite(v) for v in positive) or any(v < 0 or not math.isfinite(v) for v in nonnegative):
        raise ValueError('Invalid cost configuration.')
    if not isinstance(costs.gop_frames, int):
        raise ValueError('gop_frames must be an integer.')
    for r in requests:
        if (not r.frames or len(set(r.frames)) != len(r.frames)
                or any(not isinstance(f, int) or isinstance(f, bool) or f < 0 for f in r.frames)
                or not math.isfinite(r.ready_ms) or not math.isfinite(r.deadline_ms)
                or r.ready_ms < 0 or r.deadline_ms < r.ready_ms):
            raise ValueError('Invalid frame/time demand.')
    best = None
    for grouping in partitions(tuple(requests)):
        evaluated = [group_cost(g, costs) for g in grouping]
        if any(g is None for g in evaluated):
            continue
        score = sum(g['score'] for g in evaluated)
        if best is None or score < best['score']:
            best = dict(score=score, groups=evaluated)
    if best is None:
        raise ValueError('No feasible plan under the per-group retained-output budget.')
    best['scope'] = 'local cost model; no global resource or deadline guarantee'
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    args = parser.parse_args()
    with open(args.input) as f:
        data = json.load(f)
    requests = [Request(**{**r, 'frames': tuple(r['frames'])}) for r in data['requests']]
    print(json.dumps(plan(requests, Costs(**data.get('costs', {}))), indent=2))


if __name__ == '__main__':
    main()
