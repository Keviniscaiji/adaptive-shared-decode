# 期刊选择

首选 **ACM Transactions on Multimedia Computing, Communications, and Applications (TOMM)**。其[官方作者指南](https://tomccap.hosting.acm.org/guide.html)把 multimedia computing 中的 systems support 明列为收稿范围。本文能给该刊读者的价值是可复现的、保持输出语义的视频处理系统研究：知道何时等候共享、何时立即解码、何时释放而后重算。TPU 是验证这一权衡的平台。

备选 **Future Generation Computer Systems**：同刊已发表 [Switchboard](https://doi.org/10.1016/j.future.2026.108768)，说明主题契合，也意味着需要与其持久 worker 和微批机制直接比较。若最终贡献转向集群资源管理，可优先考虑该刊。以上按范围和最接近论文判断，未估计录用概率。

**目前不建议投稿。** 第一关：不同来源的真实视频、至少两个真实下游任务、校验完整帧序列，使用公平且温热的持久解码器。第二关：用慢消费者和有界内存负载证明拆合策略优于调优的静态策略；报告失败区间。第三关：若标题/摘要声称提高 TPU goodput，需固定 TPU 配额和任务混合，真实测得 input-wait、每 chip-hour 按时完成数与 p99。如果只能证明主机 CPU 节省，就围绕媒体服务成本写作并删去 TPU 加速主张。投稿格式与费用在实际提交时复核。

## 稿件交付更新

已完成面向 TOMM 的 CPU 媒体系统测量稿，见 [PDF](../paper/manuscript.pdf)。原提案中的 TPU 验证门槛仍适用于 TPU 性能主张。本稿给出可审阅的主机解码结论、真实素材、常驻读取器与可以预测输出帧数的受控实验。署名、单位、基金、潜在利益冲突及与既有投稿的关系须作者核实。ACM 通用 manuscript 格式与 TOMM 历史作者指南并存，提交时以当前投稿入口实际显示的匿名和版式要求为准。当前提供匿名稿，尚未向期刊递交。

查重更新：Vidformer 已实现有界像素池、基于下一次使用的淘汰及 GOP 调度。VSS 已将依赖帧回溯纳入成本。当前可辩护的贡献是条件化的策略排名反转和工作量核算。scripts/retention_oracle.py 的精确枚举表明在 GOP=8 时两规则选择器输出 51 帧，受相同预算约束的最优值为 44；三个 GOP 设置中最大命中数均可与最少输出数同时达到。现有稿件不宜据此宣称优于已有系统。建议暂停正式投递，直到不规则到达、不同采样和同等信息的强策略对照能够显示额外价值。

已补同等信息的下次使用淘汰规则对照（六条不规则有序轨迹、两种容量）。长 GOP 下中位少输出 9.0% 帧，主机 CPU 比为 0.980；此时固定 recent 也达成全部帧收益。只有 GOP=8 显示同一编码间隔内按轨迹切换有额外价值，但合计只省 7/689 帧，中位 CPU 没有提高。建议仍以测量论文评估 TOMM，暂不按新调度器或 TPU 提升论文投稿。未比较 Vidformer 完整执行引擎。

2026-11-08 修订补入原生 1080p Linux 容器重复实验和静态规则的失败区间。ACM 现行作者政策要求研究过程中实质使用 AI 时在 Methods 说明具体用途，已将实验设计、实现、运行、分析和图表披露移至两版均可见的方法节。参见 [ACM 作者政策](https://www.acm.org/publications/policies/new-acm-policy-on-authorship) 与 [ACM 对该政策的逐条引用](https://2027.sigcse-ts.acm.org/info/policies-ai)。新实验使用同一物理 Mac 上受约束的 Linux 虚拟机，未测物理服务器、长视频或 TPU。
