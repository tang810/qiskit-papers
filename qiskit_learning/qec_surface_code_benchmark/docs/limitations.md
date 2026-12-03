# 模型、统计与结论边界

- 使用的是 Stim 内置 rotated-memory circuit 和独立参数化 circuit-level noise，不拟合真实设备的空间相关、泄漏、漂移或非马尔可夫噪声；
- PyMatching 是已知 detector error model 下的离线 MWPM decoder；项目没有评估实时延迟、吞吐或硬件 decoder；
- `p_L` 来自有限 shots 的 Monte Carlo 估计，结果文件提供标准误差；低失败率区间可能需要显著更多 shots；
- 零失败计数仅意味着“在当前有限 shots 下未观测到失败”；图和 JSON 均额外报告 `3/N` 的近似 95% 上界。
- 不从有限的 `d=3,5,7` 与单一扫描外推 threshold；若讨论 crossing，必须增加码距、置信区间与预先定义的拟合/比较规则；
- raw observable flip 只是“未解码”参照，不是与所有 decoder 公平可比的完整基线。
