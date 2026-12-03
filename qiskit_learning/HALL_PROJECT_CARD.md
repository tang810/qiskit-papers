# Physics-Constrained Active Learning for Cold-Atom Hall Calibration

> **投递量子算法 / QEC 岗位时的定位：** 这是“研究方法与可复现性”项目，建议排在 QEC 和 VQE 项目之后；它不应被表述为量子纠错研究。

## 一句话

将 Hall 响应代理量、磁通反转奇对称、强相互作用平台与实验数据治理写入主动学习闭环，构建一个从公开 DMRG 到未来冷原子实验摘要的可复现标定基准。

## 问题

双腿 Harper–Hofstadter–Hubbard ladder 的 Hall proxy `D_H=P_y/J_x` 依赖 `U/t_x`、`t_y/t_x`、归一化粒子密度 `n`、磁通 `phi` 与淬火时间 `tau`。`P_y` 是横向极化，`J_x` 是纵向电流；它们的比值可作为冷原子横向响应的无量纲代理量，但不是固体输运中直接测得的 Hall voltage 或 Hall resistance。其与后两者的对应还依赖驱动几何、密度、边界条件和稳态/线性响应定义。均匀扫参成本高，而黑箱优化会忽略 `D_H(phi)=-D_H(-phi)` 等物理结构，也难以提供可信的不确定度和停测依据。

## 我的贡献

- 实现 flux-odd Gaussian process：用反射观测使后验严格满足磁通反转奇对称；
- 实现平台导向、最大方差、hybrid、随机四种采样策略与多 seed 比较；
- 增加等预算的**均匀扫描**基线，以公开 Fig. S10B DMRG 曲线的有限窗口平台起点作为边界代理，报告主动策略与均匀扫描的绝对起点误差；
- 用解析合成模型、小体系 ED、公开 `(L=200)` DMRG 三层验证，不把任一层伪装为实验；
- 对平台起点使用 GP 联合后验而非独立误差条，报告区间与“未达阈值”概率；
- 建立数据 SHA-256、冻结式 holdout、运行质控、人工审查计划与无硬件权限的推荐输出；
- 构建带失败、漂移、shots、运行时长的合成 prospective 闭环，并扫描假设敏感性。
- 构建物理研究审稿基准：自动识别对称性遗漏、病态比值、处理后 observable 误用、有限尺寸夸大、seed 挑选和盲测泄漏。
- 对 `P_y/J_x` 使用含协方差项的 delta-method 不确定度传播，并以预声明的 `|J_x|/sigma(J_x)` 门限拒绝近零电流比值。

## 结果与负结果

在公开 Fig. S10B DMRG 数值参考上，物理约束策略在低测量预算的 RMSE 与平台起点定位上通常优于随机扫描；`28_dmrg_s10_plateau_benchmark.py` 同时输出等预算均匀扫描基线，避免把“随机更差”误写成“优于常规扫描”。合成成本模型中，在预定义 RMSE ≤ 0.03 终点下，主动/方差/hybrid 通常比随机更快达到目标。

同时保留两个关键负结果：三 rung ED 中平台先验不如随机；高漂移/高失败条件下纯平台导向策略也不总是最优。项目因此主张多策略对照，而非单一“AI 必胜”的叙事。

## 可复现性与诚实边界

公开曲线、其注入的规划噪声和所有 synthetic oracle 都严格标为“公开数据/理论复现”或“合成”；它们不是本人的冷原子实验。`n=1` 是当前公开 DMRG 一维曲线基准的归一化占位值，因此该基准不对密度依赖提出结论。

运行：

```powershell
.\.venv\Scripts\python.exe 34_reproduce_hall_project.py
```

它生成带输入/结果 SHA-256 的 manifest。所有现有正面结果是公开 DMRG 或显式合成仿真；项目**没有**声称已缩短真实冷原子实验时间。真实实验验证所需的最小摘要字段与导入流程见 `data/templates/prospective_hall_summary_template.csv`、`26_validate_hall_measurements.py` 和 `HALL_ACTIVE_LEARNING_PROTOCOL.md`。

## 面试展示建议

展示顺序：物理约束如何进入 GP → 主动采样如何对应平台问题 → DMRG 正面结果与 ED/高漂移负结果 → 冻结盲测和实验接口。重点不是“调用 AI”，而是把物理、统计不确定度、基准设计和实验可审计性放在同一个系统里。
