# Reproducing the manuscript

The manuscript uses the Springer Nature journal template. Nine vector figures are generated from archived trial records. The canonical manuscript is `paper/manuscript.pdf`, built from `paper/manuscript.tex`.

## Data and environment

Use Python 3.10+ on a POSIX host, FFmpeg with libx264, and PyAV, NumPy, and Matplotlib. The retention runs used Python 3.14.8, av 19.0.2 and NumPy 2.5.4. Figures used Matplotlib 3.11.2. FFmpeg version and machine metadata for the grouping experiment are recorded in its JSON. Use Tectonic or a LaTeX installation with BibTeX and the bundled Springer class and bibliography style.

Acquire the validation MP4 files listed by name and SHA-256 under `inputs` in `benchmarks/retention.json` from the [official Perception Test release](https://github.com/google-deepmind/perception_test). The source recordings are attributed to the Perception Test creators and distributed separately by them. No video redistribution is required. The 16 selected filenames can be reconstructed from the 119 clips in the local validation subset used for the experiment. The published manifest fixes the cohort independently of access to that subset. It is a convenience cohort with a deterministic selection rule.

## Commands

From the repository root, put the 16 unmodified files in a local directory called `data`.

    python3 scripts/verify_long.py
    python3 scripts/verify_tables.py
    python3 scripts/window_experiment.py /tmp/grouping.json
    python3 scripts/retention.py data /tmp/retention.json --manifest benchmarks/retention.json
    python3 scripts/seek_experiment.py data /tmp/seek.json
    python3 scripts/paper_figures.py
    tectonic paper/manuscript.tex

The plotting command reads the archived measurements in benchmarks/. Timing varies on re-execution. The window harness recalibrates its urgent deadline on the local machine. The retention and indexed benchmarks verify consumer digest equality. The indexed experiment uses the first eight entries of the retention manifest, checks source hashes and re-encodes in a temporary directory. Hardware decoders, trained inference models and TPU traces are outside this artifact. The two CPU visual operators are deterministic measurement probes.

## Artifact contents

`manuscript.pdf` is the signed main manuscript. `submission-source.zip` contains a single expanded TeX file, the bibliography, Springer template files, and vector figures. `ESM_1.zip` contains experiment and plotting scripts, raw records, manuscript sources, figures, and this reproduction guide. The supplement can be extracted into a separate directory and used without Git history.

## Next-use policy comparison

Run `python3 scripts/next_use.py data benchmarks/next-use.json` then
`python3 scripts/next_use_figure.py`. The first command verifies the same
eight source hashes as the indexed experiment, generates six declared
irregular schedules, reads each encoded variant sequentially to construct
a pixel/PTS reference, and records 2,592 randomized real-decoder trials.
The second reduces repetitions within each clip/condition and generates
the vector figure and its numeric summary. Digest checks and output-count
checks run on every trial. Next use is an isolated admission/eviction rule,
not a build of Vidformer. CPU includes rule selection, PyAV reads and digest
generation; re-encoding, constructing the index, and reference work are excluded.

## Linux RGB24 replication and static policy sweep

Run `python3 scripts/static_sweep.py` in the PyAV environment. This writes
deterministic work counts for the regular grid, six previously used seeds,
and 128 additional irregular seeds. The nominal lag and step on irregular
traces are fixed at five ticks and four frames across seeds.

For the Linux replication, from the repository root prepare the three
checksummed native 1080p inputs using the same public manifest as above.
The raw video stays outside the artifact. For example, use the following
commands with absolute paths to the prepared inputs and output directory.

    python3 scripts/prepare_hd.py data /tmp/asd-hd-input
    mkdir -p /tmp/asd-hd-output
    docker build -t asd-hd-revision:1 experiments/hd
    docker run --rm --network none --cpuset-cpus 0,1 --memory 2g --read-only --tmpfs /tmp -e PYTHONDONTWRITEBYTECODE=1 -v "$PWD/scripts:/work/scripts:ro" -v "$PWD/shared_decode:/work/shared_decode:ro" -v /tmp/asd-hd-input:/inputs:ro -v /tmp/asd-hd-output:/output -w /work asd-hd-revision:1 python scripts/hd_experiment.py /inputs /output/hd.json
    cp /tmp/asd-hd-output/hd.json benchmarks/hd.json
    python3 scripts/hd_summary.py

PDFs in the manuscript source ZIP files include all figures used by the
corresponding TeX files. The supplement includes the Linux image build
recipe, trial records, tested static policy and summary script.

For the timestamp-only sensitivity run, repeat the Linux command with output
`/output/hd-nohash.json` and append `--timestamp-only`. The corresponding
archive is `benchmarks/hd-nohash.json`. Summarize it with
`python3 scripts/hd_summary.py benchmarks/hd-nohash.json`.

Reproduce the multi-GOP event-order sweep with `python3 scripts/review_sweep.py`
and the contention-calibrated dispatch follow-up with
`python3 scripts/dispatch_guard.py benchmarks/dispatch-guard.json`.
The former writes deterministic summary counts to `benchmarks/review-sweep.json`.
The latter records the calibration observations, group membership, deadlines and
individual latencies. The dispatch deadlines are recalibrated on each host.

Run `python3 scripts/offset_baseline.py` to reproduce the keyframe-distance baseline on the enumerated trace and the 768 additional irregular conditions.

## Long-video and keyframe-distance CPU comparison

The new experiment uses three original Perception Test sources (600 frames each)
and a continuous 120-second prefix of Big Buck Bunny (2880 frames at 24 fps).
No clip looping, concatenation, spatial upscaling or frame-rate conversion is used.
The 144-frame comparison prefix is decoded from the same longer encoded asset.
Two closed GOP settings, 8 and 48, disable B-frames and scene-cut access points.

Big Buck Bunny source: Blender Foundation (2008), CC BY 3.0,
https://www.bigbuckbunny.org/ . The original 1920x1080 H.264 MOV was obtained from
https://archive.org/download/big_buck_bunny_1080p_h264.mov/big_buck_bunny_1080p_h264.mov
because the Blender download host returned an access challenge. The manifest
records its SHA-256 and each derived asset's SHA-256; the raw videos are not
redistributed in this repository. Credit: (c) copyright 2008, Blender Foundation /
www.bigbuckbunny.org. License: https://creativecommons.org/licenses/by/3.0/ .

    python3 scripts/prepare_long.py data /path/to/bbb.mov /tmp/asd-long-input
    mkdir -p /tmp/asd-long-output
    docker run --rm --network none --cpuset-cpus 0,1 --memory 2g --read-only --tmpfs /tmp -e PYTHONDONTWRITEBYTECODE=1 -v "$PWD/scripts:/work/scripts:ro" -v "$PWD/shared_decode:/work/shared_decode:ro" -v /tmp/asd-long-input:/inputs:ro -v /tmp/asd-long-output:/output -w /work asd-hd-revision:1 python scripts/long_experiment.py /inputs /output/long.json
    cp /tmp/asd-long-output/long.json benchmarks/long.json
    python3 scripts/long_summary.py
    python3 scripts/long_table.py

Each of 80 unique policy/asset/horizon cases first verifies full RGB hashes and
presentation timestamps. The 240 timed trials exclude hashing, retain timestamp
checks, and include RGB conversion, pool handling, decoder creation and policy
planning. Index construction, encoding and reference generation are excluded.
The data are warm-cache, serialized producer/follower supply measurements, not
an end-to-end asynchronous service. Samples are every four frames; follower lag
is six ticks; capacity is two RGB frames. Decoder slice threading, affinity and
memory limits match the earlier 1080p experiment. All policies process the same
pixels. Three repetitions are reduced within each clip; the three natural clips
and the single animated-film case study are reported separately. Repetition is
not an independent content sample. Retained payload excludes transient arrays
and codec reference surfaces.

The offset rule retains the sample farthest from its preceding keyframe; ties
prefer earlier next use. It does not estimate marginal replay cost conditional
on the follower cursor. It is a heuristic, not an optimal decoder scheduler.

For the long-video extension, `benchmarks/long-environment.json` records the
executed container image ID, Python version and encoding FFmpeg build. The
original Docker recipe uses a floating Python base tag; an exact historical
image rebuild is not guaranteed solely by that tag. PyAV and NumPy versions are
pinned, and the executed runtime library versions are stored with the trial data.
The input file hash now uses streaming I/O; this changes only untimed preparation,
not the timed algorithm used for the archived results. Python 3.12 in the container
supports the checksum API. Conversion CPU is process CPU measured around array
conversion calls, not a hardware-isolated conversion counter.

Supplement caption: Executable decode-sharing experiments, public-source
identifiers and hashes, per-trial results, figure-generation scripts, and reproduction
instructions. Raw third-party videos are not included.

### Timing-drift follow-up on the two-minute film

After noticing substantial spread among identical-rule executions in the initial
film pass, we specified a separate three-block follow-up at both GOP settings.
Each block runs an independent reader, all four retention policies in a seeded
random order, then another independent reader. The policy CPU denominator is
the arithmetic mean of that block's two independent anchors. All 36 runs and all
six blocks are retained, regardless of anchor drift or policy result; the initial
240-run data are not discarded or overwritten. Pixel correctness was already
established on these exact assets and policies; the follow-up checks PTS and
model output counts. This normalization does not guarantee removal of nonlinear
within-block host variation. Blocks are timing repetitions on one film, not new
content samples.

Run the same container command with `scripts/blocked_film.py /inputs
/output/blocked-film.json`, then copy the output into `benchmarks/` and run
`python3 scripts/blocked_summary.py` and `python3 scripts/blocked_text.py`. Run this pass serially after other decode
experiments. Its seed is 1112, separate from the first pass. The original image,
CPU affinity, memory limit, codec settings and 720-sample trace are unchanged.

## Reuse and citation

The root README maps research questions to the corresponding raw records and harnesses. `CITATION.cff` provides manuscript and artifact metadata. The manuscript is unpublished; do not cite MTAP as an accepted publication or assign an unissued DOI. Record the exact Git commit and input manifests when reusing results. Repeated timings on the same source are not independent video samples. Keep the initial film measurements and the bracketed follow-up separate, as their normalization and experimental order differ.

## Exact offline references

See `docs/frontier.md` for assumptions, proof, reproduction commands and related models. `benchmarks/frontier.json` and `benchmarks/weighted-frontier.json` contain synthetic output/surrogate experiments; `benchmarks/frontier-cpu.json` contains the separate single-source 1080p CPU pilot. Run `python3 scripts/verify_frontier.py` to reconcile the pilot's output counts and bracketed timing groups. Run the documented Linux container with `python scripts/frontier_cpu.py /inputs /output/frontier-cpu.json` to repeat the pilot. Its inputs are the unchanged long-input variants. The CPU pilot uses only the output-minimizing reference; weighted-planner CPU benefits have not been measured.

## Calibrated cross-source experiment and stability certificates

`docs/calibrated.md` specifies the fixed design and calibration limitations. The harness `scripts/calibrated_cpu.py` uses the unchanged long-input variants and the existing Linux image. Calibration uses seed 93000; evaluation uses seeds 93001 and 93002. Execute it inside the documented container as `python scripts/calibrated_cpu.py /inputs /output/calibrated-cpu.json`. Copy the completed output into `benchmarks/`, then run:

    python3 scripts/verify_calibrated.py
    python3 scripts/calibrated_summary.py
    python3 scripts/tradeoff_analysis.py
    python3 scripts/calibrated_figure.py
    python3 -m unittest discover -s tests -v

Verification checks all calibration arithmetic, expected output/hit counts, pixel-validation records, bracket structure and executed-source hashes. The exact rational stability intervals concern the linear surrogate only. Figures report each source/schedule condition; aggregate medians give equal weight to each of the three sources. The appendix retains the dispatch experiment separately from the retention results.

Online Resource 1 is packaged as `ESM_1.zip`, matching the manuscript's supplementary-material caption. The editable main submission remains `submission-source.zip`. These are separate manuscript-source and experimental-supplement archives, not duplicated manuscript variants.
