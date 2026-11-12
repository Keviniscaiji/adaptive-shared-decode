# Adaptive Shared Decode

**When Does Sharing a Video Decode Pay Off? Waiting, Retention, and Sequential Replay**

A reproducible measurement study of software video supply, prepared for **Multimedia Tools and Applications (MTAP)**. The study examines grouping delay, bounded pixel retention, keyframe dependencies, and measured CPU costs. Decoding here means media decoding, not LLM token decoding. This repository contains no internal production data and makes no measured TPU-utilization claim.

[Signed manuscript](paper/manuscript.pdf) · [Editable submission source](paper/submission-source.zip) · [Experimental supplement](paper/supplementary.zip) · [Reproduction guide](paper/ARTIFACT.md) · [Cover letter](paper/cover-letter.txt)

## Evidence and scope

- Dispatch: 105 FFmpeg trials and 42 follow-up trials with deadline/contention calibration.
- Retention: 480 bounded-retention trials on 16 public clips, with pixel-identity checks.
- Indexed replay: 360 controlled-GOP trials on eight clips, plus exact small-scale enumeration.
- Next use: 2,592 real-decoder comparisons of retention rules, not complete-system comparisons with Vidformer.
- Native 1080p: 180 timed trials with hashing and 180 sensitivity trials excluding hashing, in a Linux guest.
- MTAP extension: real CPU comparisons of keyframe-distance admission on three natural clips extended to 600 frames and a continuous two-minute animated-film prefix. The 240 timed trials and 80 pixel-validation runs use short and long prefixes from the same encoded assets. A further 36 bracketed trials investigate film timing drift. See `benchmarks/long.json` and `paper/long-results.tex`.

Output counts are not CPU time. Color conversion, seeking, policy overhead, and terminal cache drain can change policy rankings. The Linux container runs on a shared Apple M1 Pro host, not an isolated physical server. Controlled ticks do not represent elapsed time in an asynchronous service. The long-film evidence is a single-content case study.

## Reproduction entry points

```sh
python3 -m unittest discover -s tests -v
python3 scripts/verify_long.py
python3 scripts/verify_tables.py
python3 scripts/long_summary.py
python3 scripts/long_table.py
python3 scripts/blocked_summary.py
python3 scripts/blocked_text.py
python3 scripts/package_paper.py
tectonic paper/manuscript.tex
```

Plotting requires matplotlib. Real decoding uses the documented Linux image with pinned PyAV and NumPy versions. See [ARTIFACT.md](paper/ARTIFACT.md) for source downloads, hashes, encoding, resource limits, and execution commands. `scripts/verify_long.py` checks archived measurements against output-count models; it does not regenerate CPU measurements.

`paper/manuscript.tex` is the modular maintenance source. Submission archives expand it into one main TeX file and include the official Springer class, bibliography style, and vector figures. `paper/anonymous.pdf` is an optional anonymized reading copy; MTAP's single-blind review uses the signed main manuscript.

## Review and submission status

[Citation audit](docs/citation-audit.md) · [MTAP/Gemini revision audit](docs/mtap-review.md) · [Related work and distinctions](docs/related-work.md) · [Submission requirements and author checklist](docs/journal.md)

The confirmed affiliations are Google, Amazon, and Inferact, all in the USA. The corresponding author has confirmed no funding and no competing interests. Cities/states, individual contributions, and all-author final approval remain author-checklist items. No journal submission has occurred. A private GitHub link does not replace reviewer-accessible supplementary material.

Substantive OpenAI Codex and Google Gemini assistance is disclosed in Methods. Measurements come from executed trials; modeled counts are distinguished from measurements. AI review does not replace author accountability or formal peer review.

The original research direction and small-scale exact grouping prototype remain in the [proposal](docs/proposal.md), [roadmap](docs/roadmap.md), and `shared_decode/planner.py`. They support future asynchronous-service and accelerator experiments, not claims of completed production validation.
