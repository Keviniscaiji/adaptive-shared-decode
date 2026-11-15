# Exact offline retention reference

This extension investigates a narrower question than general shared decoding: how much presentation-output work can any feasible pixel-retention schedule avoid for a declared, ordered follower? It is an offline reference, not an online scheduler or a CPU optimum. Novelty relative to all prior literature is not established.

## Model and suffix reduction

Sample i is produced at tick i and consumed at a declared nondecreasing tick d_i >= i. Production and admission precede consumption. Frames are strictly increasing, use equal-size slots, and may only enter the cache at production. The cache has C slots. A retained frame occupies its slot throughout the inclusive interval [i, d_i]. Decoder reference pictures and transient arrays are excluded from this budget.

For a GOP beginning at k with requested frames x_1 < ... < x_m, follower output cost is zero if all requests hit, and x_j - k + 1 when j is the last miss. This assumes the existing persistent, presentation-order, indexed reader; it is not the internal codec dependency graph.

**Suffix reduction.** There exists an output-optimal feasible retention schedule retaining only a suffix of requested frames within each GOP. For any feasible set, remove every retained request earlier than that GOP's last miss. This preserves the last miss, hence the output count, and can only reduce occupancy at every tick. Apply independently to every GOP. Frames admitted and later evicted before use may also be omitted without changing misses. This proves existence, not that every optimum has suffix form.

**Complementarity.** Avoided outputs are not additive per retained frame. With a GOP starting at 0 and requests at 4 and 8, retaining only 4 saves zero outputs; retaining only 8 saves four; retaining both saves nine. The marginal value of retaining 4 rises from zero to five once 8 is retained. Thus an independent keyframe-distance score omits interactions. This is a model property, not a claim to originate cost-aware caching.

## Exact implementation

`shared_decode/frontier.py` enumerates each GOP's requested-frame suffixes. A dynamic-programming state stores sorted outstanding release times and the best accumulated output saving. It checks inclusive occupancy at every production tick, then drops releases preceding the next GOP's first production. Histories with the same release times have identical effects on all future capacity checks, so keeping only the largest reward is exact. The algorithm enumerates all suffix choices and applies the reduction above.

State counts can grow combinatorially with outstanding lifetimes and capacity. No polynomial bound independent of capacity or competitive online guarantee is claimed. The proof does not apply unchanged to reordered follower requests, multiple followers, variable-size pixels, opportunistic caching of fallback outputs, open-GOP codec dependencies, or a CPU objective with per-hit conversion savings. In particular, removing a non-suffix hit can increase RGB conversion CPU even when output count is unchanged.

## Executed validation

Run `python3 scripts/frontier_experiment.py`. It compares the planner against all feasible retention subsets on 300 small cases (1--12 samples, capacities 0--4, irregular keyframes, ordered variable delays including same-tick use). It then evaluates 900 synthetic conditions using 100 separate seeds, three GOP settings and three capacities. These are modeled output counts, not real-decoder timing trials. `benchmarks/frontier.json` preserves every condition and planner timings. Seeds used for this exploratory comparison were not used to tune parameters; there are no fitted parameters.

The real-decoder pilot is `scripts/frontier_cpu.py`. It uses one native 1080p source, two GOP settings, one irregular 60-request schedule, a two-slot pool, ten separate full-pixel validation runs, and three bracketed timing blocks per GOP (36 timed runs). Timed process CPU includes planner execution and excludes hashing. Each block has independent-reader anchors before and after four randomized policies. This is a single-source pilot, not population evidence or an online-policy comparison. Input hashes and the full schedule are stored with the records.

## Closest conceptual precedents

- [Vidformer, Section 5.2](https://arxiv.org/html/2601.17221v1): future-aware decoded-frame pools, next-use replacement, GOP scheduling and backpressure. The isolated next-use rule here is not the full Vidformer engine.
- [VSS, Sections 3.1 and 4](https://arxiv.org/html/2103.16604): dependency-sensitive fragment retrieval and video caching.
- [Cost-Aware WWW Proxy Caching Algorithms](https://static.usenix.org/publications/library/proceedings/usits97/cao.html): classical cost-aware replacement; the proposed reference has set-dependent replay savings rather than fixed independent per-object miss penalties.
- [Dependency-Aware Online Caching](https://arxiv.org/html/2401.17146v1): online caching with dependencies and bypassing. Here retained RGB objects need not retain their coded dependencies, while a miss incurs cursor-dependent sequential outputs; the models are not interchangeable.
- [SAND](https://ina.kaist.ac.kr/projects/sand/): reuse of video preprocessing objects across training tasks. The current reference does not replace its view materialization or training scheduler.
- [Rethinking Video Storage for AI Training](https://arxiv.org/html/2610.33079v1): sparse codec reconstruction and representation redesign. This work holds the encoded representation and reader behavior fixed and optimizes retained pixel lifetimes.

These distinctions delimit the model. They do not certify priority for the suffix reduction or dynamic programming.

## Conversion-aware extension

`weighted_plan` minimizes follower outputs plus lambda times follower misses. The nonnegative lambda is in output-equivalent units. At each production, it either retains the sample until its declared release or marks a miss. A state tracks outstanding release times and the last missed position in the current GOP. A miss advances the last-miss frontier and adds its incremental output length plus lambda. At a new GOP the frontier resets to one before its keyframe. Identical states have the same feasible future transitions, making minimum-cost state merging exact. Unlike the suffix reduction, this supports earlier hits that only avoid conversion. It does not claim to model actual CPU with a single fitted parameter.

Run `python3 scripts/weighted_frontier.py` for 800 exhaustive case/weight checks and 160 sensitivity conditions. All exhaustive objectives matched. These synthetic weights were not fitted or selected using the real CPU pilot. The CPU pilot completed all ten pixel validations and all 36 timings; `python3 scripts/verify_frontier.py` checks output models, capacity and block structure. Its exact-policy normalized median CPU ratios were 0.8737 at GOP 8 and 0.8725 at GOP 48; this remains a one-source exploratory result.

## Parametric stability and a tie-breaking control

`weighted_plan(..., conversion_weight=1/(n+1))` lexicographically minimizes outputs and then misses: even eliminating all n misses cannot compensate for one extra output. This is a calibration-free control, not a measured CPU optimum.

`shared_decode.tradeoff.pareto_plan` computes nondominated (outputs, misses) pairs using integer multiobjective dynamic programming. For the lexicographic optimum (D0, M0), the largest nonnegative conversion-weight interval on which it remains surrogate-optimal ends at min((D-D0)/(M0-M)) over feasible pairs with fewer misses. If none exists, the interval is unbounded. The function returns an exact rational threshold, or null for an unbounded interval. At the endpoint another pair can tie; the threshold certifies optimal objective value, not uniqueness of retained frames. This is a standard parametric argument applied to the retention model, not a new general optimization theorem.

Independent unit tests enumerate feasible subsets, check the nondominated pairs, verify optimality below and at the threshold, and verify a strict competitor above a finite threshold. The certificate does not account for CPU-model error or unannounced schedule changes.
