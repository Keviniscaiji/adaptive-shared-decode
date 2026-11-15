"""Exact offline output-count optimization for ordered, single-follower traces.

Equal-size pixels are admitted only at production and held until consumption.
Production at tick i precedes consumption at due[i]. Codec state and transient
pixels are outside the retention budget. This optimizes iterator outputs, not CPU.
"""
from bisect import bisect_right


def plan(frames, due, keys, capacity):
    """Return retained sample indices and optimal follower output count.

Within each GOP, only a retained suffix after the last miss saves outputs.
Deleting other retained samples cannot increase outputs or occupancy. Enumerate
those suffixes and merge histories with the same outstanding release times.
This is an offline reference, not a claim of a novel general caching algorithm.
"""
    if not frames or len(frames) != len(due):
        raise ValueError('Expected equally sized nonempty frame and deadline lists')
    if capacity < 0 or frames != sorted(set(frames)) or due != sorted(due):
        raise ValueError('Expected nonnegative capacity and ordered unique frames/due times')
    if any(d < i for i, d in enumerate(due)) or not keys or keys[0] > frames[0]:
        raise ValueError('Invalid production/consumption times or keyframe coverage')
    groups = []
    for i, frame in enumerate(frames):
        key = keys[bisect_right(keys, frame)-1]
        if not groups or groups[-1][0] != key:
            groups.append((key, []))
        groups[-1][1].append(i)
    # State: sorted release times -> (saved outputs, retained indices).
    states = {(): (0, ())}
    peak_states = 1
    independent = 0
    for g, (key, indices) in enumerate(groups):
        end = indices[-1]
        independent += frames[end] - key + 1
        next_start = groups[g+1][1][0] if g+1 < len(groups) else len(frames)
        updated = {}
        for releases, (score, selected) in states.items():
            for cut in range(len(indices)+1):
                suffix = indices[cut:]
                feasible = True
                for i in indices:
                    occupancy = sum(d >= i for d in releases)
                    occupancy += sum(j <= i <= due[j] for j in suffix)
                    if occupancy > capacity:
                        feasible = False
                        break
                if not feasible:
                    continue
                gain = (frames[end]-key+1 if cut == 0 else
                        frames[end]-frames[indices[cut-1]])
                remaining = tuple(sorted([d for d in releases if d >= next_start] +
                                         [due[j] for j in suffix if due[j] >= next_start]))
                value = (score+gain, selected+tuple(suffix))
                if remaining not in updated or value[0] > updated[remaining][0]:
                    updated[remaining] = value
        states = updated
        peak_states = max(peak_states, len(states))
    saved, selected = max(states.values(), key=lambda x: x[0])
    return {'retained': list(selected), 'follower_outputs': independent-saved,
            'saved_outputs': saved, 'peak_states': peak_states}


def weighted_plan(frames, due, keys, capacity, conversion_weight):
    """Exact offline minimum of outputs + conversion_weight * follower misses.

The weight is expressed in output-equivalent units, not measured seconds.
Unlike suffix-only optimization, useful earlier hits are allowed. States retain
outstanding release times and the last declared miss in the current GOP.
A miss is charged at its production decision; this is valid only offline.
"""
    if conversion_weight < 0:
        raise ValueError('Expected a nonnegative conversion weight')
    # Reuse domain validation, but not suffix optimization, for this objective.
    if (not frames or len(frames)!=len(due) or capacity<0 or
        frames != sorted(set(frames)) or due != sorted(due) or
        any(d<i for i,d in enumerate(due)) or not keys or keys[0]>frames[0]):
        raise ValueError('Invalid ordered trace, keyframes or capacity')
    states={((), -1):(0.,0,0,())}
    previous_key=None;peak_states=1
    for i,frame in enumerate(frames):
        key=keys[bisect_right(keys,frame)-1]
        normalized={}
        for (releases,last),value in states.items():
            state=(tuple(d for d in releases if d>=i),key-1 if key!=previous_key else last)
            if state not in normalized or value[0]<normalized[state][0]:normalized[state]=value
        updated={}
        for (releases,last),(score,outputs,misses,kept) in normalized.items():
            increment=frame-last
            choices=[((releases,frame),(score+increment+conversion_weight,outputs+increment,misses+1,kept))]
            if len(releases)<capacity:
                choices.append(((tuple(sorted((*releases,due[i]))),last),(score,outputs,misses,kept+(i,))))
            for state,value in choices:
                if state not in updated or value[0]<updated[state][0]:updated[state]=value
        states=updated;previous_key=key;peak_states=max(peak_states,len(states))
    score,outputs,misses,kept=min(states.values(),key=lambda x:x[0])
    return dict(objective=score,follower_outputs=outputs,misses=misses,retained=list(kept),peak_states=peak_states)
