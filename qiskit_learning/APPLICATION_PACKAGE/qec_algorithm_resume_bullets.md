# 量子算法 / QEC 岗位简历项目顺序

## 1. Surface Code Decoder Benchmark｜Python · Stim · PyMatching

- 构建旋转表面码 memory experiment 的 Monte Carlo 基准，扫描 `d=3/5/7` 与多组 circuit-level depolarizing noise，统计 logical error rate 和 binomial standard error。
- 从 circuit detector error model 构造 MWPM decoder；以预测 logical observable 与采样 logical observable 的不一致定义 decoder failure，并和 raw observable-flip reference 并列报告。
- 保存配置 SHA-256、库版本、shots 和 failure counts；为零噪声、三比特 repetition code 单错误及 decoder 基线关系编写自动化测试。

**边界句：** 结果来自固定噪声模型的 stabilizer-circuit simulation，不代表真实硬件噪声表征，也不构成阈值结论。

## 2. 手写 VQE 与 Pauli 测量验证｜Python · Qiskit · SciPy

- 从 Pauli Hamiltonian、参数化 ansatz、逐项 expectation value 到经典优化独立实现双量子比特 VQE，并以 NumPy exact diagonalization 验证基态能量与 state fidelity。
- 手动实现 `ZI/IZ/ZZ/XX` 的 shot-based basis rotation 测量，对比不同 shots 下的能量统计偏差和精确 statevector 参考。
- 用单元测试覆盖 Hamiltonian、期望值与优化结果的关键一致性关系。

**边界句：** 项目运行于模拟器，展示量子算法与数值验证能力，不表述为量子硬件实验。

## 3. 物理约束主动学习：冷原子 Hall 标定｜Python · DMRG · ED · GP

- 将 Hall 磁通反转奇对称、冻结 holdout、输入 hash、QC 与多 seed 策略比较整合为可复现研究工作流。
- 保留有限 ED 先验失配和高漂移下策略失效的负结果，避免把数值运行夸大为真实实验加速。

**定位：** 展示研究设计、统计审查和可复现性；在 QEC 简历中排在算法项目之后。
