# 期刊选择

首选 **ACM Transactions on Multimedia Computing, Communications, and Applications (TOMM)**。其[官方作者指南](https://tomccap.hosting.acm.org/guide.html)把 multimedia computing 中的 systems support 明列为收稿范围。本文能给该刊读者的价值是可复现的、保持输出语义的视频处理系统研究：知道何时等候共享、何时立即解码、何时释放而后重算。TPU 是验证这一权衡的平台。

备选 **Future Generation Computer Systems**：同刊已发表 [Switchboard](https://doi.org/10.1016/j.future.2026.108768)，说明主题契合，也意味着需要与其持久 worker 和微批机制直接比较。若最终贡献转向集群资源管理，可优先考虑该刊。以上按范围和最接近论文判断，未估计录用概率。

**目前不建议投稿。** 第一关：不同来源的真实视频、至少两个真实下游任务、校验完整帧序列，使用公平且温热的持久解码器。第二关：用慢消费者和有界内存负载证明拆合策略优于调优的静态策略；报告失败区间。第三关：若标题/摘要声称提高 TPU goodput，需固定 TPU 配额和任务混合，真实测得 input-wait、每 chip-hour 按时完成数与 p99。如果只能证明主机 CPU 节省，就围绕媒体服务成本写作并删去 TPU 加速主张。投稿格式与费用在实际提交时复核。
