# Reproducing the manuscript

The PDF is generated from the ACM single-column manuscript source. Five vector figures come from trial records. The anonymous review copy is manuscript.pdf. The named copy is signed.pdf, built from signed.tex. signed-source.zip includes author metadata.

## Data and environment

Use Python 3.10+ on a POSIX host, FFmpeg with libx264, and PyAV, NumPy, and Matplotlib. The retention runs used Python 3.14.8, av 19.0.2 and NumPy 2.5.4. Figures used Matplotlib 3.11.2. FFmpeg version and machine metadata for the grouping experiment are recorded in its JSON. Use Tectonic or a LaTeX installation with acmart and BibTeX.

Acquire the validation MP4 files listed by name and SHA-256 under `inputs` in `benchmarks/retention.json` from the [official Perception Test release](https://github.com/google-deepmind/perception_test). The source recordings are attributed to the Perception Test creators and distributed separately by them. No video redistribution is required. The sample came from a previously available validation subset. It is a convenience cohort with a deterministic selection rule.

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
