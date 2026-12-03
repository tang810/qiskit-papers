# 物理约束主动学习用于超冷费米子 Hall 响应：当前研究报告

## 问题与目标

目标是在有限测量预算下，选择控制量

```text
U/t_x, t_y/t_x, synthetic flux phi, quench observation time tau
```

以更有效率地标定 Hall imbalance `D_H=P_y/J_x`，并定位强相互作用下向普适 Hall 平台的交叉。这里的“效率”被预先操作化为：在相同观测预算下，针对独立数值参考曲线的预测 RMSE 更低。

## 物理先验与模型

`FluxOddGaussianProcess` 是带观测误差的 RBF Gaussian process。对每条 `(U,t_y,phi,tau,D_H)` 观测，拟合时加入 `(U,t_y,-phi,tau,-D_H)`，从而使后验严格满足磁通反转奇对称。对强相互作用、稳态条件，采集函数还把不确定度加权至相对 `0.9 * 2/t_y*tan(phi/2)` 的交叉边界附近。

这不是无条件正确的先验，因此项目始终报告三类对照：

- 平台导向、物理约束主动策略；
- 仅最大化后验方差、保留磁通奇对称的策略；
- 随机扫描。

## 数据谱系

| 层级 | 来源 | 可做什么 | 不可主张什么 |
|---|---|---|---|
| 合成 planning surrogate | `synthetic_hall_mean` | 测试代码、时间变量、对称性 | 任何实验效率或新物理 |
| 小体系 ED | 三 rung、两粒子 Harper–Hofstadter–Hubbard ladder | 检验 Hamiltonian、淬火、比值稳定性 | 热力学普适性 |
| 公开图点 | Zenodo 7485725 Fig. 2–4 | 导入、误差传播、历史数据工作流 | 原始 TOF/SG 图像或逐 shot 分析 |
| 大体系数值参考 | Zenodo 7485725 Fig. S10B | (L=200) DMRG、管分布平均的样本效率验证 | 真实实验加速 |

Fig. 3/4 的实验点及 Fig. 2 时间序列均有论文定义的重标定因子，导入器保留了 `observable_transform`，默认禁止把它们当作未经处理的原始 `D_H` 用于平台声称。

## 公开大体系 DMRG 基准

Fig. S10B 给出零温、时间平均 `tau in [1,5]`、(L=200) 的 DMRG Hall 曲线，并提供 20k、25k、30k 总原子数对应的管分布平均。基准将这些确定性曲线作为理论 oracle，并显式加入 `0.05`（100 shots 时）的合成观测标准误差；所有数字都因此是**数值规划验证**，不是实验数据重分析。

20 个随机种子、30 次测量预算的结果：

| 管分布平均 | 主动 RMSE（均值 ± 样本标准差） | 随机 RMSE（均值 ± 样本标准差） | 主动胜率 |
|---|---:|---:|---:|
| 20k | 0.0144 ± 0.0025 | 0.0183 ± 0.0054 | 70% |
| 25k | 0.0147 ± 0.0033 | 0.0183 ± 0.0044 | 75% |
| 30k | 0.0145 ± 0.0024 | 0.0188 ± 0.0056 | 70% |

在 25k 曲线，10/20/30 次预算下的主动与随机均值 RMSE 分别为：

```text
budget     10       20       30
active     0.0545   0.0179   0.0147
random     0.1561   0.0322   0.0183
```

这是本项目当前最强的正面证据：当理论结构与强相互作用平台先验一致时，物理约束主动采样在公开的大系统数值参考上具有更好的样本效率。

## 平台起点：不能只看 RMSE

为直接检验“多快定位普适性交叉”，新增 `28_dmrg_s10_plateau_benchmark.py`。由于 Fig. S10B 是处理后的零温 DMRG 曲线，终点预先定义为：曲线达到最后五个 `U` 网格点的中位数的 90% 时的首个 `U`，而不是把该曲线冒充为裸 `D_H` 的无限相互作用解析极限。25k 条件下，该参考为 `1.04919`，201 点验证网格上的真起点为 `U/t_x=1.74966`。

20 个 seed、400 个 GP 联合后验抽样的起点绝对误差（均值 ± 样本标准差）如下：

| 测量预算 | 平台导向主动 | 随机扫描 |
|---|---:|---:|
| 10 | 0.2404 ± 0.2602 | 1.1789 ± 1.5054 |
| 15 | 0.1449 ± 0.1081 | 0.3392 ± 0.6064 |
| 20 | 0.1811 ± 0.0928 | 0.2206 ± 0.4095 |
| 25 | 0.1745 ± 0.0862 | 0.2009 ± 0.4080 |
| 30 | 0.1679 ± 0.0784 | 0.1153 ± 0.0736 |

为测试“先找交叉、再补全全局不确定度”的自然修正，基准还固定了 hybrid 策略：总观测数达到 15 后由平台导向采样切换为最大方差采样。它在预算 20/25/30 的起点误差为 `0.1745/0.1614/0.1581`，略优于纯平台导向的 `0.1811/0.1745/0.1679`，但仍在 30 次时输给随机的 `0.1153`（hybrid 对随机胜率 20%）。因此结论必须分开说：平台先验在低预算（10–25）更快定位此 DMRG 定义的平台起点；它不在高预算持续支配随机。后续应该预注册成本敏感 acquisition 或早停规则，而不是无限增加同一策略的测量预算。

## 必须保留的负结果

在三 rung、两粒子的 exact-diagonalization quench reference 上，30 次预算中：

```text
plateau-oriented active RMSE = 0.6072
variance-only active RMSE   = 0.7832
random RMSE                 = 0.4446
```

这表明上述热力学平台先验不能直接迁移到小尺寸零温模型。该结果是模型适用范围的证据，而非需要掩盖的失败。

## 复现命令

```powershell
.\.venv\Scripts\python.exe 21_prepare_zenodo_hall_data.py
.\.venv\Scripts\python.exe 22_prepare_zenodo_fig2_timecourse.py
.\.venv\Scripts\python.exe 24_dmrg_s10_active_learning.py
.\.venv\Scripts\python.exe 25_dmrg_s10_multi_seed_benchmark.py --seeds 20 --tube-average 20
.\.venv\Scripts\python.exe 25_dmrg_s10_multi_seed_benchmark.py --seeds 20 --tube-average 25
.\.venv\Scripts\python.exe 25_dmrg_s10_multi_seed_benchmark.py --seeds 20 --tube-average 30
.\.venv\Scripts\python.exe 28_dmrg_s10_plateau_benchmark.py --seeds 20 --posterior-samples 400
.\.venv\Scripts\python.exe -W error -m unittest discover -s tests -v
```

## 达到真实实验结论前的缺口

1. 获取未重标定的原始或逐批摘要数据，包括明确的 `tau`、误差条、成功/失败运行和实验时间成本。
2. 在模型选择前冻结物理上合理的盲测区域，而不是只做随机切分。
3. 人类审查每条下一点建议的可达性、激光/原子制备状态和安全边界；软件不得控制硬件。
4. 用预先定义的预算、误差和成本指标，比较主动策略、人工扫描和随机/均匀基线。

在这些条件达成前，正确表述是“DMRG 数值参考上的样本效率验证”，而不是“已缩短真实超冷原子实验时间”。

仓库现已提供 `30_freeze_hall_holdout.py` 和 `31_evaluate_frozen_hall_holdout.py`：前者用物理定义的 `U/t_x` 窗口冻结训练/测试数据行与输入 SHA-256，后者拒绝任何内容已变更的 CSV。它使第 2 项具备了可执行的审计机制，但在没有真实实验摘要的情况下，尚未产生真实盲测结果。

## 合成 prospective 闭环与成本模型

在没有运行日志时，`32_synthetic_prospective_cost_benchmark.py` 以 Fig. S10B DMRG 为 truth，生成明确标为 `SIM-*` 的合成运行。默认假设为：每个 accepted 点 500 shots、基础时长 8 分钟、失败概率 6%、随 attempt 正弦变化的漂移幅度 0.025；这些数字**都是开发假设，不来自论文或实验室**。rejected attempt 计入合成时间、但不进入 learner。

在预先声明的 DMRG 验证 RMSE ≤ 0.03 终点、20 个 seed、30 个 accepted 点的上限下：平台导向主动平均在 14.45 个成功点、273.8 合成分钟达到目标；最大方差与 hybrid 均为 14.25 个点、270.3 分钟；随机扫描仅有 85% seed 达标，达到的 seed 平均需要 20.53 个点、387.4 分钟。这说明流程能做“时间到精度”比较，但绝不能解释为真实实验节省了这些分钟数。

`33_synthetic_cost_sensitivity.py` 还扫描了失败率 `0/0.06/0.15` 与漂移 `0/0.025/0.06`（每个条件 10 seed）。随机策略在低漂移时也能达标但通常需要约 333–433 合成分钟；在高漂移 0.06 时其达标率降为 20–30%。主动策略并非始终最佳：在失败 15%、漂移 0.06 的最困难条件，纯主动仅 90% 达标，而最大方差和 hybrid 是 100%。因此应保留多策略基线，并在真实数据出现后校准这些假设，而不是把单一策略或合成分钟数当作物理结论。
