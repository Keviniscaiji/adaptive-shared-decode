# Adaptive Shared Decode

**When Does Sharing a Video Decode Pay Off? Waiting, Retention, and Sequential Replay**

面向 **Multimedia Tools and Applications (MTAP)** 准备的软件视频供给测量论文。研究共享解码的等待成本、有界像素保留、关键帧依赖和真实 CPU 收益。这里的 decode 是媒体解码，不是 LLM token decoding。本仓库没有生产内部数据，也未测得或声称 TPU 利用率提升。

[署名主稿](paper/manuscript.pdf) · [可编辑投稿源文件](paper/submission-source.zip) · [实验附件](paper/supplementary.zip) · [复现说明](paper/ARTIFACT.md) · [投稿信](paper/cover-letter.txt)

## 证据与范围

- Dispatch：105 次 FFmpeg 实测，以及 42 次期限/竞争校准后续试验。
- Retention：16 段公开视频、480 次逐像素一致的有界保留实验。
- Indexed replay：8 段视频、360 次受控 GOP 实验，以及精确小规模枚举。
- Next-use：2,592 次真实解码对照；只比较保留规则，不冒充 Vidformer 完整系统对照。
- Native 1080p：Linux guest 内 180 次带哈希校验计时和 180 次不计哈希的敏感性实验。
- MTAP 扩展：关键帧距离策略的真实 CPU 对照；三段自然视频延长到 600 帧，一部动画使用连续两分钟。240 次计时与 80 次逐像素验证，短前缀来自同一编码文件；另以 36 次前后基准分块复测检查长影片的时间漂移。见 `benchmarks/long.json` 与 `paper/long-results.tex`。

输出帧数不等于 CPU 时间。颜色转换、seek、策略开销和视频结束时的缓存排空均可能改变排名。Linux 容器运行在共享的 Apple M1 Pro 主机上，不是隔离的物理服务器；控制 tick 也不代表真实异步服务的时间。单部动画的长视频结果按案例报告。

## 复现入口

```sh
python3 -m unittest discover -s tests -v
python3 scripts/verify_long.py
python3 scripts/long_summary.py
python3 scripts/long_table.py
python3 scripts/blocked_summary.py
python3 scripts/blocked_text.py
python3 scripts/package_paper.py
tectonic paper/manuscript.tex
```

绘图需要 matplotlib；真实解码采用文档中固定 PyAV/NumPy 版本的 Linux 镜像。原始素材下载、哈希、重新编码、容器资源约束和运行命令见 [ARTIFACT.md](paper/ARTIFACT.md)。`scripts/verify_long.py` 对照工作量模型检查全部新增记录；它不会重新生成 CPU 数据。

`paper/manuscript.tex` 是维护用模块化源文件；投稿 ZIP 自动展开为单一 TeX 主文件，包含官方 Springer 类文件、参考文献样式和矢量图。`paper/anonymous.pdf` 为可选匿名阅读版；MTAP 单盲审稿使用署名主稿。

## 审核与投稿状态

[参考文献存在性核对](docs/citation-audit.md) · [MTAP/Gemini 修订核对](docs/mtap-review.md) · [相关工作与差异](docs/related-work.md) · [投稿要求及待确认事项](docs/journal.md)

已按作者确认使用 Google、Amazon、Inferact，国家美国，无资助、无利益冲突。城市/州、真实个人贡献和全体作者最终确认仍需补齐。尚未向期刊提交；GitHub 私有链接不代替审稿人可访问的附件。

OpenAI Codex 与 Google Gemini 的实质性使用在稿件 Methods 中披露。实验值来自执行记录，模型输出与实测值分开标识；不以 AI 审核代替作者责任或正式同行评审。

原始研究方向和小规模精确分组原型保留在 [proposal](docs/proposal.md)、[roadmap](docs/roadmap.md) 和 `shared_decode/planner.py` 中，供后续真实异步/加速器验证使用，不属于已完成的生产验证结论。
