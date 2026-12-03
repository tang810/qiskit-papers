# 超冷费米子 Hall 响应主动学习：研究协议

## 研究问题

在有限的实验运行次数和有限 shots 下，如何选择下一组 `U/t_x`、`t_y/t_x`、归一化粒子密度 `n`、磁通 `phi` 与观测时间 `tau`，使对 Hall 响应代理量 `D_H=P_y/J_x` 的标定，以及对强相互作用普适平台的判别更有效率？

这个问题来自双腿相互作用 Harper–Hofstadter ladder 的淬火实验。它不是“用 AI 拟合一条曲线”：主动算法的输出是下一次值得由实验人员审查并执行的测量条件，科学终点是模型区分与有校准的不确定度。

这里的 `P_y/J_x` 是横向极化与纵向电流的无量纲**响应代理量**。在特定驱动与读出几何下，它可追踪 Hall 型横向响应；但它不自动等于电子输运定义下的 Hall voltage 或 Hall resistance。将其对应到后两者需要额外指定驱动力、横向边界、粒子密度/压缩率、稳态或线性响应极限，且冷原子系统通常没有可直接复用的电压端子。因此项目只报告 `D_H` 及其操作定义，不声称测得 Hall 电阻。

## 可检验假设

1. 在相同预算下，物理约束主动策略能以更低误差估计 `D_H(U/t_x,t_y/t_x,phi)`，或以更少测量达到同等精度。
2. 它对 `D_H(U,t_y,-phi)=-D_H(U,t_y,phi)` 的对称约束会提高小样本效率，并降低不满足物理约束的外推。
3. 相比固定网格（均匀扫描）与随机扫描，主动策略能更准确定位达到 `0.9 D_H^universal` 的交叉区域；这一阈值是工作定义，不应替代对有限温度、原子数分布和理论模型的完整分析。

## 当前实现与边界

`hall_active_learning.py` 实现三层：

- `SyntheticHallExperiment`：离线开发用的异方差噪声 surrogate；明确不是 DMRG、TDVP 或实验数据。
- `FluxOddGaussianProcess`：使用带测量误差的 RBF Gaussian process。通过添加磁通反演数据对，后验满足奇对称。
- 主动采集策略：最大化后验不确定度，并对估计的平台边界加权。

`hall_ladder_exact.py` 还提供了固定两粒子、三 rung 的精确对角化淬火参考，避免离线开发仅依赖人工解析曲线；它只能检验有限小系统的接口与对称性，不能用于推断热力学极限的普适平台。

`23_exact_ladder_active_learning.py` 将有限系统 ED 作为含噪声离线 oracle，明确丢弃 |`J_x`| 过小的 ill-conditioned 比例点，并在一条未参与训练的参数切片上比较主动和随机策略。这是 synthetic surrogate 与真实历史数据之间的中间验证层。

当前固定三 rung ED 压力测试的主动策略不优于随机策略。该结果说明针对热力学强相互作用平台的 acquisition prior 不能未经验证地迁移到小尺寸、零温模型；应保留负结果，只有在更接近实验的 DMRG/TDVP 或真实数据上重新达到预注册指标后，才能主张效率优势。

对未知或模型失配的动力学，使用只最大化后验方差、但保留磁通反转奇对称的 acquisition baseline；它与平台导向策略、随机扫描并列报告，而不是事后选择最有利的方法。

Zenodo Fig. S10B 公开了 (L=200) 的零温 DMRG、实验管分布加权的 ⟨Delta_H⟩ 随 U 的曲线。`24_dmrg_s10_active_learning.py` 应在明示 injected observation noise 的前提下用于理论 oracle 验证；其结果检验的是数值参考上的样本效率，不是实验测量效率。

`16_hall_active_learning.py` 生成可复现的主动/随机基线结果。`17_plan_next_hall_measurement.py` 只给出下一点建议，不与任何设备直接通信。

## 分阶段实验计划

### 阶段 A：离线验证

1. 用现有模型或 TDVP/DMRG 数据替换 `synthetic_hall_mean()`，但不改变实验层接口。
2. 对不同温度、失谐、shots 和原子数分布生成留出测试集。
3. 预注册比较指标：全局 RMSE、平台起点绝对误差、达到指定置信区间所需测量数、95% 区间覆盖率。每个主动结果至少与相同预算、相同候选包络的均匀扫描以及随机扫描比较；没有稳定优势时报告“无优势”。

平台起点必须与可比较的观测量定义绑定。若使用处理后的 Fig. S10B 曲线，`28_dmrg_s10_plateau_benchmark.py` 预先定义为达到该曲线最后五个 U 点中位数的 90% 的首个 U；该经验参考不等同于裸 `D_H` 的无限 U 理论极限。GP 必须用联合后验抽样传播该导出起点的不确定度，并报告从未达到阈值的抽样比例，不能只给一个点估计。

若使用两阶段 `hybrid` 策略，切换测量数必须在运行前冻结（当前离线基准为总观测数 15），并与纯平台导向、最大方差、随机扫描一起报告；不可针对已看到的 seed 或最终预算选择切换点。

仓库中的 `18_hall_multi_seed_benchmark.py` 已实现多随机种子、不同预算下的合成 RMSE 统计；在替换为更接近实验的数值数据后，保持同一报告格式，避免只展示单个有利随机种子。

通过条件：主动方法在多 seed 和至少两种噪声条件下达到预注册优势；若未达到，应报告负结果并调整物理模型或采集目标，而不能仅挑选有利 seed。

在没有实验室日志时，可用 `32_synthetic_prospective_cost_benchmark.py` 验证闭环操作逻辑。它的 truth 来自 Fig. S10B DMRG；失败概率、漂移幅度、shots 与运行时长全是 command-line 中可见的假设。合成运行使用 `SIM-*` run ID，且 rejected 运行只消耗合成成本、绝不进入 learner。该阶段的通过条件只适用于软件/策略开发，不能替代阶段 B/C 的实验通过条件。

所有基于合成成本的结论还必须执行 `33_synthetic_cost_sensitivity.py` 的失败率/漂移扫描；只要某个策略的优势依赖于一个窄的假设选择，就应报告该依赖性，而不是称为稳健的节省。

### 阶段 B：历史真实数据盲测

1. 从历史实验导出已定义误差条的摘要 CSV；冻结一部分参数点作为盲测集。
2. 只把其余数据交给 learner；使用 `17_plan_next_hall_measurement.py` 的等价候选点预测盲测区。
3. 评估预测误差、区间覆盖率及磁通反转一致性；与均匀扫描、随机扫描、同一数据但无对称约束的 GP 比较。

仓库的 `20_hall_holdout_evaluation.py` 可对任意完整摘要 CSV 做只读随机留出检查，报告 RMSE、标准化 RMSE 和 95% 覆盖率。它是进入盲测前的管线检查工具；正式盲测的留出点必须在拟合和超参数调整前冻结。

正式历史盲测使用 `30_freeze_hall_holdout.py`：在模型选择前指定物理的 `U/t_x` 留出窗口，写入数据行分区和 CSV SHA-256 的 manifest。只允许 `31_evaluate_frozen_hall_holdout.py` 在校验同一 SHA-256 后读取该 manifest；CSV 内容变更、行分区重叠或遗漏都会导致拒绝评估。预注册文本应说明为何该窗口对应外推/交叉区域，并在任何模型调参前保存 manifest。

通过条件：不泄漏盲测标签；所有筛选、剔除规则和失败运行有版本记录。

### 阶段 C：人类在环闭环实验

每轮的顺序为：数据质控 → 模型更新 → 推荐下一候选点 → 实验人员审查安全/可达性/校准状态 → 执行 → 存档原始数据和摘要。模型没有执行硬件、修改激光功率或绕过装置联锁的权限。

停止规则：达到预定预算；装置状态不稳定；或 posterior 预测超出经审查的控制安全区。任何一项发生时，暂停推荐并先完成仪器诊断。

统计停止证据可由 `29_assess_hall_plateau_readiness.py` 生成：在运行前冻结平台参考、阈值比例、95% 起点区间最大宽度和“未达平台”后验比例上限。只有 strict-QC 数据可以输入；满足阈值仅代表进入人工停测复核，不替代装置稳定性和盲测要求。

## 数据与可复现性

摘要 CSV 的必需列为：

```text
interaction,synthetic_tunnelling,density,flux,time,hall_imbalance,standard_error,shots
```

为兼容早期离线数据，读取器会为缺失的 `density`、`time` 填入归一化规划默认值 `1.0`、`3.0`；真实实验导出必须显式填写。公开 Fig. S10B DMRG 曲线没有分辨独立密度轴，当前复现将其标为 `n=1` 的归一化规划切片，不能外推成密度依赖结论。

原始 TOF/Stern–Gerlach 图像、标定文件、时间戳、软件 commit、剔除原因和环境参数应留在实验室的数据管理系统。摘要 CSV 不能替代原始数据；每个结果图必须标明 synthetic、historical 或 prospective 实验来源。

`hall_experiment_io.py` 与 `26_validate_hall_measurements.py` 为阶段 C 增加了输入门：在 strict prospective 模式下，每条摘要必须有 `run_id`、ISO-8601 `timestamp_utc`、`calibration_id`、`raw_data_uri`、`source=prospective_experiment` 和人工确认的 `quality_flag=accepted`。实验室数据系统应将该 URI 解析到版本化或不可变对象；本工具只能检查 URI 非空，不能自行证明其不可变性。它还拒绝零磁通、非有限值、非正 shots 和非正标准误。通过此门不代表数据正确或装置安全；它只证明后续模型输入具有最小可审计性。

`27_plan_prospective_hall_measurement.py` 只接收通过 strict 门的数据，并生成含输入 SHA-256、候选安全包络及必需人工复核项的 JSON 计划。它不包含设备通信或执行权限。论文 Zenodo 的处理后曲线将被 strict 门拒绝，这正是预期行为。

可从 `data/templates/prospective_hall_summary_template.csv` 创建新的批次表。每一行对应已完成、已人工质控的一次控制点摘要；同一控制点的重复运行应保留不同 `run_id`，而不是在导入前悄悄覆盖原记录。

Zenodo record 7485725 提供的是论文主图/补图的处理后作图数据。`21_prepare_zenodo_hall_data.py` 会生成带来源和 transform 标记的 historical CSV；它可用于验证导入与小样本离线分析，但不能被表述为原始 shot 数据或实时实验日志。

`22_prepare_zenodo_fig2_timecourse.py` 额外保留 Fig. 2 的时间坐标以及 (J_x)、处理后的横向极化和比例误差传播，可用于检验 `tau` 的数据表示和稳态窗口设定；它以 `|J_x|/sigma(J_x) >= 3` 为预声明门限，近零电流点输出 NaN 而非不稳定比值。它不提供逐次图像或原始 shots。

## 投稿前的最低证据

需要真实实验数据、预先定义的对照基线、多个随机种子/批次、不确定度校准、实验成本统计以及对模型失配的稳健性分析。仅用本仓库的合成结果不能支持“提升了真实实验效率”或任何新的多体物理结论。
