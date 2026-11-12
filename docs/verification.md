# Verification status

Historical snapshot: 2026-11-05. See the README and MTAP revision audit for subsequent experiments.

| Claim | Status |
|---|---|
| Media dataflow, branch queues, and asynchronous TPU execution have precedents | Checked against primary sources; see related-work.md. |
| Simple decode sharing is sufficient novelty for a paper | Unsupported; established mechanisms and directly adjacent systems exist. |
| Adaptive sharing has an unresolved novel contribution | A candidate hypothesis requiring full-paper comparison, not an established priority claim. |
| The planner performs small-scale exact grouping using compatibility keys and GOP prefixes | Unit-tested; the local cost model is not an end-to-end scheduler. |
| Single-decode fan-out and repeated FFmpeg decoding deliver identical requested frames | Testable with benchmark_decode.py; findings must be tied to hardware and configuration. |
| TPU utilization or production throughput improves | Unverified: no local TPU, production traces, or real models were available. |
| Internal duplicate decoding is substantial and decoding is the main bottleneck | Unknown: the supplied context established TPU scarcity and asynchronous scheduling only. |

Synthetic workloads establish mechanisms only. The original FFmpeg baseline is synchronous decoding/fan-out, not a complete adaptive pipeline. No production benefit, acceptance probability, or speedup is guaranteed.

## Executed local checks

- `python3 -m unittest discover -s tests -v`: 11 checks passed, covering GOP prefixes, version isolation, arrival offsets, memory-driven splitting, request completeness/uniqueness, and deadlines.
- The example planner grouped the first three closely arriving tasks and handled the late task independently. This is analytical cost-model output, not measured performance.
- `python3 scripts/benchmark_decode.py --repeats 5 --output /tmp/shared-decode-baseline.json`: five alternating-order measurements completed, with matching consumer digests in every trial. Raw records: [local-baseline.json](../benchmarks/local-baseline.json).
- On the local synthetic clip, the independent path launched three decoders serially. Median end-to-end times were approximately 0.2174 s independently and 0.0731 s with one shared decoder, a ratio of about 2.98. This includes process startup and Python fan-out/hashing. It is not a pure decode speedup, a benefit against concurrent independent readers, or a TPU speedup. The short, highly overlapping sample supports no statistical generalization.
