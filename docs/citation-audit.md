# Citation and claim audit, 2026-11-09

I checked all ten entries cited by both manuscript versions at `da937cb`. Each has an identifiable primary source. The original bibliography contains seven research works (including a preprint) and three software documents. The revised bibliography contains twelve entries after adding two contextual papers. The two manuscript versions use the same citations.

| Work | Primary evidence and claim checked | Disposition |
|---|---|---|
| VideoEdge | [Paper, §IV-C](https://www.microsoft.com/en-us/research/wp-content/uploads/2018/07/cascade.pdf), [IEEE DOI](https://doi.org/10.1109/SEC.2018.00016). Shared components of queries over the same camera trade resource use against accuracy. | PDF byline and DOI record specify Paramvir Bahl. Microsoft’s landing page uses Victor Bahl. Adopted published byline and verified pp. 115–131. |
| Switchboard | [Elsevier article](https://www.sciencedirect.com/science/article/pii/S0167739X26004024), [authors’ version](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6731496). Persistent decoder per execution unit, temporal micro-batches and caching query results. | Yong Liu and Junxing Zhang, available online 2026, FGCS 186 (Jan. 2027), article 108768. Specified what is cached. |
| Scanner | [Authors’ citation](https://scanner-research.github.io/publications.html), [paper](https://graphics.stanford.edu/papers/scanner/poms18_scanner.pdf). Sampling compressed video, dataflow operators and heterogeneous execution. | TOG 37(4), article 138, 13 pages, DOI 10.1145/3197517.3201394. |
| NVP | [CVF proceedings and paper](https://openaccess.thecvf.com/content/CVPR2026/html/Lee_Neural-Centric_Video_Processing_Pipeline_for_Unified_Multi-Task_Inference_CVPR_2026_paper.html). Learned representation supports downstream tasks without a conventional pixel decoding pipeline. | Confirmed all four authors and pp. 18555–18564. Added official link. |
| NVIDIA Video Search and Summarization | [RTSP documentation revision](https://github.com/NVIDIA-AI-Blueprints/video-search-and-summarization/blob/6792b88a9c4e357dacafe3e34910181740348b96/docs/real-time-vlm.mdx), “Shared RTSP Decode”. | Restricted statement to matching decode settings on the same live RTSP stream. |
| NVIDIA ACCV-Lab | [On-demand decoder sample](https://github.com/NVIDIA/ACCV-Lab/blob/77b1b9fdf895025405d0c1e5ba897efb7dd2a074/packages/on_demand_video_decoder/docs/sample.md), “GOP Caching”. The cached object is a serialized encoded bundle. | Cites avoided repeated demuxing; makes no pixel-cache performance claim. |
| Decord | [Project README](https://github.com/dmlc/decord/blob/d2e56190286ae394032a8141885f76d5372bd44b/README.md), VideoReader example using repeated indices in get_batch. | Scope is one batch. Software documentation revision years identify the cited file versions, not original project releases. |
| Perception Test | [NeurIPS proceedings PDF, title page](https://proceedings.neurips.cc/paper_files/paper/2023/file/8540fba4abdc7f9f7a7b1cc6cd60e409-Paper-Datasets_and_Benchmarks.pdf) and [official data release](https://github.com/google-deepmind/perception_test). | Replaced truncated byline with 24 authors in PDF order and cited proceedings volume 36. Dataset provenance does not establish representativeness of the 16 local clips. |
| Vidformer | [arXiv v1, §5.2.2](https://arxiv.org/html/2601.17221v1). Describes next-use eviction, a reserved need set, prefetch and decoder backpressure. | Cite as preprint. Experiment isolates one policy; there is no whole-engine comparison. |
| Haynes et al., VSS | [SIGMOD DOI](https://doi.org/10.1145/3448016.3459242), [paper §3.1](https://db.cs.washington.edu/projects/visualworld/vss.pdf), [original technical report](https://arxiv.org/abs/2103.16604). Costs include look-back dependencies when choosing physical fragments for a read. | Switched from the real technical report to SIGMOD 2021, pp. 685–696. Distinguished the storage system from NVIDIA’s similarly named software. |
| V2V (added) | [ICDE paper](https://ixlab.github.io/v2v/v2v-winecki-nandi-icde-2024.pdf), [DOI](https://doi.org/10.1109/ICDE60146.2024.00449). Uses a grammar and heuristic optimizer for video query-result synthesis. | Distinct earlier work by the Vidformer authors. No attribution of Vidformer’s pool manager to V2V. |
| Belady (added) | [IBM Systems Journal paper](https://doi.org/10.1147/sj.52.0078), 5(2), 78–101. Classical offline replacement of equal-cost pages. | Clarifies the origin of farthest-next-use and the difference between miss count and variable video replay cost. |

The five additional research papers named in the original related-work notes also have identifiable primary sources: [VStore](https://arxiv.org/abs/1810.01794), [Llama](https://mast.stanford.edu/pubs/llama_a_heterogeneous_serverless_framework_for_auto_tuning_video_analytics_pipelines/), [Nexus](https://yuchenjin.github.io/papers/sosp19-Nexus.pdf), [TASM](https://db.cs.washington.edu/projects/visualworld/tasm.pdf), and [Pathways](https://research.google/pubs/pathways-asynchronous-distributed-dataflow-for-ml/). This check establishes their existence. It is separate from checking every manuscript citation in context.

## Independent reading and remaining issues

Gemini 3.8 Flash compared the original ten entries and cited sentences to the primary-source records retrieved for this audit. Its independent reading agreed on the source identities, software scope and principal metadata corrections. Gemini did not independently fetch those pages. Its proposed VideoEdge page range (16–31) disagreed with the DOI deposit (115–131). Its sample Perception Test entry supplied an incorrect fourth author and unsupported pagination. We used the NeurIPS paper byline and did not adopt the suggested pages.

* The closest systems have different execution semantics. Only a next-use rule was isolated. No evidence establishes whole-system superiority over Vidformer or Switchboard.
* On the producer-first sweep, the static rule wins 1,570/2,324 contested conditions versus 1,467/2,324 for a GOP-only threshold (67.6% versus 63.1%). Configurations share 32 generator seeds. These percentages describe the chosen grid, not an independent production success rate.
* The third keyframe-offset baseline, the contested-case rates, and the effect of event order are iterator-count model results. Real decoder CPU has been measured for several other policies. The offset policy still lacks a corresponding timed comparison.
* The sixteen source videos are a convenience sample. The three native 1080p clips use short prefixes in a guest on the same machine. There is no production request trace, TPU measurement or end-to-end measurement of joint dispatch and retention.
* The configured dispatch cutoff may be exceeded by wake-up and launch jitter. A limit on retained entries excludes incoming frames, decoder surfaces and other transient allocations. Clarified these definitions in the text.

As an artifact check, all 16 source hashes matched and the salted filename sort over the available 119 validation clips reproduced the archived 16 in order. The offset baseline totals and the timestamp-only HD ratios reproduced from the released scripts and records. The signed copy’s address footnote also contained doubled commas from empty country fields. The revised footnote uses the supplied organizations and email addresses. Author locations for submission metadata remain unspecified.

In a separate web spot-check Gemini reported the correct VideoEdge byline and pp. 115–131, but supplied an incorrect IEEE document number. The verified [IEEE record](https://ieeexplore.ieee.org/document/8567661/) is 8567661. Gemini found the shorter proceedings-index form “Adrià Recasens” for Perception Test; the PDF byline used here reads “Adrià Recasens Continente.” Gemini could not retrieve Switchboard and inferred that its DOI did not exist. Both the [publisher article](https://www.sciencedirect.com/science/article/pii/S0167739X26004024) and the [Crossref DOI record](https://api.crossref.org/works/10.1016/j.future.2026.108768) identify that exact paper. The failed lookup is not evidence against its existence.


## MTAP update, 2026-11-11

The status comments above describe the November 9 snapshot. The new revision
adds real CPU runs of the distance policy and contiguous 1080p prefixes up to
120 seconds. Source files, pixel checks and results are in the long-video
artifact; timing drift on the single film prompted a separately archived
bracketed follow-up. These additions do not establish production or accelerator
performance. The published-work list now contains eleven numbered references;
Vidformer remains explicitly attributed as a linked preprint in the main text,
following MTAP's distinction between published and unpublished references.
The shared bibliography retains all twelve metadata entries for provenance.
