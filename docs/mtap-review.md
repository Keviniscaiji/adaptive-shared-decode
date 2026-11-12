# MTAP revision and independent Gemini review

This revision addresses real CPU measurement of keyframe-distance admission,
continuous longer inputs, Springer formatting and explicit submission metadata.
Review requests use the configured Gemini CLI; generated criticisms are checked
against source and executed records rather than accepted as evidence by themselves.

## Review status

The first request audits the decoder and measurement code. A second request will
review the complete revised manuscript and measured summaries after all runs finish.

## Verification scope

- Separate pixel/PTS validation from timed paths, and match emitted counts.
- Preserve negative results and separate one-film evidence from three natural clips.
- Keep earlier citation audit; preprint attribution remains explicit in Prior work,
  without treating it as a peer-reviewed article.
- Check flattened source archives, references, equations, all figures and byline.
- Author locations currently include country only. Funding is confirmed absent by the corresponding author. Individual
  contributions remain explicitly pending rather than invented.

## Gemini Flash code review adjudication

Model: gemini-3.8-flash-medium, invoked through the configured `agy` CLI on
2026-11-11. All four relevant source files were supplied verbatim. This is an
external model review, not journal peer review.

| Finding | Verification and action |
| --- | --- |
| Due-frame eviction and cross-GOP preference | Valid heuristic limitations, not correctness defects. All delivery paths still validate pixels. Added explicit explanation; preserve producer-first semantics for equal-policy comparison. |
| Seek supposedly fails to flush decoder buffers | Rejected after checking [PyAV v16.0.1 input.pyx](https://github.com/PyAV-Org/PyAV/blob/v16.0.1/av/container/input.pyx#L254): seek calls flush_buffers, which flushes stream codec contexts. Exact PTS/pixel checks additionally validate these controlled assets. This does not prove arbitrary-codec seek behavior. |
| macOS sched_getaffinity failure | Linux execution is intentional. Added a clear CLI error directing users to the documented container instead of silently omitting affinity. |
| Possible producer-cost mismatch | Rejected: static_sweep uses next_use.simulate, whose prediction includes producer plus missed-request work. Both compared totals include producer work. |
| Process-wide conversion timer | Valid accounting caveat; it is process CPU during conversion calls, not an isolated hardware color-conversion counter. |
| Selector excludes distance candidate | Intentional two-rule baseline; name and scope remain explicit. No global-optimality claim. |
| Whole-file hashing memory spike | Changed input checksum verification to streaming file_digest outside the measured interval. Existing timing-path implementation is unchanged. |

The CLI review generated non-existent local source links in its response. Those
links are not evidence; the file contents above and publisher/library sources
were checked directly. Raw review text is retained in the local task workspace;
the artifact records this adjudication rather than presenting unverified claims
as established defects.

Springer bibliography adaptation: the stock numeric style ignores ACM `articleno`; explicit article identifiers were added to the Scanner and Switchboard notes so this metadata remains visible. The style itself is unchanged.

## Gemini editorial review adjudication

Model: gemini-3.8-flash-low. The draft was supplied with an explicit warning that
film timings were still in progress; no provisional film numbers were given.

1. **Publication dates:** rejected the claim that 2026/2027 dates imply fabricated
   papers. Current date is November 2026; the existing primary-source audit
   verifies NVP and Switchboard, including Switchboard's 2027 issue/2026 online
   distinction. Preserve verified publisher metadata.
2. **Uncoupled dispatch and retention:** accepted. Introduction and discussion now
   call them separate operating regimes and explicitly exclude a measured joint
   decision boundary or quantified effect of dispatch delay on holding time.
3. **Frame count versus CPU:** accepted clearer emphasis in abstract and diagnostic
   discussion. Do not attribute every small CPU difference specifically to planner
   cost without an identifying measurement.
4. **Static-rule accuracy:** accepted clearer warning that nominal irregular tests
   reduce to GOP-only choice. Rejected describing the harder synthetic grid as
   “true unconstrained operational accuracy”; neither grid estimates production.
5. **Tick order:** accepted an explicit decode/admit/read/release sequence. Due
   frames count against capacity at producer admission. Policies retain identical
   event ordering; no change to the executed experiment was required.
6. **Codec scope:** clarified output versus internal coded-picture work and scoped
   the GOP identity's empirical check to closed no-B-frame variants. The abstract
   iterator identity itself is not an internal-codec bound, including with B-frames.

Metadata policy check: MTAP recommends individual contribution statements; it does not prescribe a fabricated default. The unconfirmed contribution paragraph was removed from the manuscript and retained as an author-checklist item. No draft placeholders remain for funding or contributions. Cities and all-author approval still require author confirmation before actual submission.

## Final complete-manuscript and numerical review

Gemini 3.8 Flash (Low) reviewed the full revised TeX, all per-source long-video
summaries, all bracketed-film summaries and the primary-source citation audit.
The final prompt explicitly supplied the current date and verified online/issue
years. The following adjudication distinguishes evidence from model suggestions:

- Its alleged table discrepancy contained calculations that actually reproduce
  every cited displayed median after rounding. Retain the generated values;
  independently recheck the published rows against raw trials.
- The eight-output drain saving already belonged to the G=48 paragraph. Make
  that scope explicit again and add the five-output G=8 counterpart and exact
  two terminal hits. No count correction was needed.
- The manuscript already identifies 128 generated traces reused under six
  settings and disclaims production accuracy. No inferential test treats 768
  settings as independent samples; do not invent effective degrees of freedom.
- Reject its proposed causal explanation using the unblocked conversion gap
  (about 0.87 s), because those same rows suffer temporal imbalance. In the
  bracketed G=8 records, distance has 26 extra conversions and only 53–78 ms
  additional conversion-call CPU versus earliest within a block, against
  322–465 ms extra total CPU. Added these measured diagnostics without claiming
  that conversion alone explains the difference.
- Re-emphasize the selector's offline two-candidate scope. It was never a global
  optimum; preserve comparisons showing distance can beat its work count.
- Add that process CPU aggregates codec threads and is not wall speedup; serial
  callbacks omit inter-consumer queue/mutex contention. Do not claim the codec
  itself has zero thread contention.
- Retention-policy CPU differences in the bracketed film overlap residual
  same-rule timing variation. Explicitly avoid a significance claim or a
  universal recommendation of distance over earliest.

The complete extension contains 240 initial timed trials, 80 separate pixel/PTS
validation runs, and 36 bracketed timed trials. All six follow-up blocks and the
unstable initial film observations are retained. The independent anchor drift
reaches 7.3% (G=8) and 6.4% (G=48); this is a shared-host measurement limitation,
not a demonstration of hardware isolation. No actual journal submission occurred.

Final verification: all 276 timed records pass output-model checks, all 80 validation cases passed RGB/PTS checks, both new numerical tables match raw-data reductions, and the 11 planner tests pass. Signed and anonymous PDFs were rendered and inspected; references resolve, author notes and mathematical symbols are visible, and figure typography was enlarged for the journal layout. The flattened submission archive also compiles successfully.
