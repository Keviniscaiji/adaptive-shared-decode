"""Plan between two bounded admission rules for declared, ordered consumers."""
def fallback_requests(lag, capacity, policy, samples=12, stride=4):
    retained = set()
    misses = []
    for tick in range(samples + lag):
        if tick < samples and capacity:
            if len(retained) < capacity:
                retained.add(tick)
            elif policy == 'recent':
                retained.remove(min(retained))
                retained.add(tick)
        if tick >= lag:
            index = tick - lag
            if index not in retained:
                misses.append(stride * index)
            retained.discard(index)
    return misses


def replay_outputs(indices, keys):
    spans = {}
    for frame in indices:
        start = max(key for key in keys if key <= frame)
        spans[start] = max(spans.get(start, 0), frame - start + 1)
    return sum(spans.values())


def select_rule(keys, lag, capacity):
    return min(('recent', 'earliest'),
               key=lambda p: replay_outputs(fallback_requests(lag, capacity, p), keys))
