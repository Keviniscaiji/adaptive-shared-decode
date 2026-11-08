# Adaptive Shared Decode

多任务异步视频流水线的自适应共享解码研究。Research scaffold, not a production runtime.

## 研究问题

在同一视频上运行多个独立视觉任务时，如何根据任务到达偏移、GOP 依赖、输出帧需求、消费者速度和内存预算，动态选择共享解码或独立解码，从而提高固定 TPU 配额下的有效吞吐？

这里的 decode 指 H.264/HEVC/VP9/AV1 等媒体解码，不是 LLM token decoding。假设解码发生在 CPU 或专用媒体设备上，TPU 执行下游模型；实际部署位置尚待测量。共享解码本身不会减少相同任务的模型 FLOPs。如果 TPU 已持续饱和，收益可能只体现在 CPU 成本和容量，而非 TPU 吞吐。

## 当前判断

**有条件值得做；创新性尚未证实。** 不应把“decode once, fan out”或“增加异步队列”作为贡献。最有希望的切口是：有界共享窗口 + 消费者隔离 + 面向 TPU 输入饥饿的在线控制，并与强静态共享基线比较。

截至 2026-11-05，已检索并核对一手论文/官方资料。详见 [相关工作](docs/related-work.md)、[提案](docs/proposal.md)、[实验与否决标准](docs/experiments.md)、[验证记录](docs/verification.md)。本仓库不含内部代码、业务 trace、真实模型或生产指标。

## 可运行内容

```sh
python3 -m unittest discover -s tests -v
python3 -m shared_decode.planner examples/requests.json
python3 scripts/benchmark_decode.py --repeats 3 --output /tmp/shared-decode-baseline.json
```

前两个命令仅需 Python 3.10+ 标准库。基线实验另外需要 PATH 中的 ffmpeg / ffprobe 及 libx264。

- `shared_decode/planner.py`：至多 8 个已到达请求的小规模精确分组参考实现。比较独立、全共享和成本驱动分组，考虑真实兼容键、GOP 前缀依赖与单组驻留预算。**不是在线调度器，也不预测 TPU 吞吐。**
- `scripts/benchmark_decode.py`：生成测试视频，实际运行 FFmpeg，对比重复解码与单次解码后分发；核对每个消费者收到的帧摘要。共享路径包含 Python 分发开销。**不包含 TPU 或背压。**
- `examples/requests.json`：合成输入，用于说明规划 API，不能作为生产收益证据。
- `docs/roadmap.md`：从测量、真实帧池到 TPU 验证的实施顺序。

## 论文定位（暂定）

**Adaptive Decode Sharing for Asynchronous Multi-Task Video Pipelines**

希望验证的贡献：在相同输入、模型、质量、TPU 数量和端到端 SLO 下，自适应共享能够比独立解码和有界静态共享完成更多有效任务，同时控制内存与长尾。尚无任何加速倍数或 TPU 利用率提升结论。

## 第二轮：并发与期限

[查重对照](docs/related-work.md) · [参考文献 BibTeX](references.bib) · [窗口实验](docs/window-results.md) · [目标期刊与投稿门槛](docs/journal.md)

运行：`python3 scripts/window_experiment.py /tmp/window-trials.json`。需要 POSIX 系统、Python 和含 libx264 的 FFmpeg。不同机器上的校准与时延会不同。原始记录：[105 次运行](benchmarks/window-trials.json)。

## 英文审稿稿与复现材料

[论文 PDF](paper/manuscript.pdf) · [LaTeX 源文件包](paper/submission-source.zip) · [实验附件](paper/supplementary.zip) · [复现说明](paper/ARTIFACT.md) · [投稿信](paper/cover-letter.txt)

论文聚焦 host 侧的解码与交付权衡。新增 480 次原始视频保留实验与 360 次 indexed-seek 实验，采用具有独立游标的两种确定性视觉操作。原始逐次结果在 benchmarks/。用给定采样与滞后选择策略是受控机制验证，不能据此声称生产 TPU 的吞吐收益。

The [next-use comparison](paper/next-use-results.tex) evaluates equal-budget policies on six irregular declared schedules and eight public clips. See the [artifact instructions](paper/ARTIFACT.md) for the raw trials, digest checks and paired CPU analysis.

The [1080p replication and static-policy sweep](paper/hd-results.tex) report measured CPU, RGB pool size and failures of a one-comparison GOP/lag rule. Reproduction commands are in the [artifact guide](paper/ARTIFACT.md).
