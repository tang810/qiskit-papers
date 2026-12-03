# 项目卡｜Surface Code Decoder Benchmark

## 一句话

构建一个旋转表面码逻辑错误率基准：从含 circuit-level depolarizing noise 的稳定子电路采样 detector events，使用 MWPM 解码，并报告不同 code distance 下的逻辑错误率与 Monte Carlo 不确定度。

## 实现

- 基于 Stim 的 `surface_code:rotated_memory_x` 生成器构造 `d=3,5,7` 的 memory experiment；
- 注入 gate、数据比特、测量与 reset 相关的 depolarizing / flip noise 参数；
- 从 circuit 的 detector error model 构造 PyMatching decoder；
- 对每个 configuration 记录 raw observable flip、解码后 failure、`p_L` 与 binomial standard error；
- 使用三比特 repetition code 作为 syndrome/majority decoding 的教学型可验证起点。

## 关键边界

这不是硬件噪声表征、实时 decoder benchmark 或阈值研究。它评估的是固定噪声模型与有限 Monte Carlo 预算下的解码流程；结论必须限定在该条件下。

## 面试回答

`detector event` 是相邻 stabilizer measurement 的变化，而不是错误位置。MWPM 根据 noise model 给出的边权寻找最可能的 correction class；最终以预测 logical observable 与采样 logical observable 是否一致来定义 logical failure。
