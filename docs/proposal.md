# Research proposal

## Problem and hypothesis

One asset can trigger scene classification, OCR, video embeddings, and action recognition. These are illustrative tasks, not a description of an internal production pipeline. Consumers differ in arrival time, requested positions, and processing speed. Independent decoding repeats work; unconditional sharing can increase pixel residency, couple fast and slow consumers, or delay the next TPU input batch while waiting to form a group.

The central hypothesis is that, when decoding or preprocessing limits supply, choosing sharing boundaries from short-term system state can improve completions within the SLO under a fixed TPU allocation relative to always-independent or always-shared operation. This hypothesis does not apply when inference itself remains saturated.

## Three falsifiable questions

- H1: Repeated GOP decoding consumes material CPU or media-device time, and sharing saves more than lookup, reference management, copying, and scheduling cost.
- H2: Arrival offsets, consumer speed differences, and memory budgets change the preferred policy; one tuned static sharing policy cannot cover every regime.
- H3: These supply differences affect TPU input starvation and useful completions. Faster CPU decoding is not evidence for H3.

## Scope

The initial scope is offline or nearline visual inference on immutable compressed videos, preserving each task's requested frames, resolution, colors, and model-output semantics. Establish the mechanism on one host before extending it across the network boundary between a decode service and TPU workers. Training and online requests are later extensions, not part of the first evaluation.

The initial design excludes neural codecs, shared model backbones, reduced sampling rates, and altered model precision, which change the source of any benefit.

## Design

1. **Demand registry:** asset/version, stream ID, presentation-timestamp/frame mapping, required frames, sampling rule, output format, deadline, task version, and consumer credits.
2. **GOP access plan:** build decode intervals from actual random-access points and dependencies. Sparse requests can still require prefix decoding; selected frames are not equivalent to decoded frames. The decoder must handle open GOPs, B-frame reordering, and variable frame rate.
3. **Bounded frame pool:** read-only native pixels, separate cursors/credits per consumer, and reclamation after the final reference is released. Reuse resize, crop, and normalization results only under exact transformation keys. Never silently substitute lower-resolution inputs.
4. **Grouping control:** compatible tasks can merge immediately, wait briefly, decode independently, or split and replay when a branch falls behind. Charge startup and switching costs; use hysteresis to avoid repeated switching.
5. **Supply control:** bound decode lookahead using short-term ready-batch and TPU input-wait observations. Sharing hit rate alone is insufficient.
6. **Correctness and failures:** include asset versions, decoder/color parameters, and timestamp rules in compatibility keys. Use independent acknowledgements, idempotent tasks, and reference release on cancellation. Retries must neither reclaim shared frames prematurely nor double-count useful completions.

## Decision model: research specification, not an implemented algorithm

For a sharing group G, estimate the independent/shared decode-work difference ΔD, additional copy/network cost C, retained memory M, waiting latency L, and switching cost S. A short-window optimization subject to resource budgets could minimize:

`predicted TPU input-idle + λd decode work + λc transfer + λm byte-seconds + λl deadline misses + λs switching`

Weights require consistent units or normalization and must be fixed using validation data, rather than adjusted to win each workload. Peak host memory, TPU HBM, per-task deadlines, and minimum service shares are separate constraints. Large prediction errors should trigger a conservative independent or static-sharing fallback.

The repository planner implements only an auditable local grouping-cost model, not this feedback loop. Its `ready_time` represents upstream preparation completion, not predicted future arrivals. Global resource contention and deadline guarantees require a real scheduler.

## Important counterexamples

- A TPU that never waits for input gains no additional compute capacity from sharing.
- Independent tasks already benefit from the OS page cache; disk-cache effects must not be counted as decode-sharing gains.
- Tasks can process the same asset at disjoint positions, with no overlapping decode work.
- Slow consumers can hold pixels long enough for memory, copy, or network costs to erase savings.
- A fixed sharing window and queue may suffice, leaving little value for a complex adaptive controller.
- Apparent speedups caused by dropping frames or changing color transformations are invalid comparisons.
