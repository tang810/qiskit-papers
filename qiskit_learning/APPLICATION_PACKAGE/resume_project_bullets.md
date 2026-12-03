# 简历项目条目

## 标题

**物理约束主动学习与 AI 科学研究审查：超冷原子 Hall 响应基准**

英文：**Physics-Constrained Active Learning and AI Research Review for Cold-Atom Hall Calibration**

## 两行版

构建面向 Harper–Hofstadter–Hubbard ladder 的物理约束主动学习框架，将 Hall 磁通反转奇对称、平台起点不确定度、冻结盲测与数据溯源整合进可复现工作流。

基于公开大体系 DMRG、有限 ED 与合成 prospective 运行完成多策略、多 seed 和漂移/失败率敏感性分析；实现 AI 物理研究审查基准，识别有限尺寸夸大、处理后 observable 误用、病态比值、seed 挑选和 holdout 泄漏。

## 四条版

- 设计 flux-odd Gaussian process，将 `D_H(U,t_y,-phi,tau)=-D_H(U,t_y,phi,tau)` 写入后验，并比较平台导向、最大方差、hybrid 与随机策略。
- 在公开 `(L=200)` DMRG reference 上完成 20-seed 样本效率与平台起点验证；保留小体系 ED 中先验失配的负结果。
- 建立含噪声、漂移、失败运行、shots 与时间成本的合成 prospective 闭环，并报告假设敏感性。
- 构建 8 类可执行 AI 物理研究审查案例，输出规则、严重度、证据、修复建议和验收条件。

## 关键词

`Cold atoms · Quantum simulation · DMRG · Exact diagonalization · Gaussian process · Active learning · Uncertainty quantification · Reproducibility · Scientific evaluation · Python · Codex / AI coding agents`

## 边界句

> 结果为公开 DMRG reference 与显式合成运行上的离线验证；尚未将其表述为真实冷原子实验的时间节省。
