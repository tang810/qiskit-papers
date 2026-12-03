# 项目卡｜手写 VQE 与 Pauli 测量验证

## 定位

量子算法基础项目：从 Pauli Hamiltonian、参数化 ansatz、手写期望值计算、经典优化到精确对角化和 shots 验证，完整实现可审计的双量子比特 VQE 闭环。

## 证据

- 使用 `vqe_utils.py` 和 `10–15` 号脚本构建、优化并验证双量子比特 Hamiltonian；
- VQE 基态能量与独立精确对角化结果一致，报告能量误差及 state fidelity；
- 按 Pauli basis 手动测量 `ZI/IZ/ZZ/XX`，比较 100、1,000、10,000 shots 的统计误差；
- `tests/test_vqe.py` 覆盖关键计算关系。

## 简历边界

该项目展示 simulator 上的量子算法、测量与数值验证能力；不应写成真实量子硬件实验或量子纠错研究。
