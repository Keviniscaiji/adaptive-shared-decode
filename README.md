# Adaptive Shared Decode

**Decode-Aware Frame Retention for Video Analytics: Exact Offline References and CPU Trade-offs**

Exact offline references and real-decoder measurements for bounded pixel retention in multi-task video analytics. The study separates sequential replay cost, RGB conversion savings, and measured process CPU.

[Manuscript](paper/manuscript.pdf) · [Submission source](paper/submission-source.zip) · [Experimental supplement](paper/ESM_1.zip) · [Reproduction guide](paper/ARTIFACT.md)

## What this study contributes

**A cache hit can avoid RGB conversion without shortening replay.** This artifact makes that distinction testable with exact offline references for a declared, ordered follower:

- An output-minimizing reference reduces retention choices to requested-frame suffixes within each GOP.
- A conversion-aware reference minimizes outputs plus a per-miss penalty and allows useful earlier hits.
- A lexicographic control minimizes misses among output-optimal schedules, separating tie-breaking gains from output/conversion trade-offs.
- An exact output/miss frontier gives the conversion-weight interval over which that output-optimal pair remains optimal for the linear surrogate.

The proofs and assumptions are in the manuscript and [reference guide](docs/frontier.md). These solvers are baselines for bounded frame-retention research, not online schedulers or certified CPU optimizers. Existing systems already share decoding and preprocessing; no priority claim is made for reuse itself.

## Use the exact references

The solver uses only the Python standard library. Frame positions and keyframes are sorted, production tick is the sample index, and follower due ticks are nondecreasing. Production precedes consumption at the same tick.

```python
from shared_decode.frontier import plan, weighted_plan

# Retain sample index 0 (frame 1); the follower then emits 6 frames.
result = plan([1, 12, 13], [3, 4, 5], [0, 8, 16], capacity=1)
assert result["retained"] == [0]
assert result["follower_outputs"] == 6

# A non-suffix hit avoids one extra conversion without increasing outputs.
weighted = weighted_plan(
    [2, 3, 11, 15], [1, 6, 10, 10], [0, 4, 5, 17, 19],
    capacity=2, conversion_weight=1,
)
assert (weighted["follower_outputs"], weighted["misses"]) == (4, 1)
```

The conversion weight is in output-equivalent units, not seconds. State counts can grow combinatorially with capacity and overlapping lifetimes. See [model assumptions](docs/frontier.md) before applying the reference to another reader or consumer order.

| Reusable result | Evidence |
|---|---|
| Output and conversion-aware references | [Solver](shared_decode/frontier.py), [independent tests](tests/test_frontier.py), [exhaustive/model records](benchmarks/frontier.json), [weighted records](benchmarks/weighted-frontier.json) |
| Isolated rule comparisons | [Indexed trials](benchmarks/seek.json), [next-use trials](benchmarks/next-use.json) |
| Duration and timing stability | [Long-input records](benchmarks/long.json), [bracketed film records](benchmarks/blocked-film.json) |
| Exact-reference CPU pilot | [Pilot records](benchmarks/frontier-cpu.json), [verification](scripts/verify_frontier.py) |
| Complementary dispatch trade-off | [Dispatch records](benchmarks/window-trials.json), [deadline follow-up](benchmarks/dispatch-guard.json); manuscript appendix |

## Exact offline retention reference

The [model and proof](docs/frontier.md) derive a GOP-suffix reduction for output minimization and delimit its assumptions. An exact weighted reference also accounts for a synthetic per-miss conversion penalty; it allows useful non-suffix hits. These are offline reference solutions, not production schedulers or CPU-optimal policies. Validation includes 300 exhaustive output cases, 800 exhaustive weighted cases, 900 output-comparison conditions, 160 synthetic-weight sensitivity conditions, and a separate one-source CPU pilot with ten pixel-validation runs and 36 bracketed timings. The manuscript reports all limitations and distinguishes this exploratory extension from the earlier measurements.

```sh
python3 -m unittest discover -s tests -v
python3 scripts/frontier_experiment.py
python3 scripts/weighted_frontier.py
python3 scripts/verify_frontier.py
python3 scripts/frontier_figure.py
```

The unit tests use independent subset enumeration. The model commands regenerate exploratory records; the verification command checks archived pilot counts, and the plotting command regenerates the figure. Real decoding uses `scripts/frontier_cpu.py` with the existing long-input Linux environment.

## Calibrated evaluation

The [cross-source experiment](docs/calibrated.md) adds 288 bracketed timing runs, 84 separate pixel validations and 12 calibration probes on three native 1080p sources. Calibration and evaluation use separate schedules on each asset. The calibrated and lexicographic references retain exactly the same samples in all 12 evaluation conditions; exact stability intervals explain why calibration does not change the surrogate-optimal decision here. Observed lexicographic-reference CPU ratios to independent readers are 0.857 (GOP 8) and 0.882 (GOP 48). These are controlled host-side measurements, not production-throughput guarantees.

[Raw records](benchmarks/calibrated-cpu.json) · [Reduced measurements](benchmarks/calibrated-summary.json) · [Exact stability intervals](benchmarks/tradeoff.json)

```sh
python3 scripts/verify_calibrated.py
python3 scripts/calibrated_summary.py
python3 scripts/tradeoff_analysis.py
python3 scripts/calibrated_figure.py
```

## Experiments

- **Dispatch:** 105 FFmpeg trials and 42 follow-up trials with deadline/contention calibration.
- **Retention:** 480 bounded-retention trials on 16 public clips, with pixel-identity checks.
- **Indexed replay:** 360 controlled-GOP trials on eight clips, plus exact small-scale enumeration.
- **Next use:** 2,592 real-decoder comparisons of retention rules, not complete-system comparisons with Vidformer.
- **Native 1080p:** 180 timed trials with hashing and 180 sensitivity trials excluding hashing, in a Linux guest.
- **Longer inputs:** 240 timed trials and 80 pixel-validation runs on three natural clips extended to 600 frames and a continuous two-minute animated-film prefix. A further 36 bracketed trials investigate film timing drift. Short and long prefixes use the same encoded assets.

Output counts are not CPU time. Color conversion, seeking, policy overhead, and terminal cache drain can change policy rankings. The Linux container runs on a shared Apple M1 Pro host, not an isolated physical server. Controlled ticks do not represent elapsed time in an asynchronous service. The long-film evidence is a single-content case study. No TPU-utilization or production-throughput gain is claimed.

## Reproduction

Start with the archived-data checks; these require only Python 3.10+ and do not download videos or run a decoder:

```sh
python3 scripts/verify_long.py
python3 scripts/verify_tables.py
```

To regenerate figures, tables, archives, and the manuscript:

```sh
python3 scripts/paper_figures.py
python3 scripts/next_use_figure.py
python3 scripts/long_summary.py
python3 scripts/long_table.py
python3 scripts/blocked_summary.py
python3 scripts/blocked_text.py
python3 scripts/package_paper.py
tectonic paper/manuscript.tex
```

Verification and plotting use archived measurements; they do not rerun timed decoding. Plotting requires NumPy and matplotlib. Real decoding uses the documented Linux image with pinned PyAV and NumPy versions. See [ARTIFACT.md](paper/ARTIFACT.md) for source downloads, hashes, encoding, resource limits, and execution commands. New timing runs require fresh interpretation of the generated tables and narrative.

## Reusing and reporting results

Use the solvers as offline references for the explicitly documented reader and lifetime model. Report producer outputs, follower outputs, follower misses, capacity and event order alongside any CPU timings. Compare CPU with concurrent independent readers when evaluating dispatch, and include planning cost when evaluating retention. For the linear objective, use `shared_decode.tradeoff.pareto_plan` to inspect nondominated output/miss pairs and an exact rational stability threshold; this threshold is not a CPU-performance guarantee.

## Repository layout

| Path | Contents |
|---|---|
| `paper/` | Manuscript, bibliography, vector figures, source archive, and experimental supplement |
| `benchmarks/` | Raw measurements, input manifests, environment metadata, and derived summaries |
| `scripts/` | Experiment harnesses, verification, plotting, and packaging |
| `shared_decode/` | Replay accounting, exact offline references and stability intervals |
| `experiments/hd/` | Linux experiment image recipe |
| `tests/` | Independent small-instance and boundary checks |
| `docs/` | Reference-model assumptions and calibrated experiment design |

`paper/manuscript.tex` is the modular maintenance source. Packaging expands it into one main TeX file and includes the Springer class, bibliography style, and vector figures. Raw third-party videos are distributed by their original providers, not in this repository.

Generative-AI assistance is disclosed in the manuscript's Methods section. Measurements come from executed trials, and modeled counts are distinguished from measurements.

## Citation

This is an unpublished research manuscript; no journal acceptance or DOI is claimed. GitHub citation metadata is provided in [CITATION.cff](CITATION.cff). Cite the manuscript when discussing its findings; when reusing measurements or code, also record the repository commit and the benchmark files used.

```bibtex
@unpublished{gong_shared_decode,
  author = {Gong, Kaiwen and Zhang, Ruihao and Pang, Bo},
  title = {Decode-Aware Frame Retention for Video Analytics: Exact Offline References and CPU Trade-offs},
  year = {2026},
  note = {Unpublished research manuscript; accompanying code and measurements},
  url = {https://github.com/Keviniscaiji/adaptive-shared-decode}
}
```
