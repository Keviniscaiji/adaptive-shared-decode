# Experimental plan and rejection criteria

This is the prospective validation plan, not a report of completed experiments.

## Gate 1: establish the bottleneck

Collect authorized, de-identified traces covering ordinary and peak periods. Required fields include anonymous task/asset IDs, asset versions, arrival/ready/dispatch/completion times, frame/PTS requests, GOP intervals, decoder CPU time, bytes read/copied, retained memory, model batches, TPU completion events, and input wait. Record clock semantics and hardware configuration. Do not classify all idle time as input starvation.

Plot repeated decode work, coverage of sharing opportunities, arrival offsets, stage service times, and TPU input-wait components. First calculate an ideal zero-overhead sharing bound; stop if even that bound has no practical value.

## Fair baselines

| Baseline | Requirements |
|---|---|
| B0: independent decoding with bounded prefetch | Tune batches, CPU threads, prefetch, and compilation caches equally. Do not use a deliberately synchronous weak baseline. |
| B1: static sharing | Decode once with bounded per-consumer queues. Sweep window and queue sizes and select parameters on validation data. |
| B2: shared-frame LRU/TTL | Explicit budgets and hit/copy accounting test whether ordinary caching suffices. |
| B3: proposed policy | Match resources and semantics; include model, controller, copying, and replay costs. |
| O: ideal sharing reference | Label omniscient or zero-overhead assumptions. Use only to diagnose bounds and gaps, not as a deployable baseline. |

Initially vary media-supply policies while holding TPU scheduling and model batching fixed. Evaluate joint scheduling in a separate ablation to preserve attribution.

## Workload matrix

- One, two, four, or eight tasks; frame overlap from none to complete.
- Arrival offsets from simultaneous to beyond cache residency; consumer speed ratios of 1×, 2×, and 10×.
- Short/long GOPs, B-frames, variable frame rate, and multiple resolutions. Add codecs incrementally without assuming universal hardware support.
- Independently constrain host memory, CPU decoders, network bandwidth, and TPU count.
- Low load, near saturation, bursts, cancellation/retries, and one slow branch.
- Expect gains in high-overlap, supply-limited cases and bounded degradation in low-overlap or inference-limited cases.

## Metrics

The primary metric is useful completions per TPU chip-hour at fixed quality and SLO. Report heterogeneous tasks separately; do not hide starvation by adding easy tasks. If weights are used, fix them in advance and also report unweighted results.

Secondary metrics include end-to-end p50/p95/p99, deadline misses, TPU input wait, device busy time distinguished from useful computation, CPU core-seconds, actual output/dependency frames, peak and byte-second memory, network/copy bytes, replay counts, switching counts, and per-class fairness.

Separate cold/warm compilation and file-cache conditions. Synchronize asynchronous frameworks such as JAX only at necessary measurement boundaries. Enqueue-only timing overstates throughput; synchronization after every operation destroys asynchronous execution. Describe startup, steady state, and drain separately.

## Correctness

Consumers must receive the same asset version, timestamps, pixels, and preprocessing configuration as the independent baseline. Use per-frame digests with the same backend. If different hardware decoders introduce numerical differences, specify pixel tolerances in advance and also assess model outputs. Preserve output quality, required-frame completeness, and cancellation semantics.

## Continue or reject

A team may preregister an engineering threshold, such as at least 10% more useful throughput than the strongest feasible static baseline without unacceptable p99, memory, or quality degradation. This 10% is an illustrative decision threshold, not a prediction or industry standard.

If CPU cost falls but TPU goodput does not improve, narrow the contribution to media-supply cost. If only extreme synthetic overlap benefits, do not claim production applicability. If tuned B1/B2 policies match performance, stop pursuing a complex controller.

Use at least five random seeds or independent replay windows in this prospective evaluation. Report paired differences and intervals. Use whole videos or workload windows as sampling units; frames within one video are not independent production samples.
