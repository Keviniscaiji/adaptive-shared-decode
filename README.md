# Adaptive Shared Decode

**Shared Video Decoding for Multi-Task Analytics: CPU Costs of Waiting, Retention, and Replay**

A reproducible measurement study of shared video decoding for multi-task analytics. The study examines grouping delay, bounded pixel retention, keyframe dependencies, and measured CPU costs when multiple consumers process the same video.

[Manuscript](paper/manuscript.pdf) · [Submission source](paper/submission-source.zip) · [Experimental supplement](paper/supplementary.zip) · [Reproduction guide](paper/ARTIFACT.md)

## What this study contributes

The reusable result is a way to evaluate decode sharing: **cache hits, avoided frame outputs, and CPU savings measure different things**. The manuscript derives forward-only replay cost from the last cache miss, tests how indexed keyframe dependencies change retention choices, and measures where those choices stop predicting CPU cost. It studies fixed consumer pixels rather than trading analysis accuracy for speed.

| Question | Evidence and reusable material | Boundary |
|---|---|---|
| Does waiting to share reduce completion time as well as CPU? | [Dispatch records](benchmarks/window-trials.json), [deadline follow-up](benchmarks/dispatch-guard.json), [harness](scripts/window_experiment.py) | Synthetic arrivals; calibrated deadlines are not guarantees |
| Which misses determine sequential replay cost? | [Retention records](benchmarks/retention.json), [harness](scripts/retention.py), manuscript replay identity | Presentation-order outputs, not internal coded-picture work |
| Does keyframe structure change policy rankings? | [Indexed trials](benchmarks/seek.json), [next-use trials](benchmarks/next-use.json), [distance baseline](scripts/offset_baseline.py) | Isolated rules, not complete competing systems |
| Do output savings translate into CPU savings on longer inputs? | [Long-input records](benchmarks/long.json), [bracketed film records](benchmarks/blocked-film.json), [environment](benchmarks/long-environment.json) | Three natural sources and one film; shared host |

Existing systems already share decode work and manage future frame needs. This study contributes controlled cost comparisons and reproducible counterexamples, not a priority claim for frame reuse or an optimal scheduler.

## Exact offline retention reference

The [model and proof](docs/frontier.md) derive a GOP-suffix reduction for output minimization and delimit its assumptions. An exact weighted reference also accounts for a synthetic per-miss conversion penalty; it allows useful non-suffix hits. These are offline reference solutions, not production schedulers or CPU-optimal policies. Validation includes 300 exhaustive output cases, 800 exhaustive weighted cases, 900 output-comparison conditions, 160 synthetic-weight sensitivity conditions, and a separate one-source CPU pilot with ten pixel-validation runs and 36 bracketed timings. The manuscript reports all limitations and distinguishes this exploratory extension from the earlier measurements.

```sh
python3 scripts/frontier_experiment.py
python3 scripts/weighted_frontier.py
python3 scripts/verify_frontier.py
python3 scripts/frontier_figure.py
```

The first two commands regenerate model records; the third checks archived pilot counts, and the fourth regenerates the figure. Real decoding uses `scripts/frontier_cpu.py` with the existing long-input Linux environment.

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

## Repository layout

| Path | Contents |
|---|---|
| `paper/` | Manuscript, bibliography, vector figures, source archive, and experimental supplement |
| `benchmarks/` | Raw measurements, input manifests, environment metadata, and derived summaries |
| `scripts/` | Experiment harnesses, verification, plotting, and packaging |
| `shared_decode/` | Replay accounting and retention-policy selection |
| `experiments/hd/` | Linux experiment image recipe |

`paper/manuscript.tex` is the modular maintenance source. Packaging expands it into one main TeX file and includes the Springer class, bibliography style, and vector figures. Raw third-party videos are distributed by their original providers, not in this repository.

Generative-AI assistance is disclosed in the manuscript's Methods section. Measurements come from executed trials, and modeled counts are distinguished from measurements.

## Citation

This is an unpublished research manuscript; no journal acceptance or DOI is claimed. GitHub citation metadata is provided in [CITATION.cff](CITATION.cff). Cite the manuscript when discussing its findings; when reusing measurements or code, also record the repository commit and the benchmark files used.

```bibtex
@unpublished{gong_shared_decode,
  author = {Gong, Kaiwen and Zhang, Ruihao and Pang, Bo},
  title = {Shared Video Decoding for Multi-Task Analytics: CPU Costs of Waiting, Retention, and Replay},
  year = {2026},
  note = {Unpublished research manuscript; accompanying code and measurements},
  url = {https://github.com/Keviniscaiji/adaptive-shared-decode}
}
```
