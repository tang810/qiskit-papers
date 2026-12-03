# 超冷费米原子 Hall 响应的物理约束主动学习

## 完整项目文档

> 项目定位：一个面向双腿 Harper–Hofstadter–Hubbard ladder 的、可复现的主动学习研究原型。它将 Hall 响应的物理对称性、平台交叉、统计不确定度、实验数据溯源和人类审核整合进同一条工作流。
>
> 诚实边界：本项目已经完成公开 DMRG、有限体系 ED 和显式合成 prospective 闭环上的离线验证；**没有**真实冷原子实验逐次运行数据，因此不能声称已缩短真实实验时间或发现新的实验物理结论。

---

## 目录

1. [研究动机与问题定义](#研究动机与问题定义)
2. [物理系统与可利用的先验](#物理系统与可利用的先验)
3. [研究假设与可检验终点](#研究假设与可检验终点)
4. [项目架构](#项目架构)
5. [数据来源、数据谱系与数据边界](#数据来源数据谱系与数据边界)
6. [核心模型：磁通奇对称 Gaussian process](#核心模型磁通奇对称-gaussian-process)
7. [采样策略与主动学习闭环](#采样策略与主动学习闭环)
8. [平台起点与不确定度](#平台起点与不确定度)
9. [三层离线验证](#三层离线验证)
10. [合成 prospective 实验台与成本模型](#合成-prospective-实验台与成本模型)
11. [数据治理、盲测与未来实验接入](#数据治理盲测与未来实验接入)
12. [完整结果与负结果](#完整结果与负结果)
13. [从零复现](#从零复现)
14. [文件与脚本索引](#文件与脚本索引)
15. [如何把项目用于求职、申请或面试](#如何把项目用于求职申请或面试)
16. [尚未完成的事项与下一阶段](#尚未完成的事项与下一阶段)

---

## 研究动机与问题定义

冷原子量子模拟实验经常面对高维控制空间：相互作用强度、横向隧穿、人工磁通、淬火时间、温度、原子数分布、成像质量和标定状态都会影响最终测得的 Hall 响应。若均匀扫描所有参数，实验时间会很快变得不可承受；若使用完全黑箱的优化，又会忽略已知物理规律，并给出难以解释、难以审核的建议。

本项目关注的任务是：在有限测量预算内，选择下一组最值得测量的控制量，尽快完成两件事：

1. 标定 Hall response surface；
2. 定位从弱相互作用到强相互作用 Hall 平台的交叉区域，并给出可信的不确定度。

每个候选控制点定义为：

```text
x = (U/t_x, t_y/t_x, phi, tau)
```

其中：

- `U/t_x`：相互作用强度；
- `t_y/t_x`：横向与纵向隧穿比；
- `phi`：每个 plaquette 的合成磁通；
- `tau`：以 `hbar/t_x` 为单位的淬火观察时间。

主要可观测量记为 Hall imbalance：

```text
D_H = P_y / J_x
```

`P_y` 为横向极化，`J_x` 为纵向电流。实际论文中的部分公开纵轴含重标定因子，因此项目严格区分“裸观测量”和“处理后的图级 observable”。

---

## 物理系统与可利用的先验

目标模型是两腿相互作用 Harper–Hofstadter–Hubbard ladder。其本质包含：

- 两条 leg 上的纵向 hopping `t_x`；
- 两条 leg 间的 rung hopping `t_y`；
- 带 Peierls phase 的人工磁通 `phi`；
- onsite Hubbard interaction `U`；
- 用于淬火产生电流的纵向 tilt。

本项目没有试图让机器学习“发现全部物理”，而是利用可验证的物理结构来降低样本复杂度。

### 1. 磁通反转奇对称

Hall 响应满足：

```text
D_H(U, t_y, -phi, tau) = -D_H(U, t_y, phi, tau)
```

这比一般意义上的数据增强更强：它是模型必须满足的物理约束。若只测量正磁通，模型仍应在负磁通给出符号相反的预测。

### 2. 强相互作用参考

在特定强相互作用、稳态和理想化条件下，裸 Hall imbalance 的参考形式为：

```text
D_H^universal = 2 / (t_y/t_x) * tan(phi/2)
```

它被用于平台导向采样的物理参照。需要强调：若输入数据的纵轴已经乘以 `tilde(t_y)/t_y` 或经时间平均处理，就不能直接拿该裸公式作为数值阈值。

### 3. 平台起点不是单纯拟合误差

研究问题通常不是“哪一处函数值最大”，而是“何时进入强相互作用平台”。因此项目将首个达到某一平台比例的 `U/t_x` 定义为导出物理终点，并对其后验不确定度做传播。

---

## 研究假设与可检验终点

### 主假设

在相同 measurement budget 下，使用磁通奇对称和平台先验的主动策略，可以比随机或均匀扫描更快达到预定义的响应精度或平台起点精度。

### 次假设

1. 奇对称约束改善未见负磁通区域的预测；
2. 平台导向采样在低预算时更快识别交叉；
3. 在模型失配、漂移或失败率较高时，纯平台导向策略可能不再最优，最大方差或 hybrid 策略更稳健。

### 预定义指标

- 全局验证曲线 RMSE；
- 标准化 RMSE；
- 95% 预测区间覆盖率；
- 平台起点绝对误差；
- 后验中从未达到平台的抽样比例；
- 达到预定义 RMSE 所需的成功测量数；
- 达到该精度的累计时间与失败运行数。

---

## 项目架构

```text
公开 DMRG / 处理后历史图点 / 未来实验摘要
                  │
                  ▼
        数据导入、来源标记、质量门
                  │
                  ▼
   Flux-odd Gaussian process + 测量误差
                  │
                  ├── 平台导向 acquisition
                  ├── 最大方差 acquisition
                  ├── hybrid acquisition
                  └── 随机基线
                  │
                  ▼
       推荐 / 后验 / 平台起点 / 停测资格
                  │
                  ▼
  人工审核 → 实验执行 → 原始数据存档 → 新摘要
```

软件没有激光、相机、磁场、Feshbach 控制或仪器联锁接口。算法只生成建议，任何真实运行都必须经实验人员审核。

---

## 数据来源、数据谱系与数据边界

### Zenodo 数据集

公开数据包位于：`data/zenodo_7485725/`。

下载 zip SHA-256：

```text
9D61EA38D9BC1D36D1424606648E8CF88F09C48AB8D8A49DC3589B9E0DC4AFD2
```

该数据集包含论文 Fig. 2–4 与 Supplementary Fig. S2–S10 的作图数据、DMRG 曲线和理论文件。它不包含原始 TOF / Stern–Gerlach 图像、逐 shot 原子分布、实验运行日志或标定记录。

### 数据层级

| 层级 | 数据 | 用途 | 不能声称什么 |
|---|---|---|---|
| 合成解析 surrogate | `synthetic_hall_mean()` | 测试接口、时间变量、对称性 | 实验效率 |
| 小体系 ED | 三 rung、两粒子 ladder | Hamiltonian/淬火/符号检查 | 热力学极限 |
| 公开处理后实验图点 | Fig. 2–4 | 导入与处理链验证 | 原始 shot 分析 |
| 公开大体系 DMRG | Fig. S10B | 样本效率和平台策略验证 | 真实实验提速 |
| 合成 prospective 运行 | DMRG truth + 假设噪声/成本 | 闭环、失败与成本逻辑 | 真实运行成本 |
| 未来实验摘要 | 实验室数据 | 盲测和真实验证 | — |

### 处理后 observable 的安全规则

Fig. 3、4 等纵轴带有 `tilde(t_y)/t_y` 处理因子。导入程序会保留 `observable_transform`。有该字段的 CSV 默认不允许作为裸 `D_H` 进行平台声称；用户必须显式传入 `--allow-processed-observable`，而该操作只允许探索性拟合，不改变数据本质。

---

## 核心模型：磁通奇对称 Gaussian process

核心实现位于 `hall_active_learning.py`。

### 输入与观测

```python
HallPoint(interaction, synthetic_tunnelling, flux, time)
HallObservation(point, hall_imbalance, standard_error, shots)
```

每条观测含报告的 `standard_error`，因此 GP 的协方差矩阵不仅包含核函数，也包含测量方差。

### RBF kernel

对两个控制点 `x` 与 `x'`，使用各向异性 RBF kernel：

```text
k(x, x') = a^2 exp[-1/2 Σ_d ((x_d-x'_d)/l_d)^2]
```

默认 length scale 覆盖 `U/t_x`、`t_y/t_x`、`phi`、`tau` 四个方向。它是透明、低依赖、可审阅的基线模型，不是深度神经网络。

### 将奇对称写入后验

对每条实际输入：

```text
(U, t_y, phi, tau, D_H, sigma)
```

额外加入：

```text
(U, t_y, -phi, tau, -D_H, sigma)
```

因此训练集本身反映了奇对称。测试确认同一模型对未见负磁通具有严格符号反转。

### 联合后验

除普通 `predict()` 外，项目实现 `predict_covariance()` 返回一组候选点上的后验联合协方差。这很重要：平台起点是整条曲线的函数，不能把每个 `U` 点的误差当作独立随机变量。

---

## 采样策略与主动学习闭环

### 平台导向主动策略

`choose_information_point()` 对候选点计算：

```text
acquisition = posterior_variance × plateau_proximity_weight
```

其中 `plateau_proximity_weight` 在预测响应接近 `0.9 D_H^universal` 时提高。该策略的目的不是寻找最大值，而是优先澄清交叉边界。

### 最大方差策略

`choose_max_variance_point()` 保留磁通奇对称，但不使用强相互作用平台先验。它用来回答：优势是来自主动学习本身，还是来自特定平台先验？

### Hybrid 策略

前 15 个 accepted observation 使用平台导向策略，之后改为最大方差采样。切换点必须在运行前固定，不能看到结果后调参并只展示最佳版本。

### 随机基线

从同一候选网格随机选取未测点。它不是弱基线：在某些高预算或小体系情形下，随机策略反而表现更好。

---

## 平台起点与不确定度

### 两种参考定义

对于裸 Hall imbalance，可用解析强相互作用参考：

```text
U_onset = first U with |D_H(U)| / |D_H^universal| >= 0.9
```

对于 Fig. S10B 这类经过处理的 DMRG 曲线，采用经验且预先声明的参考：曲线最后五个 `U` 点的中位数，再寻找首个达到其 90% 的 `U`。

### 后验抽样

`posterior_plateau_onsets()` 从 GP 联合后验采样完整曲线，并对每一条曲线计算平台起点。输出保留 `NaN`：当某一次抽样从未达到阈值时，不能悄悄丢弃。

`summarize_plateau_onsets()` 报告：

- 起点中位数；
- 95% 区间；
- 区间宽度；
- 有限起点概率；
- 未达到阈值概率。

### 停测资格

`29_assess_hall_plateau_readiness.py` 只接受严格质控的 prospective 数据。实验人员需要在查看当前后验之前冻结：平台参考、比例阈值、最大允许起点区间宽度、最大未达阈值概率。达到条件仅表示“进入人工停测复核”，而不是软件自行结束实验。

---

## 三层离线验证

### 第一层：合成解析 surrogate

`SyntheticHallExperiment` 提供含温度、失谐、时间 transient 与 shot-noise-like 不确定度的透明解析 oracle。它用于测试：

- 磁通反转；
- 时间变量；
- 采样预算；
- CSV 输入/输出；
- holdout 指标。

它从未被用作真实物理证据。

### 第二层：有限体系 exact diagonalization

`hall_ladder_exact.py` 实现固定两粒子、三 rung 的 Hubbard ladder。它显式构造 Hamiltonian，在 tilt quench 后计算 `J_x`、`P_y` 与比值。实现检查：

- Hamiltonian 厄米性；
- 磁通反转下电流不变、横向极化变号；
- `D_H` 的奇对称；
- `|J_x|` 过小时丢弃不稳定比值。

这个层级避免了只在手写解析曲线上开发算法，但它不是热力学极限。

### 第三层：公开大体系 DMRG

`dmrg_s10_oracle.py` 从 Fig. S10B 导入 `(L=200)`、零温、不同 tube-average 的 Hall 曲线。`InterpolatedDmrgExperiment` 使用插值作为 reference truth，并只为策略比较加入声明的合成 observation error。

DMRG 是当前最强的离线物理参考，但仍不是实时实验。

---

## 合成 prospective 实验台与成本模型

当没有真实运行日志时，项目通过 `prospective_simulator.py` 构造明确标记为 synthetic 的闭环。

### 合成记录

每次尝试会生成：

- `SIM-*` run ID；
- 合成 calibration ID；
- accepted/rejected 质量状态；
- 合成失败原因；
- 标准误；
- shots；
- 合成持续时间。

rejected attempt 会消耗时间，但不把虚构响应输入 learner。这模拟了真实实验中“失败也有成本，但没有可用标签”的事实。

### 默认假设

`32_synthetic_prospective_cost_benchmark.py` 默认使用：

| 假设 | 默认值 | 含义 |
|---|---:|---|
| accepted budget | 30 | 成功观测上限 |
| shots | 500 | 每个 accepted measurement |
| failure probability | 0.06 | 合成准备/成像失败率 |
| drift amplitude | 0.025 | 随 attempt 正弦漂移幅度 |
| base duration | 8 min | 每个尝试的基础时间 |
| RMSE target | 0.03 | 时间到精度终点 |

这些值是开发假设，不能解释为某个真实实验室的参数。

### 为什么报告时间到精度

固定 30 个 accepted 点时，不同策略可能花相似时间；真正与“减少实验成本”对应的是：首次达到预定义精度需要多少 accepted 点、多少失败尝试、多少累计时间。因此脚本按每个 observation prefix 计算验证 RMSE，并记录首次达到目标时的累计时间。

### 假设敏感性

`33_synthetic_cost_sensitivity.py` 扫描：

```text
failure probability: 0, 0.06, 0.15
drift amplitude:     0, 0.025, 0.06
```

这样可以避免由单一“有利的猜测”制造策略优势。

---

## 数据治理、盲测与未来实验接入

### 最小 prospective CSV

基础观测列：

```text
interaction,synthetic_tunnelling,flux,time,
hall_imbalance,standard_error,shots
```

严格 prospective 模式额外要求：

```text
run_id,timestamp_utc,source,calibration_id,raw_data_uri,quality_flag
```

其中：

- `source` 必须为 `prospective_experiment`；
- `quality_flag` 必须为人工确认的 `accepted`；
- `raw_data_uri` 必须指向实验室数据系统中的原始数据位置；
- `timestamp_utc` 必须为 ISO-8601；
- `calibration_id` 用于追溯哪一份标定适用。

模板：`data/templates/prospective_hall_summary_template.csv`。

### 质量门

`26_validate_hall_measurements.py --strict-prospective` 检查：

- 必需字段是否完整；
- 所有浮点数是否有限；
- `U >= 0`、`t_y > 0`、`tau >= 0`；
- 磁通非零；
- 标准误与 shots 为正；
- 运行、标定、原始数据与人工 QC 是否可追溯。

它输出带 CSV SHA-256 的 JSON 审计报告。它不能自动判断原始数据 URI 是否真的不可变，也不能判断物理标定是否正确；这些仍由实验室数据系统和实验人员负责。

### 冻结式 holdout

随机切分不适合作为论文最终盲测。`30_freeze_hall_holdout.py` 以预先定义的相互作用窗口冻结 test rows、train rows 和 CSV SHA-256。`31_evaluate_frozen_hall_holdout.py` 在评估前检查：

- CSV 内容未变化；
- train/test 行形成完整、不重叠分区；
- 处理后 observable 已被显式确认。

内容变化就拒绝运行，避免“数据变了但仍报旧盲测结果”。

### 人类审核计划

`27_plan_prospective_hall_measurement.py` 只从通过 strict QC 的数据生成 JSON 建议。它包含：推荐控制点、预测值、后验标准差、候选边界、输入哈希、必需人工复核项。它没有任何设备控制权限。

---

## 完整结果与负结果

### DMRG 全局 RMSE：20 seed、30 次测量

| Tube-average | 平台导向主动 | 随机 | 主动胜率 |
|---|---:|---:|---:|
| 20k | 0.0144 ± 0.0025 | 0.0183 ± 0.0054 | 70% |
| 25k | 0.0147 ± 0.0033 | 0.0183 ± 0.0044 | 75% |
| 30k | 0.0145 ± 0.0024 | 0.0188 ± 0.0056 | 70% |

解释：在大体系公开 DMRG、已声明合成测量误差的条件下，平台导向采样有较好的全局样本效率。它不代表真实实验效率。

### 25k DMRG：平台起点绝对误差

平台终点定义为最后五个 `U` 点中位数的 90%。参考值为 `1.04919`，201 点验证网格的真起点为 `U/t_x=1.74966`。

| Budget | 平台导向主动 | 最大方差 | Hybrid | 随机 |
|---|---:|---:|---:|---:|
| 10 | 0.2404 | 0.2338 | 0.2404 | 1.1789 |
| 15 | 0.1449 | 0.2009 | 0.1449 | 0.3392 |
| 20 | 0.1811 | 0.1844 | 0.1745 | 0.2206 |
| 25 | 0.1745 | 0.2009 | 0.1614 | 0.2009 |
| 30 | 0.1679 | 0.1614 | 0.1581 | 0.1153 |

重要结论：低预算时平台先验很有帮助；到 30 次时随机扫描反而更好。这反对“主动策略在所有预算都支配随机”的说法。

### 有限 ED 的负结果

三 rung、两粒子 ED quench reference，30 次预算：

```text
plateau-oriented active RMSE = 0.6072
variance-only active RMSE   = 0.7832
random RMSE                 = 0.4446
```

解释：热力学强相互作用平台先验不能直接迁移到极小尺寸、零温、有限粒子数系统。负结果被保留，因为它界定了算法适用范围。

### 合成时间到精度

默认合成假设、20 seed、RMSE target ≤ 0.03：

| 策略 | 达标率 | 达标成功点 | 合成分钟 |
|---|---:|---:|---:|
| 平台导向主动 | 100% | 14.45 | 273.8 |
| 最大方差 | 100% | 14.25 | 270.3 |
| Hybrid | 100% | 14.25 | 270.3 |
| 随机 | 85% | 20.53（仅达标 runs） | 387.4 |

这是对合成操作模型的结果，不是实验节省时间。敏感性扫描表明高漂移时最大方差或 hybrid 有时优于纯平台导向，因此实际部署必须同时比较策略。

---

## 从零复现

### 环境

本项目验证环境：

```text
Python       3.12.10
NumPy        2.5.3
Matplotlib   3.11.2
Qiskit       2.5.2
Qiskit Aer   0.17.2
```

安装：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 一键复现

```powershell
.\.venv\Scripts\python.exe 34_reproduce_hall_project.py
```

快速 smoke run：

```powershell
.\.venv\Scripts\python.exe 34_reproduce_hall_project.py --quick
```

默认模式会依次处理公开图点、跑 ED、DMRG 多 seed、平台起点、合成成本、敏感性和全部 unit tests，最后写入：

```text
results/hall_reproduction_manifest.json
```

该 manifest 含公开数据 zip 的 SHA-256 和每个 JSON 结果文件的 SHA-256。

### 单独运行关键脚本

```powershell
.\.venv\Scripts\python.exe 24_dmrg_s10_active_learning.py
.\.venv\Scripts\python.exe 25_dmrg_s10_multi_seed_benchmark.py --seeds 20 --tube-average 25
.\.venv\Scripts\python.exe 28_dmrg_s10_plateau_benchmark.py --seeds 20 --posterior-samples 400
.\.venv\Scripts\python.exe 32_synthetic_prospective_cost_benchmark.py --seeds 20
.\.venv\Scripts\python.exe 33_synthetic_cost_sensitivity.py --seeds 10
.\.venv\Scripts\python.exe -W error -m unittest discover -s tests -v
```

---

## 文件与脚本索引

| 文件 | 功能 |
|---|---|
| `hall_active_learning.py` | 数据类型、GP、采样、平台起点、后验抽样 |
| `hall_ladder_exact.py` | 小体系 Hubbard ladder ED quench |
| `dmrg_s10_oracle.py` | Fig. S10B DMRG 插值 oracle |
| `prospective_simulator.py` | 带失败/漂移/成本的合成运行 |
| `hall_experiment_io.py` | 真实摘要质量与溯源检查 |
| `hall_holdout.py` | 内容寻址的冻结 holdout |
| `zenodo_hall_data.py` | 公开论文数据导入和 provenance |
| `16`–`20` | 合成主动学习与基础评估 |
| `21`–`22` | Zenodo Fig. 2–4 处理 |
| `23`–`25` | ED 与 DMRG 验证 |
| `26`–`27` | strict QC 与人工审核计划 |
| `28`–`29` | 平台起点与停测资格 |
| `30`–`31` | 冻结盲测 |
| `32`–`33` | 合成 prospective 成本与敏感性 |
| `34_reproduce_hall_project.py` | 一键数值/合成复现 |
| `physics_reviewer.py` / `35_run_physics_research_audit.py` | AI 研究主张的物理/数值审查基准 |
| `physics_review_benchmark/cases.json` | 8 个可审查失败案例与期望 verdict |
| `AGENT_PHYSICS_REVIEW_PROMPT.md` | 交给 Codex/Agent 的证据驱动审查提示词 |
| `HALL_ACTIVE_LEARNING_PROTOCOL.md` | 研究和实验协议 |
| `HALL_ACTIVE_LEARNING_REPORT.md` | 结果与边界报告 |
| `HALL_PROJECT_CARD.md` | 面试/展示简版 |
| `REPRODUCIBILITY.md` | 环境与公开数据复现说明 |

---

## 如何把项目用于求职、申请或面试

### 推荐项目标题

```text
Physics-Constrained Active Learning for Cold-Atom Hall-Response Calibration
```

中文可写为：

```text
面向超冷费米原子 Hall 响应标定的物理约束主动学习与可审计实验工作流
```

### 30 秒版本

“我把冷原子 Hall 响应的磁通反转奇对称和强相互作用平台先验嵌入 Gaussian process 主动学习中，用公开大体系 DMRG、有限 ED 和合成实验闭环评估采样效率。项目不仅给下一测量点，也提供平台起点的不确定度、冻结盲测、数据溯源和人工审核接口；我还保留了小体系与高漂移条件下策略失效的负结果。”

### 面试应主动说明的事实

1. 公共数据不含原始实验 run，因此没有声称真实实验加速；
2. 合成失败率、漂移、耗时均是显式可扫的假设；
3. DMRG 是数值 reference，ED 是接口/失配压力测试；
4. 真正部署时需先用少量真实运行校准噪声、漂移和成本模型；
5. 软件没有硬件控制权限，推荐必须经实验人员审核。

这类表述会比夸大实验效果更可信，也更能体现研究判断力。

---

## 尚未完成的事项与下一阶段

### 尚未完成

- 原始 TOF/SG 图像处理的复算；
- 真实实验运行时间、失败率、漂移和噪声模型的校准；
- prospective 实验闭环；
- 冻结真实 holdout 的结果；
- 与人工/均匀扫描在真实预算下的成本比较；
- 真实实验效率或新多体物理结论。

### 最小真实数据接入方案

即使实验室暂时只能提供 10–20 条已经接受的摘要记录，也足以开始：

1. 将每条运行填入 `data/templates/prospective_hall_summary_template.csv` 的结构；
2. 运行 strict QC：

   ```powershell
   .\.venv\Scripts\python.exe 26_validate_hall_measurements.py data\your_summary.csv --strict-prospective
   ```

3. 先冻结物理上合理的 holdout；
4. 用 27 生成仅供人工审核的下一点建议；
5. 记录真实耗时、失败原因、原始数据 URI；
6. 用 29 评估是否达到预注册的停测资格。

### 建议的研究演进

```text
当前：公开 DMRG + 合成闭环 + 完整数据治理
  ↓
少量真实摘要：校准噪声/漂移/成本假设
  ↓
冻结历史盲测：检验预测与不确定度校准
  ↓
人类在环 prospective campaign：比较主动、方差、hybrid、人工/均匀基线
  ↓
真实时间到精度与平台起点结论
```

---

## 总结

项目的核心价值不是“用 AI 画一条曲线”，而是将：

```text
物理先验 + 不确定度量化 + 主动实验设计 + 负结果报告 + 数据溯源 + 人类审核
```

组合为一个能够进入真实冷原子实验室的研究工作流。

当前它已是一个结构完整、边界清晰、可复现且适合展示的离线研究项目；成为真实实验成果还需要未来的 prospective 运行数据。
