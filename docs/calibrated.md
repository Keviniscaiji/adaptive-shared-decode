# Calibrated retention experiment

This experiment tests whether an offline linear-surrogate optimizer helps real CPU time beyond output minimization and its tie breaking. It is a controlled host-side video-supply experiment, not an asynchronous accelerator service.

## Fixed design

- Inputs: the three previously archived native 1080p natural sources, 600 frames each, with unchanged GOP-8 and GOP-48 encodings.
- Calibration: seed 93000 selects 60 ordered positions and ordered follower delays. Two independent-reader runs per encoded asset estimate alpha = (process CPU - conversion-call CPU) / iterator outputs, and beta = conversion-call CPU / RGB conversions. Lambda is median(beta) / median(alpha).
- Evaluation: seeds 93001 and 93002, also 60 ordered positions per 600-frame asset. Neither evaluation timing nor performance rankings alter lambda.
- Capacity: two equal-size RGB frame slots, with producer admission before follower consumption.
- Compared rules: next use; preceding-keyframe distance; cursor-adjusted distance; exact output reference; lexicographic output-then-miss reference; calibrated weighted reference.
- Lexicographic control: set lambda = 1 / (n+1). Since output counts are integers and at most n misses are possible, output minimization has strict priority. This isolates conversion-saving tie breaking from a substantive trade of outputs for conversions.
- Correctness: one full-pixel/PTS validation per asset/schedule/policy, including independent readers (84 runs).
- Timing: three blocks per asset/schedule; each has an independent anchor, six randomized policies, then an independent anchor (288 timed runs). Separate calibration adds 12 timed probes. No blocks are excluded based on drift or policy performance.
- Environment: the existing read-only Linux container, no network, two permitted guest vCPUs, 2 GiB memory, two slice threads per decoder. This is still a shared Apple-hosted VM, not independent physical-server validation.

## Interpretation

The calibration is a crude aggregate cost decomposition. Alpha includes startup, seeks, checks and Python control work, so it is not an isolated per-picture decoder cost. Beta measures calls around RGB conversion, not hardware counters. The linear objective is exact only for this surrogate, not CPU time. Calibration and evaluation schedules are separated on the same asset; this is not transfer of calibration to unseen content.

The six policy runs in each block share its two independent anchors. Report individual source/schedule values before aggregating; seeds and timing repetitions do not increase the number of independent videos. The cursor baseline values a candidate using its distance from max(preceding keyframe, current follower position + 1). Its uniform conversion penalty does not change within-pool ordering. It does not account for interactions between future misses.

All planner execution is inside the measured policy time. Calibration is separate and must be reported as a deployment cost; it is not silently amortized into a claimed end-to-end speedup. The output reference and weighted reference both know the entire declared schedule. Comparisons with these references do not establish competitive online scheduling.

## Reproduction

Use the long-input preparation and Docker environment in `paper/ARTIFACT.md`, then run `python scripts/calibrated_cpu.py /inputs /output/calibrated-cpu.json` inside that container. The output records input hashes, implementation hashes, seeds, calibration records, all validation records and every timed block. Keep the original pilot in `benchmarks/frontier-cpu.json` separate.

## Executed outcome

All 288 comparison timings, 84 pixel validations and 12 calibration probes completed. `scripts/verify_calibrated.py` reconciles outputs, hits, source hashes, calibration arithmetic and all 36 blocks. No timing block was excluded. Calibration weights range from 0.470604 to 0.835515. The exact stability thresholds for (GOP, evaluation seed) are (8, 93001): 5; (8, 93002): 1; (48, 93001): 6; (48, 93002): 5. All weights lie strictly below their relevant threshold. The calibrated and lexicographic references select identical retained indices in all twelve conditions.

Observed lexicographic CPU ratios to bracketed independent readers are 0.856922 and 0.882344 at GOP 8 and 48, after the specified hierarchical median reduction. The calibrated ratios are 0.858386 and 0.883140. Maximum anchor drift is 7.4587%; small differences between identical-decision policies should not be treated as significant improvements. The calibration probes cost 33.539676 process-CPU seconds in total. No CPU benefit from calibration, production speedup, or accelerator-utilization improvement is established.

## Native Linux replication protocol (not yet executed)

The archived results above were collected in a macOS-hosted VM. A physical-host replication is pending access to an authorized Linux machine; this protocol is not an experimental result.

1. Use a dedicated physical Linux host or administrator-reserved cores. Record CPU model, architecture, kernel, NUMA and SMT topology, frequency governor, turbo policy, RAM and background load. `taskset` restricts affinity but does not exclude other tasks or interrupt work; document how cores and their SMT siblings are reserved. Do not change system-wide isolation or power settings on a shared host without its administrator.
2. Use a separate checkout and Python environment on that host, with the same PyAV/FFmpeg versions where available. Record exact interpreter, package and linked-library versions; cross-architecture differences must remain explicit. Run directly on Linux rather than inside a VM. Use the identical six encoded assets and `variants.json`; the harness verifies their hashes. Preserve the archived VM records.
3. From the repository root, run the unchanged harness with a host-specific output path, for example:

   ```sh
   taskset -c "$RESERVED_CPUS" python scripts/calibrated_cpu.py "$ENCODED_INPUTS" "$RUN_OUTPUT/calibrated-cpu-native.json"
   ```

   Set the three variables to the administrator-reserved CPU IDs, prepared input directory and an existing output directory. Keep the two decoder threads, capacity, seeds, calibration, 84 pixel validations and all 288 comparison timings unchanged. Record the actual memory limit; match 2 GiB with an administrator-provided cgroup if a matched-memory comparison is intended. Record CPU and memory cgroup settings, page-cache conditions and peak RSS. No system-wide cache flushing is required.
4. Verify the new record without replacing archived measurements:

   ```sh
   python - "$RUN_OUTPUT/calibrated-cpu-native.json" <<'PYCODE'
   import json, sys
   from scripts.verify_calibrated import verify
   verify(json.load(open(sys.argv[1])))
   PYCODE
   ```

5. Report each source/schedule and the same hierarchical median reduction separately for the native host. Retain every timing block and report anchor drift and calibration cost. Compare within-host normalized ratios and policy rankings, with absolute times and environment metadata alongside them. Do not pool cross-host timings or interpret one additional host as a population confidence interval. A native-host run alone cannot isolate virtualization overhead from architecture, codec-library or frequency differences.
