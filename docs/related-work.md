# Related work and novelty boundaries

See the [citation audit](citation-audit.md) for source-by-source verification, bibliographic corrections, and evidence boundaries in the current manuscript. The following sections preserve the topic-selection assessments from November 5.

Search date: 2026-11-05. Only primary papers, author projects, and official documentation are included. Titles, sources, abstracts, or relevant passages were checked; this is neither an exhaustive search nor a replication of every work. Proposed distinctions remain hypotheses and do not establish priority.

| Work | Checked source | Constraint on this research |
|---|---|---|
| Scanner: Efficient Video Analysis at Scale (TOG/SIGGRAPH 2018) | [Author project and paper](https://graphics.stanford.edu/papers/scanner/) | Compressed-video sampling, dataflow, and heterogeneous pipeline scheduling already exist. A general video-pipeline framework is not sufficient novelty. |
| VStore: A Data Store for Analytics on Large Videos | [Author project](https://thexsel.github.io/p/vstore/), [paper](https://arxiv.org/abs/1810.01794) | Jointly optimizes ingestion, storage, retrieval, and consumer configurations. Task-aware video supply cannot broadly be claimed as new. |
| Llama: A Heterogeneous & Serverless Framework for Auto-Tuning Video Analytics Pipelines (SoCC 2021) | [Author project](https://mast.stanford.edu/pubs/llama_a_heterogeneous_serverless_framework_for_auto_tuning_video_analytics_pipelines/) | Optimizes video DAG configurations for cost/latency targets. Establish what additional decisions shared state and asynchronous consumers introduce. |
| Nexus: A GPU Cluster Engine for Accelerating DNN-Based Video Analysis (SOSP 2019) | [Author paper](https://yuchenjin.github.io/papers/sosp19-Nexus.pdf) | Covers invocation grouping, batching, and cluster inference. Distinguish shared pixels from shared model prefixes. |
| TASM: A Tile-Based Storage Manager for Video Analytics | [Author paper](https://db.cs.washington.edu/projects/visualworld/tasm.pdf) | Uses video layout to reduce pixel retrieval/decoding cost. The initial proposed design preserves the original layout. |
| Pathways: Asynchronous Distributed Dataflow for ML (MLSys 2022) | [Google publication page](https://research.google/pubs/pathways-asynchronous-distributed-dataflow-for-ml/) | Asynchronous TPU dataflow is established work. The candidate extension concerns interactions between media-supply state and downstream scheduling. |
| Neural-Centric Video Processing Pipeline for Unified Multi-Task Inference / NVP (CVPR 2026) | [Official CVF paper](https://openaccess.thecvf.com/content/CVPR2026/html/Lee_Neural-Centric_Video_Processing_Pipeline_for_Unified_Multi-Task_Inference_CVPR_2026_paper.html) | Directly addresses repeated decoding across tasks using a learned representation and adapters that bypass pixel reconstruction. Runtime sharing with existing formats and unchanged models requires a detailed full-paper comparison. |
| GStreamer tee / queue | [tee](https://gstreamer.freedesktop.org/documentation/coreelements/tee.html), [queue](https://gstreamer.freedesktop.org/documentation/coreelements/queue.html) | Decode-once fan-out and branch queues are mature mechanisms. Bounded queues can still block; frame dropping cannot silently improve throughput. |
| NVIDIA DeepStream | [Official plugin documentation](https://docs.nvidia.com/deepstream/text/DS_plugin_gst-nvstreammux2), [official source directory](https://github.com/NVIDIA/DeepStream/blob/main/src/gst-plugins/README.md) | Multi-input batching, branching, and metadata management exist. nvstreammux batches sources; it is not equivalent to sharing a decoder across tasks. |
| JAX asynchronous dispatch / profiling | [Asynchronous semantics](https://docs.jax.dev/en/latest/async_dispatch.html), [profiling](https://docs.jax.dev/en/latest/profiling.html) | Host submission time is not device execution time. TPU timing requires completion events or explicit synchronization boundaries. |

## Further full-paper investigation

1. Scanner/VStore sharing granularity, cache lifetimes, arrival assumptions, and scheduling details.
2. NVP representation-construction and adapter costs, and whether a comparison under original-format constraints is fair. Abstracts alone cannot establish lack of overlap.
3. Video-database multi-query optimization, materialized intermediates, and GOP-aware frame retrieval.
4. Shared state, slow-consumer isolation, admission control, and multi-tenant fairness in stream processing, beyond video-specific literature.
5. Public industrial decode services and frame caches; first establish whether the existing platform already implements an equivalent mechanism.

## A potentially defensible distinction

Preserve model and sampling semantics while dynamically merging or splitting decode groups according to consumer offsets and short-term input starvation, explicitly accounting for GOP replay, pixel residency, copying, and isolation. If prior work covers the same problem, narrow the contribution to TPU supply control, produce a measurement study, or abandon the novelty claim.

## Follow-up overlap search: claims to remove

This search covered multi-query video analytics, shared decoding, GOP caches, and deadline scheduling, including papers, source code, and vendor examples. Entries are in the [bibliography](../references.bib).

| Closest source | Existing coverage | Required distinction or comparison |
|---|---|---|
| [VideoEdge, paper §IV-C](https://www.microsoft.com/en-us/research/wp-content/uploads/2018/07/cascade.pdf) | Merges common prefixes of queries on the same camera, considering accuracy and resources. | Remove any claim to be first to decide sharing dynamically. Hold models and accuracy fixed and investigate asynchronous-arrival and downstream-wait costs. |
| [Switchboard](https://doi.org/10.1016/j.future.2026.108768) | Retrospective queries use persistent decoders, nearby-request micro-batching, and result caching. | A major algorithmic baseline: enable persistent workers, seeking, and micro-batching. Cold-start process-per-scan results are insufficient for whole-system superiority. |
| [NVIDIA VSS](https://github.com/NVIDIA-AI-Blueprints/video-search-and-summarization/blob/develop/docs/real-time-vlm.mdx) | Compatible requests on the same RTSP stream share a live decode pipeline. | Cross-request sharing already exists in industry. Include a baseline that joins compatible tasks to an existing stream immediately. |
| [NVIDIA ACCV-Lab](https://github.com/NVIDIA/ACCV-Lab/blob/main/packages/on_demand_video_decoder/docs/sample.md) | Shares compressed GOP bundles across processes, with asynchronous prefetch and batch reading. | Encoded-byte reuse and decoded-pixel reuse are different layers. Measure demuxing, decoding, residency, and copying separately. |
| [Decord](https://github.com/dmlc/decord) | Deduplicates repeated frame indices within a batch. | Taking a union of requested samples is not sufficient novelty. |
| [NVP, CVPR 2026](https://openaccess.thecvf.com/content/CVPR2026/html/Lee_Neural-Centric_Video_Processing_Pipeline_for_Unified_Multi-Task_Inference_CVPR_2026_paper.html) | Visual tasks share a learned video representation. | It changes representation; this study preserves media/model-input semantics. Raw throughput is not directly comparable. |

**Assessment at that stage: the original broad topic overlaps substantially with prior work.** A remaining question was whether downstream ready-batch levels could guide release/recomputation when replaying slow consumers costs decoding work and retaining pixels competes for memory. That search round implemented only a deadline-limited grouping window, not a pixel pool, slow-consumer splitting, or TPU feedback. It did not establish superiority over the systems above. Later retention measurements are documented in the manuscript and revision audit.

## MTAP revision: interpretation of the distance baseline

The keyframe-distance rule is an inexpensive dependency-cost heuristic: retain
frames farthest from their preceding indexed access point, breaking ties by
next use. Dependency-aware video-read costing is already established by VSS;
future-aware decoded-pixel retention is already present in Vidformer. We do not
claim these principles or the distance heuristic as unprecedented inventions.
The new comparison tests whether the earlier two-rule selector omits useful
admissions and whether modeled output savings survive real RGB24 CPU costs.
Longer prefixes also test whether the ranking was induced by terminal cache
drain. No head-to-head comparison with the complete VSS, Vidformer or
Switchboard engine is claimed; comparing isolated policy rules must remain
explicit in the paper and cover letter.
