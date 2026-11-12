# 相关工作与新意边界

最新稿件的逐条来源、书目勘误和证据边界见[引用核查记录](citation-audit.md)。以下保留 11 月 5 日选题阶段的判断。

检索日期：2026-11-05。仅收录一手论文、作者项目或官方文档；核对标题、来源及摘要/相关内容，不表示完成逐篇复现或穷尽检索。以下“区别”是待检验的定位，不能据此宣称首次。

| 工作 | 已核对来源 | 对本题的约束 |
|---|---|---|
| Scanner: Efficient Video Analysis at Scale (TOG/SIGGRAPH 2018) | [作者项目与论文](https://graphics.stanford.edu/papers/scanner/) | 已有压缩视频采样、数据流及异构流水线调度；通用视频流水线框架本身不是新意。 |
| VStore: A Data Store for Analytics on Large Videos | [作者项目](https://thexsel.github.io/p/vstore/), [论文](https://arxiv.org/abs/1810.01794) | 联动摄取、存储、读取及消费者配置；不能把“按任务需求优化视频供给”泛化成新贡献。 |
| Llama: A Heterogeneous & Serverless Framework for Auto-Tuning Video Analytics Pipelines (SoCC 2021) | [作者项目](https://mast.stanford.edu/pubs/llama_a_heterogeneous_serverless_framework_for_auto_tuning_video_analytics_pipelines/) | 已有成本/时延目标下的视频 DAG 配置优化；需证明共享状态及异步消费者造成的新决策。 |
| Nexus: A GPU Cluster Engine for Accelerating DNN-Based Video Analysis (SOSP 2019) | [作者论文](https://yuchenjin.github.io/papers/sosp19-Nexus.pdf) | 已覆盖模型调用分组、批处理、集群推理；共享像素与共享模型前缀应明确区分。 |
| TASM: A Tile-Based Storage Manager for Video Analytics | [作者论文](https://db.cs.washington.edu/projects/visualworld/tasm.pdf) | 已通过视频布局优化降低像素读取/解码开销；本方案初版保持原始视频布局。 |
| Pathways: Asynchronous Distributed Dataflow for ML (MLSys 2022) | [Google 论文页](https://research.google/pubs/pathways-asynchronous-distributed-dataflow-for-ml/) | 异步 TPU 数据流已是已有工作；我们的候选增量在媒体供给状态与下游调度的联动。 |
| Neural-Centric Video Processing Pipeline for Unified Multi-Task Inference / NVP (CVPR 2026) | [CVF 正式论文页](https://openaccess.thecvf.com/content/CVPR2026/html/Lee_Neural-Centric_Video_Processing_Pipeline_for_Unified_Multi-Task_Inference_CVPR_2026_paper.html) | 直接针对多任务重复解码，采用神经视频表示与适配器绕过像素重建；是重要相邻工作。拟研究已有媒体格式与不变模型上的运行时共享，仍需正文级逐项对照。 |
| GStreamer tee / queue | [tee](https://gstreamer.freedesktop.org/documentation/coreelements/tee.html), [queue](https://gstreamer.freedesktop.org/documentation/coreelements/queue.html) | 一解多路与分支队列是成熟机制。有限队列仍会阻塞；不能用丢帧暗中提高吞吐。 |
| NVIDIA DeepStream | [官方插件说明](https://docs.nvidia.com/deepstream/text/DS_plugin_gst-nvstreammux2), [官方源码目录](https://github.com/NVIDIA/DeepStream/blob/main/src/gst-plugins/README.md) | 多输入批处理、分支及元数据管理已有实现；nvstreammux 是多源组批，不等同跨任务共享解码。 |
| JAX asynchronous dispatch / profiling | [异步语义](https://docs.jax.dev/en/latest/async_dispatch.html), [profiling](https://docs.jax.dev/en/latest/profiling.html) | 主机提交耗时不等于设备执行耗时；TPU 端必须用完成事件或同步边界计时。 |

## 需要进一步做的正文检索

1. Scanner/VStore 的共享粒度、缓存生命周期、任务到达假设及调度细节。
2. NVP 的表示构建和适配器成本，能否在原始视频格式约束下公平比较；不能仅凭摘要判定无重叠。
3. 视频数据库中的 multi-query optimization、materialized intermediates、GOP-aware frame retrieval。
4. 流处理的共享状态、慢消费者隔离、缓存准入和多租户公平。不能只检索视频领域。
5. 工业 decode service/frame cache 的公开实现；先核查现有平台是否已经存在同等机制。

## 可站得住的候选区别

保持模型与采样语义不变，按消费偏移和短期输入饥饿动态拆合解码组，并显式核算 GOP 重解码、帧驻留、拷贝和隔离成本。若已有工作已覆盖相同问题，则应收缩到 TPU 供给控制、形成测量论文，或停止创新性主张。

## 追加查重：哪些主张应当删除？

本轮检索围绕 multi-query video analytics、shared decode、GOP cache、deadline scheduling，并检查论文、项目源码和厂商示例。文献条目见 [BibTeX](../references.bib)。

|最接近的来源|已覆盖|本研究必须补出的差异/对照|
|---|---|---|
|[VideoEdge，论文 §IV-C](https://www.microsoft.com/en-us/research/wp-content/uploads/2018/07/cascade.pdf)|同一摄像头多个查询的公共前缀可以合并；合并决策考虑精度和资源。|删除“首次动态决定共享”的表述。固定模型与准确度，观察异步到达和下游输入等待引起的代价。|
|[Switchboard](https://doi.org/10.1016/j.future.2026.108768)|回溯查询利用常驻 decoder、相邻请求微批合并及结果缓存。|最重要的算法基线。必须把持久 worker、seek、微批都打开；冷启动一进程一遍扫描的结果不够。|
|[NVIDIA VSS](https://github.com/NVIDIA-AI-Blueprints/video-search-and-summarization/blob/develop/docs/real-time-vlm.mdx)|相同 RTSP 流和兼容参数下，请求共享实时 decode pipeline。|工业上已有跨请求共享，首版应提供兼容任务立即加入已有流的基线。|
|[NVIDIA ACCV-Lab](https://github.com/NVIDIA/ACCV-Lab/blob/main/packages/on_demand_video_decoder/docs/sample.md)|跨进程共享压缩 GOP 包、异步预取、批量读取。|编码字节复用和已解码像素复用是两层；分别测 demux、decode、驻留、复制。|
|[Decord](https://github.com/dmlc/decord)|同批重复帧索引去重。|采样集合求并集不能作为创新。|
|[NVP，CVPR 2026](https://openaccess.thecvf.com/content/CVPR2026/html/Lee_Neural-Centric_Video_Processing_Pipeline_for_Unified_Multi-Task_Inference_CVPR_2026_paper.html)|多个视觉任务共享学习到的视频表示。|它改变表示，本研究保持媒体与模型输入语义；不能将两者的吞吐直接比较。|

**判定：原始宽题重复度高。** 尚值得检验的问题是：当恢复慢消费者需要重解码，而保留帧会挤压其他任务的内存时，下游 ready-batch 水位能否帮助选择释放/重算，使更多任务按时完成？本轮只实现了截止时间控制的合并窗口，尚未实现帧池、慢消费者拆分或 TPU 反馈。不能据此声明新机制已优于上述系统。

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
