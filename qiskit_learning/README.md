# 量子算法与量子模拟作品集

> **投递量子算法 / 量子纠错岗位？** 从 [作品集入口](PORTFOLIO.md) 开始，QEC 主项目为 [Surface Code Decoder Benchmark](qec_surface_code_benchmark/README.md)，量子算法基础项目为 [VQE 项目卡](VQE_PROJECT_CARD.md)。
>
> **投递 AI 科学评测 / 物理研究审查岗位？** 优先查看 [Hall 项目卡](HALL_PROJECT_CARD.md)、[投递包](APPLICATION_PACKAGE/README.md)、[AI 物理审查报告](results/physics_research_audit.md)。

本仓库的根目录保留量子线路、VQE 和冷原子 Hall 研究原型；QEC 与实验系统数字孪生使用独立子目录，便于按不同岗位选择性展示。下面的 `01–15` 号脚本构成 VQE 基础项目。

## 环境

已在项目目录的 `.venv` 中安装并验证：

- Python 3.12.10
- Qiskit 2.5.2
- Qiskit Aer 0.17.2

创建环境（若从新的克隆开始）：

```powershell
python -m venv .venv
```

激活环境（PowerShell）：

```powershell
.\.venv\Scripts\Activate.ps1
```

安装依赖：

```powershell
python -m pip install -r requirements.txt
```

## 运行

```powershell
python 01_qubit_basics.py
python 02_statevector.py
```

## 使用的当前 Qiskit 接口

本项目采用已安装的 Qiskit 2.5.2 对应接口，而没有使用旧教程中常见的 `execute` 或 `Aer.get_backend` 调用：

- `QuantumCircuit(1, 1)` 创建一个量子比特与一个经典比特；`QuantumCircuit(1)` 则只创建一个量子比特。
- `qc.x(0)` 对第 0 个量子比特施加 X 门；`qc.h(0)` 施加 H 门。
- `qc.measure(0, 0)` 把量子比特 0 的测量结果写进经典比特 0。
- `AerSimulator()` 创建 Aer 本地模拟器；`transpile(qc, backend)` 编译电路；`backend.run(..., shots=1000).result().get_counts(...)` 获得测量计数。
- `Statevector.from_instruction(qc)` 从无测量电路计算精确的 statevector。

`shots=1000` 表示重复独立运行同一个含测量电路 1000 次。statevector 是测量前量子态的复振幅（本例中为实数）；measurement counts 则是 1000 次测量的经典结果统计，二者不能互换。

## 理论与实验

计算基矢为：

```text
|0> = [1, 0]^T
|1> = [0, 1]^T
```

X 门及其效果为：

```text
X = [[0, 1], [1, 0]]
X|0> = |1>
```

H（Hadamard）门及其效果为：

```text
H = 1/sqrt(2) * [[1, 1], [1, -1]]
H|0> = (|0> + |1>)/sqrt(2)
```

若量子态为：

```text
|psi> = alpha|0> + beta|1>
```

测量概率为：

```text
P(0) = |alpha|^2
P(1) = |beta|^2
```

因此，实验 A 的 `P(0) = 1`，实验 B 的 `P(1) = 1`。实验 C 中 H 门使两个振幅都为 `1/sqrt(2)`，所以 `P(0) = P(1) = 1/2`；1000 shots 的实际计数会围绕 500/500 波动。

## 03. Two-Qubit States and Entanglement

两个量子比特的初始态为张量积：

```text
|00> = |0> ⊗ |0> = [1, 0, 0, 0]^T
```

在 Qiskit 中，`QuantumCircuit(2)` 的量子比特命名为 `q0`、`q1`，但两比特 statevector 和测量字符串按 `|q1 q0>` 显示。因此，`qc.h(0)` 后的态是：

```text
(|00> + |01>) / sqrt(2)
= [0.70710678, 0.70710678, 0, 0]^T
```

接着 `qc.cx(0, 1)` 指定 `q0` 为 control、`q1` 为 target，得到 Bell state：

```text
|Phi+> = (|00> + |11>) / sqrt(2)
```

`(|00> + |01>) / sqrt(2)` 是 product state：一个量子比特保持为 `|0>`，另一个为 `|+>`；它可以写成两个单比特态的张量积（若按 q0、q1 书写，也常记为 `|+0>`）。Bell state 则不能写为任何 `|a> ⊗ |b>`，所以它是 entangled state。

纠缠并不只是“两个粒子有关联”：在 `|Phi+>` 中，单独测量任一量子比特都随机：

```text
P(q0=0) = P(q0=1) = 1/2
P(q1=0) = P(q1=1) = 1/2
```

但联合测量严格相关，`q0 = q1`，所以只会得到 `00` 或 `11`，理想模拟器中不会得到 `01` 或 `10`。

## 04. Observable and Expectation Value

observable（可观测量）是对应可测物理量的厄米算符。对态 `|psi>`，其 expectation value 为：

```text
<A> = <psi|A|psi>
```

期望值不是某一次 measurement 的结果，而是对同一种测量重复很多次得到的平均值。Pauli Z 为：

```text
Z = [[1, 0], [0, -1]]
```

它的本征值规则是 `|0> -> +1`、`|1> -> -1`，因此可从 computational-basis counts 手动估计：

```text
<Z> = P(0) - P(1) = (N0 - N1) / Nshots
```

Pauli X 为：

```text
X = [[0, 1], [1, 0]]
```

默认 measurement 测的是 Z/computational basis，不能直接产生 X 的本征值。因为 `H X H = Z`，测量 X 要先对待测量子比特施加 H，再测量 Z；旋转后同样用 `(N0 - N1) / Nshots` 估计 `<X>`。

对二体 observable `Z0 Z1`，直接测量 Bell state 并按每个比特的 Z 本征值相乘：

```text
<Z0 Z1> = (N00 + N11 - N01 - N10) / Nshots
```

这说明为什么 Bell state 中 `<Z0> = <Z1> = 0`，但 `<Z0 Z1> = 1`：每个单独结果随机，两个结果却始终相同。测量 `<X0 X1>` 时先对 `q0`、`q1` 都施加 H（`H ⊗ H`），随后使用同一奇偶校验公式。

Qiskit 的 `Pauli` 字符串也采用从左到右 `q1 q0` 的顺序。实际以 `|q1 q0> = |01>` 测试得到：`Pauli('ZI')` 的期望值为 `+1`，故 Z 作用在 `q1`；`Pauli('IZ')` 为 `-1`，故 Z 作用在 `q0`。所以在本项目中：

```text
Z0     = Pauli('IZ')
Z1     = Pauli('ZI')
Z0 Z1 = Pauli('ZZ')
X0 X1 = Pauli('XX')
```

这正是后续 VQE 的接口基础。若哈密顿量可分解为：

```text
H = c0 I + c1 Z0 + c2 Z1 + c3 Z0 Z1 + c4 X0 X1
```

则能量按线性性计算为：

```text
E = <psi|H|psi>
  = c0 + c1 <Z0> + c2 <Z1> + c3 <Z0 Z1> + c4 <X0 X1>
```

本阶段仅建立这些期望值的原理与手动 shots 估计，不使用 VQE、Estimator 或 PennyLane。

## 项目目标：从基础线路到手写 VQE

后续脚本不使用 Qiskit 的高级 VQE 或 Estimator 封装，而是完整实现下列闭环：

```text
Hamiltonian -> parameterized ansatz -> Pauli expectation values
-> energy evaluation -> SciPy classical optimization
-> ground-state estimation -> NumPy exact diagonalization
```

环境为 Python 3.12.10、Qiskit 2.5.2、Qiskit Aer 0.17.2、NumPy 2.5.3、SciPy 1.18.1 和 Matplotlib 3.11.2。Matplotlib 已安装在本项目 D 盘目录下的 `.venv`，用于生成带标题、坐标轴、网格和图例的标准结果图。

## 05. Parameterized Ansatz and Single-Qubit VQE

`05_parameterized_ansatz.py` 定义：

```text
|psi(theta)> = Ry(theta)|0>
             = cos(theta/2)|0> + sin(theta/2)|1>
```

`theta=2*pi` 得到 `-|0>`；这只差 global phase，因此所有测量概率与 `|0>` 相同。

`06_energy_expectation.py` 以 `H=Z` 验证：

```text
E(theta) = <psi(theta)|Z|psi(theta)> = cos(theta)
```

实际验证 `theta = 0, pi/2, pi, 3pi/2, 2pi` 分别得到 `1, 0, -1, 0, 1`。`07_energy_landscape.py` 在 201 个点扫描 `[0, 2pi]`，实际离散最低点为 `theta=3.14159265, E=-1.00000000`。

变分原理说明：任意归一化 trial state 的能量 `E=<psi|H|psi>` 不会低于真实基态能量。因此使用 `scipy.optimize.minimize` 调整 ansatz 参数即可寻找低能态。`08_single_qubit_optimizer.py` 实际从 `theta=0.35` 收敛到 `theta=3.14159265`、`E=-1.0000000000`（4 iterations，18 energy evaluations）。

`09_single_qubit_vqe.py` 以 NumPy 对 `Z` 对角化作为独立验证：VQE 能量 `-1.000000000000`，精确基态能量 `-1.000000000000`，误差 `0`，最终态对 `|1>` 的 fidelity 为 `1.000000000000`。

## 06. Two-Qubit Hamiltonian and Ansatz

所有双量子比特脚本复用 `vqe_utils.py` 的固定 benchmark Hamiltonian：

```text
H = -1.052373245772859 II
  + 0.39793742484318045 ZI
  - 0.39793742484318045 IZ
  - 0.01128010425623538 ZZ
  + 0.18093119978423156 XX
```

Qiskit Pauli 标签左到右仍为 `q1,q0`：`ZI` 是 `Z1`，`IZ` 是 `Z0`。`10_two_qubit_hamiltonian.py` 实际确认 `SparsePauliOp.to_matrix()` 与使用 `np.kron` 构造的 4×4 矩阵一致，并得到本征值：

```text
[-1.85727503, -1.24458455, -0.88272215, -0.22491125]
```

精确基态能量是 `-1.857275030202`。

`11_two_qubit_ansatz.py` 使用三个 `Parameter`：

```text
Ry(theta0) on q0; Ry(theta1) on q1; CX(q0, q1); Ry(theta2) on q1
```

CNOT 的 q0 是 control、q1 是 target，它可使两个比特产生关联。statevector 仍按 `[|00>, |01>, |10>, |11>]`（即 `|q1 q0>`）输出。三组实际测试均得到归一化 `1.000000000000`。

`12_two_qubit_exact_energy.py` 对每个 Pauli 项用 `Statevector.expectation_value(Pauli(label))` 计算，再按系数求和；同时独立计算 `<psi|H|psi>`。三组参数都实际输出 `match=True`，证明逐项能量和整体矩阵能量一致。

## 07. Exact Two-Qubit VQE and Validation

`13_two_qubit_vqe_exact.py` 使用 SciPy Powell 优化器与固定的三组起点；选择最低结果并记录每次能量调用。实际三个起点都收敛。最佳运行结果：

```text
initial parameters = [0.2, -0.4, 0.7]
optimal parameters = [-0.223536997, 3.14159269, -0.000000034]
VQE minimum energy = -1.857275030202
exact ground-state energy = -1.857275030202
absolute energy error = 1.110e-15
fidelity = 1.000000000000
iterations = 5; energy evaluations = 305; success = True
```

state fidelity 是 `|<psi_vqe|psi_exact>|^2`；它在 `[0,1]`，可忽略 global phase 的影响。能量误差为 `|E_vqe-E_exact|`，相对误差为该量除以 `|E_exact|`。

`15_exact_diagonalization.py` 重新执行同一确定优化设置并给出最终独立对比：绝对误差 `1.110e-15`、相对误差 `5.978e-16`、fidelity `1.000000000000`。

## 08. Exact vs Shot-Based Pauli Measurements

`14_two_qubit_vqe_shots.py` 不调用 Estimator。对 `ZI`、`IZ`、`ZZ` 直接测量 Z basis；对 `XX` 在 q0、q1 都加 H 后测量（`H X H=Z`）。再把每一个 `counts` 字符串的 Pauli 本征值相乘并手动平均；`II` 的期望值直接为 1。

固定参数 `[0.12, 2.03, -1.12]` 的精确能量为 `-1.200084855839`。固定 Aer seed 实际得到：

```text
shots    shot-based energy     absolute error
100      -1.237356500833       0.037271644994
1000     -1.214071097943       0.013986242104
10000    -1.195830649494       0.004254206345
```

单次误差不保证严格单调，但增大 shots 会降低统计不确定性；此固定样本中误差也实际下降。

## 运行 VQE 脚本、测试与图像

PowerShell 中先激活 `.venv`，再可独立运行任一文件：

```powershell
.\.venv\Scripts\Activate.ps1
python -W error 01_qubit_basics.py
python -W error 02_statevector.py
python -W error 03_bell_state.py
python -W error 04_expectation_values.py
python -W error 05_parameterized_ansatz.py
python -W error 06_energy_expectation.py
python -W error 07_energy_landscape.py
python -W error 08_single_qubit_optimizer.py
python -W error 09_single_qubit_vqe.py
python -W error 10_two_qubit_hamiltonian.py
python -W error 11_two_qubit_ansatz.py
python -W error 12_two_qubit_exact_energy.py
python -W error 13_two_qubit_vqe_exact.py
python -W error 14_two_qubit_vqe_shots.py
python -W error 15_exact_diagonalization.py
python -W error -m unittest discover -s tests -v
python -m pip check
```

生成的图像为：

```text
results/energy_landscape.png
results/single_qubit_convergence.png
results/two_qubit_convergence.png
results/shots_comparison.png
results/final_comparison.png
```

## 项目结构、限制和后续方向

```text
01-05: 单/双量子比特、纠缠、Pauli 期望值与参数化线路基础
06-09: 单量子比特能量、地形、优化与 VQE
10-15: 固定双量子比特 Hamiltonian、ansatz、精确/shot VQE 与对角化
vqe_utils.py: 共用 Hamiltonian、ansatz、手动 Pauli 测量和 PNG 绘图
tests/test_vqe.py: unittest 自动化验收
results/: 五张真实生成的 PNG 图
```

限制：模拟器没有硬件噪声；ansatz 只含一层 CNOT 和三个 `Ry` 参数；shot 脚本验证固定参数而非进行噪声优化。可扩展方向包括更深 ansatz、真实噪声模型、更多 Pauli 项、measurement grouping 与硬件后端。

## 09. 物理约束主动学习：超冷费米子 Hall 响应

`hall_active_learning.py` 与 `16_hall_active_learning.py` 是独立研究原型：在有限实验预算下，主动选择合成维度双腿 ladder 的控制点，以更快标定 Hall 响应并检验强相互作用普适平台。它明确使用**合成规划数据**，不把模拟输出表述为实验结果。

```text
controls: U/t_x, t_y/t_x, normalized particle density n, synthetic flux phi, quench observation time tau
observable proxy: D_H = P_y / J_x
strong-interaction reference: D_H = 2 (t_x/t_y) tan(phi/2)
```

学习器是最小依赖的 Gaussian process。它把每条 `(U, t_y, phi, tau, D_H)` 数据增广为 `(U, t_y, -phi, tau, -D_H)`，以硬编码磁通反转时 Hall 响应变号；采集函数结合后验不确定度与 `0.9 * D_H^universal` 附近的平台边界，目标是用有限预算回答物理问题，而非泛化寻找最大值。`17_plan_next_hall_measurement.py` 默认还会在 `tau=1..5` 的候选观测时间中选择下一点。

基准还包括“仅用正磁通训练、在未观测的负磁通进行预测”的消融检验：同一主动采样数据上，对比实施/不实施磁通奇对称约束的 GP。这样区分物理先验的跨磁通泛化收益，而不是把主动策略收益与先验收益混为一谈；`17_plan_next_hall_measurement.py --no-flux-symmetry` 可仅用于该消融比较。

```powershell
python -W error 16_hall_active_learning.py
python -W error 17_plan_next_hall_measurement.py results/hall_active_campaign.csv
python -W error 18_hall_multi_seed_benchmark.py --seeds 12
python -W error 19_exact_ladder_reference.py
python -W error 20_hall_holdout_evaluation.py results/hall_active_campaign.csv
python -W error 21_prepare_zenodo_hall_data.py
python -W error 22_prepare_zenodo_fig2_timecourse.py
python -W error 23_exact_ladder_active_learning.py
python -W error 24_dmrg_s10_active_learning.py
python -W error 25_dmrg_s10_multi_seed_benchmark.py --seeds 20
python -W error 28_dmrg_s10_plateau_benchmark.py --seeds 20
python -W error 30_freeze_hall_holdout.py data\your_historical_hall_summary.csv --u-min 2 --u-max 4 --output results\frozen_hall_holdout.json
python -W error 31_evaluate_frozen_hall_holdout.py data\your_historical_hall_summary.csv results\frozen_hall_holdout.json
python -W error 32_synthetic_prospective_cost_benchmark.py --seeds 20
python -W error 33_synthetic_cost_sensitivity.py --seeds 10
python -W error 35_run_physics_research_audit.py
python -W error -m unittest discover -s tests -v
```

输出为 `results/hall_active_campaign.csv`、`results/hall_random_campaign.csv`、`results/hall_active_summary.json`、`results/hall_active_learning_slice.png`、`results/hall_flux_reversal_generalization.png` 和 `results/hall_active_sampling.png`。真实实验接入时，导出已完成数据的 CSV 摘要：

`18_hall_multi_seed_benchmark.py` 额外生成 `results/hall_multi_seed_benchmark.csv`、`results/hall_multi_seed_summary.json` 和 `results/hall_multi_seed_benchmark.png`，报告不同测量预算下的多 seed 均值与样本标准差。它仍只衡量合成 surrogate，不能替代真实实验验证。

`hall_ladder_exact.py` 与 `19_exact_ladder_reference.py` 提供更严格的中间验证层：固定两粒子的三 rung 相互作用 Harper–Hofstadter–Hubbard ladder，经纵向 tilt quench 后显式计算 `J_x`、`P_y` 和 `D_H`。它验证了有限系统模型的厄米性及磁通反转 Hall 奇对称，但有限尺寸、零温和极小粒子数使其不能替代 DMRG/TDVP 或实验数据；图输出为 `results/hall_exact_two_rung_reference.png`（文件名保留兼容性）。

`23_exact_ladder_active_learning.py` 将这个有限 ED ladder 接入主动/随机选点的完整循环。它自动排除 |`J_x`| 太小、使比例不稳定的控制点，并对未训练的参数切片报告 RMSE；输出为 PNG 和 JSON 摘要。它同时比较平台导向、仅最大化后验方差的物理约束主动策略和随机扫描。当前确定性运行中，平台导向策略**没有**优于随机扫描；这被记录为有限尺寸模型与热力学普适平台先验失配的负结果，而不是装饰性“成功”案例。

`24_dmrg_s10_active_learning.py` 使用公开 Fig. S10B 的 (L=200)、零温 DMRG、25k 原子分布管平均曲线作为理论 oracle，并只为策略比较加入已声明的合成观测噪声。它输出 `results/hall_dmrg_s10_active_learning.png` 和 JSON 摘要，是检验热力学平台采集先验是否适用的关键中间验证；不能写成实验加速结果。

`28_dmrg_s10_plateau_benchmark.py` 则把主要科学终点改为“达到 90% 有限窗口尾部中位数的首个 U”，并从 GP 联合后验抽样报告起点的不确定性、无起点抽样比例，以及主动、随机和等预算均匀扫描的起点绝对误差。该有限窗口参考特意不冒充无限相互作用的解析普适值，因为 Fig. S10B 的纵轴是处理后的 DMRG 曲线。

该脚本还固定报告 `variance` 与 `hybrid` 基线；`hybrid` 在第 15 条观测后从平台导向采样切换到最大方差采样。它是预定义的可检验策略，不可在看到结果后改切换点并只展示最优版本。

```text
interaction,synthetic_tunnelling,flux,hall_imbalance,standard_error,shots
```

可选的 `time` 列表示无量纲淬火观察时间 `tau`；缺失时为兼容已有摘要数据，读取器暂以 `tau=3` 处理。真实实验应始终显式写入这一列。

再通过 `load_observations_csv()` 与 `FluxOddGaussianProcess.fit()` 读取、拟合。原始 TOF/Stern–Gerlach 图像处理、装置校准和数据版本应保留在实验室既有管线；本项目只消费已有误差条的物理观测量。接入前应以保留真实参数点盲测，并和均匀扫参、人工选点及无对称约束基线比较。

`20_hall_holdout_evaluation.py` 对完成的 CSV 做只读随机留出评估，输出 constrained/unconstrained 两种模型的 RMSE、标准化 RMSE、95% 区间覆盖率和平均预测标准差。它适合检查管线；论文分析必须在模型选择前冻结物理上合理的留出区，而不能把随机划分当作最终证据。含 `observable_transform` 的处理后数据默认会拒绝运行，需明确传入 `--allow-processed-observable`，且结果只能作为探索性拟合。

`30_freeze_hall_holdout.py` 与 `31_evaluate_frozen_hall_holdout.py` 实现正式的物理定义留出流程：前者以预定义的 `U/t_x` 区间冻结 train/test 行号和输入 SHA-256，后者先检查输入内容未改变、再评估物理约束/无约束 GP。它们拒绝随机切分替代预注册盲测；处理后作图数据仍需显式确认，仅可探索性使用。

当还没有实验室运行记录时，`32_synthetic_prospective_cost_benchmark.py` 用 Fig. S10B DMRG 曲线和**明示的合成**失败率、漂移、shots、单次耗时生成伪运行，并比较主动/方差/hybrid/随机策略的合成时间成本与 DMRG RMSE。它是闭环与成本模型的开发工具，所有输出均不得写成实验数据或实验提速。

`33_synthetic_cost_sensitivity.py` 进一步扫描失败率 `0/0.06/0.15` 和漂移幅度 `0/0.025/0.06`；结论只能在所有假设条件下分别报告，不能从单一有利设定外推。

### 10. 物理研究审稿基准

为面向“AI 科学评测/物理研究审查”岗位，新增 `physics_review_benchmark/cases.json`、`physics_reviewer.py` 和 `35_run_physics_research_audit.py`。基准把磁通对称未验证、近零电流比值病态、处理后 observable 误用、有限尺寸夸大、随机种子挑选、holdout 泄漏、高漂移过度主张和单位遗漏变成可自动审查的案例。每个 verdict 都包含规则编号、严重度、证据、修复建议和验收条件。

可将 [AGENT_PHYSICS_REVIEW_PROMPT.md](AGENT_PHYSICS_REVIEW_PROMPT.md) 交给 Codex 或其他 coding agent，对新的 AI 研究方案、数值代码和结论做同一套证据驱动审查。

### 公开历史数据

论文在 Zenodo record 7485725 发布了主图与补充图的作图数据。下载与解压位置为 `data/zenodo_7485725/`；下载 zip 的 SHA-256 是 `9D61EA38D9BC1D36D1424606648E8CF88F09C48AB8D8A49DC3589B9E0DC4AFD2`。运行 `21_prepare_zenodo_hall_data.py` 会将 Fig. 3 与 Fig. 4 的 6+6 个实验点写入 `data/processed/`，并保留来源、控制量误差与 observable transform。

注意这些公开点的纵轴在原数据文件中标为 `t_y_tilde/t_y * <Delta_H>`：它们是为理论比较而处理、重标定的时间平均观测量，不是原始 TOF/Stern--Gerlach 图像、逐 shot 数据，也不应不加说明地与原始 `D_H` 混合拟合。

`22_prepare_zenodo_fig2_timecourse.py` 处理 Fig. 2 的公开淬火时间序列、对比例误差做标准传播，并生成 `data/processed/zenodo_7485725_fig2_timecourse.csv` 与 `results/zenodo_fig2_timecourse.png`。其 Hall 比值同样带有 `t_y_tilde/t_y` 的处理因子，只能用于时间窗和数据管线验证。

完整的研究假设、盲测流程、人类审查的闭环规则、数据记录要求和投稿最低证据见 [HALL_ACTIVE_LEARNING_PROTOCOL.md](HALL_ACTIVE_LEARNING_PROTOCOL.md)。

当前项目的正面与负面数值结果、公开数据谱系和可主张边界汇总见 [HALL_ACTIVE_LEARNING_REPORT.md](HALL_ACTIVE_LEARNING_REPORT.md)。

适合展示、面试或导师沟通的精简项目介绍见 [HALL_PROJECT_CARD.md](HALL_PROJECT_CARD.md)。可运行 [34_reproduce_hall_project.py](34_reproduce_hall_project.py) 一键复现全部数值/合成基准并生成哈希 manifest。

完整中文技术文档（研究问题、物理模型、算法、数据边界、全部结果、实验接入和展示建议）见 [HALL_ACTIVE_LEARNING_FULL_DOCUMENTATION.md](HALL_ACTIVE_LEARNING_FULL_DOCUMENTATION.md)。

固定依赖、公开数据校验和从干净环境复跑的命令见 [REPRODUCIBILITY.md](REPRODUCIBILITY.md)。

### 面向真实实验的质控与人工复核计划

在将任何新实验摘要交给 learner 前，先执行严格溯源检查；该命令只读 CSV 并写出 JSON 审计报告，不会连接或控制实验设备：

```powershell
.\.venv\Scripts\python.exe 26_validate_hall_measurements.py data\your_prospective_hall_summary.csv --strict-prospective --report results\hall_measurement_qc.json
```

严格输入必须逐行提供 `run_id,timestamp_utc,source,calibration_id,raw_data_uri,quality_flag`，且来源为 `prospective_experiment`、人工质控为 `accepted`。通过后才可以生成只能供人工批准的下一点计划：

从 [prospective_hall_summary_template.csv](data/templates/prospective_hall_summary_template.csv) 复制空表即可；`exclusion_reason` 与 `analysis_commit` 为额外但推荐的可追踪字段。不要把占位内容或处理后作图数据填入该表。

```powershell
.\.venv\Scripts\python.exe 27_plan_prospective_hall_measurement.py data\your_prospective_hall_summary.csv --output results\next_prospective_hall_plan.json
```

计划文件含输入内容哈希、推荐控制点、候选包络与必须人工确认事项；它没有任何硬件控制能力。处理后的 Zenodo 作图数据不能通过该严格门。

若要依据预先冻结的规则评估是否值得停止平台标定，可运行（其中阈值必须在查看当前后验前确定）：

```powershell
.\.venv\Scripts\python.exe 29_assess_hall_plateau_readiness.py data\your_prospective_hall_summary.csv --use-analytic-reference --u-min 0 --u-max 8 --max-interval-width 0.4
```

它只会给出“进入人工停测复核”的统计资格，不会停止设备、结束实验或替代盲测。
