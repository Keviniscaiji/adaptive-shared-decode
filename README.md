# Adaptive Shared Decode

**When Does Sharing a Video Decode Pay Off? Waiting, Retention, and Sequential Replay**

A reproducible measurement study of software video supply. The study examines grouping delay, bounded pixel retention, keyframe dependencies, and measured CPU costs when multiple consumers process the same video.

[Manuscript](paper/manuscript.pdf) · [Submission source](paper/submission-source.zip) · [Experimental supplement](paper/supplementary.zip) · [Reproduction guide](paper/ARTIFACT.md)

## Experiments

- **Dispatch:** 105 FFmpeg trials and 42 follow-up trials with deadline/contention calibration.
- **Retention:** 480 bounded-retention trials on 16 public clips, with pixel-identity checks.
- **Indexed replay:** 360 controlled-GOP trials on eight clips, plus exact small-scale enumeration.
- **Next use:** 2,592 real-decoder comparisons of retention rules, not complete-system comparisons with Vidformer.
- **Native 1080p:** 180 timed trials with hashing and 180 sensitivity trials excluding hashing, in a Linux guest.
- **Longer inputs:** 240 timed trials and 80 pixel-validation runs on three natural clips extended to 600 frames and a continuous two-minute animated-film prefix. A further 36 bracketed trials investigate film timing drift. Short and long prefixes use the same encoded assets.

Output counts are not CPU time. Color conversion, seeking, policy overhead, and terminal cache drain can change policy rankings. The Linux container runs on a shared Apple M1 Pro host, not an isolated physical server. Controlled ticks do not represent elapsed time in an asynchronous service. The long-film evidence is a single-content case study. No TPU-utilization or production-throughput gain is claimed.

## Reproduction

```sh
python3 scripts/verify_long.py
python3 scripts/verify_tables.py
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
