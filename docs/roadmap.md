# Implementation roadmap

This records the original research plan. See the README and manuscript for completed measurements and current scope.

## Prepared foundations

- Related-work index and explicit novelty risks.
- A small GOP-aware reference grouping planner with correctness checks.
- FFmpeg repeated/shared-decode baselines with per-consumer frame-digest verification.

## Week 1: decide whether to proceed

1. Identify inference versus training tasks, decoder placement, and existing reuse mechanisms.
2. Profile TPU idle time and estimate overlapping decode work and a zero-overhead benefit bound.
3. Run real-video baselines with fixed inputs, caches, thread settings, and sampling semantics.
4. Compare the full Scanner, VStore, Llama, and NVP papers, especially asynchronous sharing and slow-consumer handling.

Deliver bottleneck and sharing-opportunity plots, strong static-baseline curves, and a continue/reject decision.

## Week 2: implement the smallest real mechanism

Build a GOP-window decoder, read-only bounded frame pool, per-consumer cursors/credits, and cancellation/reference release. The first version can use CPU inference with real models before adding a TPU consumer adapter. Separate frame-pool and downstream-batch budgets. Do not use unbounded queues or silent frame dropping.

## Week 3: adaptive control

Start with simple merge/split thresholds based on measured decode, copy, and residency costs. Add minimum residency and cooldown periods. Calibrate estimation errors through counterfactual replay. Introduce more complex optimization only if simple policies are insufficient.

## Week 4: fixed-TPU-budget validation

Use real models, fixed input quality, and fixed SLOs to compare B0/B1/B2/B3. Ablate memory control, consumer isolation, and TPU-ready feedback. Report failure regimes. Without real TPU measurements, make no TPU-utilization claim.
