# Reproducing the manuscript

The PDF is generated from the ACM single-column manuscript source. Five vector figures come from trial records. The anonymous review copy is manuscript.pdf. The named copy is signed.pdf, built from signed.tex. signed-source.zip includes author metadata.

## Data and environment

Use Python 3.10+ on a POSIX host, FFmpeg with libx264, and PyAV, NumPy, and Matplotlib. The retention runs used Python 3.14.8, av 19.0.2 and NumPy 2.5.4. Figures used Matplotlib 3.11.2. FFmpeg version and machine metadata for the grouping experiment are recorded in its JSON. Use Tectonic or a LaTeX installation with acmart and BibTeX.

Acquire the validation MP4 files listed by name and SHA-256 under `inputs` in `benchmarks/retention.json` from the [official Perception Test release](https://github.com/google-deepmind/perception_test). The source recordings are attributed to the Perception Test creators and distributed separately by them. No video redistribution is required. The 16 selected filenames can be reconstructed from the 119 clips in the local validation subset used for the experiment. The published manifest fixes the cohort independently of access to that subset. It is a convenience cohort with a deterministic selection rule.

## Commands

From the repository root, put the 16 unmodified files in a local directory called `data`.

    python3 -m unittest discover -s tests -v
    python3 scripts/window_experiment.py /tmp/grouping.json
    python3 scripts/retention.py data /tmp/retention.json --manifest benchmarks/retention.json
    python3 scripts/seek_experiment.py data /tmp/seek.json
    python3 scripts/paper_figures.py
    tectonic paper/manuscript.tex

The plotting command reads the archived measurements in benchmarks/. Timing varies on re-execution. The window harness recalibrates its urgent deadline on the local machine. The retention and indexed benchmarks verify consumer digest equality. The indexed experiment uses the first eight entries of the retention manifest, checks source hashes and re-encodes in a temporary directory. Hardware decoders, trained inference models and TPU traces are outside this artifact. The two CPU visual operators are deterministic measurement probes.

## Files for the author

manuscript.pdf is the review copy. submission-source.zip contains the TeX source, BibTeX, and the figure PDFs. supplementary.zip contains executable experiment and figure scripts, the trial data and this reproduction note. The single-column anonymous setting is a preparation choice. Check the live journal portal for author identity, funding, disclosures, conflicts and article type when submitting. There has been no journal submission.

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
