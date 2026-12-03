## Current local freeze: v1.0.2-review (2026-11-02)

Operational selection table and source-specific parameter provenance are included. Manifest bytes and complete registered file hashes are checked before and after extracted-package verification. No public deposition or author metadata is implied. See REPRODUCIBILITY.md and TENTH_REVIEW_RESPONSE.md.

## 当前整理版本 v1.0.0-review（2026-11-02）

见 [FIFTH_REVIEW_RESPONSE.md](FIFTH_REVIEW_RESPONSE.md) 和 [REPRODUCIBILITY.md](REPRODUCIBILITY.md)。文献18条；正式补充材料移除7张历史图；关键词及图件已整理；使用无期刊名称的普通页码。作者与声明按用户要求暂缓；版本尚未公开存储，没有公共URL或DOI。
## QST格式与计算价值检查（2026-11-02）

当前逐项回应见 [FOURTH_REVIEW_RESPONSE.md](FOURTH_REVIEW_RESPONSE.md)。用户已确认使用QST模板，现用官方iopjournal类；固定波形后的计算成本和性能目标收益已补入正文。作者身份信息继续待补。无PDF输出的两遍排版日志检查：超宽与引用错误均为0。
## 独立预测验证及生成修复（2026-11-02）

当前逐项回应见 [THIRD_REVIEW_RESPONSE.md](THIRD_REVIEW_RESPONSE.md)。修复文本生成的累积重复并加入字节级幂等回归测试；新增3组网格外任务，先冻结局部判据预测再作完整高斯验证。正文统计聚焦均值，CVaR为辅助；共11项测试通过。预测与验证记录在results/major_revision/holdout_*.json中。
## 第二轮审查修改（2026-11-02）

当前内容与逐项回应见 [SECOND_REVIEW_RESPONSE.md](SECOND_REVIEW_RESPONSE.md)。新增18项配对比较、32组曲率诊断及更新后的Fig.3–4；未新增动力学仿真。当前复现入口已包含第二轮处理步骤。
## 2026-11-02 major revision — current entry point

Read [MAJOR_REVISION_RESPONSE.md](MAJOR_REVISION_RESPONSE.md) for the scientific changes and review response. The current manuscript has six main figures; results and protocol are in results/major_revision, with pointwise tables in paper/revision_tables.

Run `python experiments/reproduce_major_revision.py --check-only` to check the archived results and tests. Run without that flag to resume the numerical pipeline; `--fresh` archives this revision's outputs before recomputation. Frozen baseline inputs remain explicit dependencies. The historical entry points below preserve earlier studies and can regenerate older manuscript versions; use the major-revision entry point for the current paper. Author information and a journal-specific template are deferred at the user's request.
# 按原清单逐项验收记录

## 2026-10-29 本轮更新（优先阅读）

本轮用户明确要求完成新颖性、转换判据、性能边界与近邻对照，并确认没有作者源码，先完成公开可验证部分。详见 BOUNDARY_STUDY_REPORT.md；以下历史清单记录不再代表本轮进展。

- [x] 完成新颖性审查：原先宽泛定位不足以确立创新；明确本次实际差异和不支持的首创声明。
- [x] 推导有符号条件与适用范围的风险曲率转换判据；在完整高斯势中得到并独立验证 1.163% 静态阱深误差半宽转换点。
- [x] 建立固定硬件约束下的时间/带宽扫描和细化、距离与温度扩展，给出必要时间下界与可达时间上界表。
- [x] 推导指定逆补偿轨迹的连续可行性条件；108条主多项式指令通过保守浮点余量的Bernstein包络检查。
- [x] 完成统一物理条件下三种参数族的公平适配比较，保留本方法较差及鲁棒策略较差的反例。
- [x] 完成2014频域构造解析检查、2026公开STA参考参数复算、2024公开数据包校验与独立波形复算审计。
- [x] 原英文论文已在原文件中更新并编译；新增推导、数据和图表。
- [ ] 尚未取得2024作者源码，因此不能标为完整作者代码复现；用户已限定先完成公开可验证部分。
- [ ] 没有宣称消除必要界—可达界间隙、获得精确全局最优前沿、全球首次或保证JCR Q1接受。

这些未支持的强声明不是通过增加图表就能补齐的事项；当前交付按公开证据范围明确限定。

---

原文保存在 CHECKLIST_SOURCE.md。状态说明：[x] 表示限定范围内有实际证据；[ ] 表示原始验收要求尚未完全达到。部分完成的任务不能整体打勾。更新：2026-10-28。

## 任务1：文献与创新
- [x] references.md、literature_matrix.csv、research_questions.md 已生成。
- [x] 核对了用户指定的 Li 等 Science 论文；提取的是可访问作者预印本及其附录。
- [x] 识别 2014、2024、2025、2026 近邻工作，排除了“换原子”“加噪声”式新颖性论断。
- [ ] 最终 Science 补充版本核对（出版商访问403）、近邻完整公平复现、新颖性验收待完成。

## 任务2：模型
- [x] 谐振/有限深高斯哈密顿量、指令与实际轨迹区分、零起止速度/加速度定义。
- [x] 物理常数来源、参数假设、单位、无量纲组、热态条件化及分离指标。
- [x] 平均激发/高斯基态风险目标与前提说明。
- [ ] 实际器件传递函数与相关误差范围未获得；配置明确为情景而非实测。

## 任务3：基准
- [x] MJ、STA、普通与鲁棒指令优化、Gaussian refinement 均有运行记录。
- [x] 共同起终点、时间、初态与指令可行集；迭代、初值和耗时已保存。
- [x] 稠密约束检查；原超限运行保留，修正运行通过。
- [ ] 连续时间严格可行性证明、大范围同条件性能评估待完成。

## 任务4：求解器
- [x] 分步傅里叶动力学，谐振解析对照及独立 DOP853 动力学验证。
- [x] Fourier 静态能谱与有限差分能谱交叉核对。
- [x] 当前局部低温情景的时间/空间/边界、概率守恒及热态8/16截断检查。
- [x] 源码、版本、输入、随机种子、固定波形及数值记录保存。
- [ ] 高逃逸/吸收边界概率流验证、全部不确定性与热态误差场景收敛尚未齐备。

## 任务5：硬件与误差
- [x] 一阶低通、延迟、数字采样、量化模块，独立与组合消融预实验。
- [x] AOD 生成与振镜整体搬运区别、参数来源分类、位置误差可视化。
- [ ] 真实频响、噪声PSD、相关误差与长距离完整装置建模待完成。

## 任务6：鲁棒优化
- [x] 优化执行器指令；同一模型获取实际势阱轨迹。
- [x] 谐振多初值与高斯额外初值，训练情景和冻结测试集分离。
- [x] 128组高斯静态扰动样本、配对bootstrap区间、经验尾部均值和样本最大值。
- [x] 已知一阶响应的解析逆补偿对照15组，保留不可行结果。
- [ ] 分布外/相关扰动验证、完整独立噪声收敛、严格最坏情况保证未完成。

## 任务7：转换条件
- [x] 三个时间、五个带宽下固定指令的谐振诊断优胜网格。
- [x] 正确标记为算法/波形依赖诊断，未包装成最终高斯相图。
- [ ] 具有新意的非平凡转换判据、半解析预测与高斯验证待完成；创新目标A未验收。

## 任务8：界与尺度
- [x] 已知经典运动学必要界、高斯最大力/Ehrenfest平均轨迹必要界，声明非QSL。
- [x] 谐振距离二次规律和大时间包络推导，区分已有结果与新贡献。
- [x] 三个已达到的高斯性能点，明确不构成全局前沿。
- [ ] 最短时间全局保证、经验证的新尺度规律与完整失效边界待完成；创新目标B未验收。

## 任务9：材料
- [x] 六张预实验核心图，原始/处理数据、绘图及一键复现脚本。
- [x] 英文研究初稿及补充方法源码；正文与补充均已成功编译过。
- [ ] 最近邻同设置复现、最终文献新颖性审查、JCR类别/年份核验与投稿材料待完成。

## 关口
- [ ] A：当前数值子测试通过，但原要求整体未全部完成。
- [ ] B：存在可解释的技术问题，尚未证明有别于已有工作的研究贡献。
- [ ] C：尚无经过完整独立验证的新颖转换规律或性能界。
- [ ] D：尚未达到可投稿标准。

后续优先级：最终补充参数核对与近邻基准复现；真实/更复杂执行器和相关误差；在上述条件下检验逆补偿后仍存在的可解释边界。不能将“已运行代码、已生成初稿”作为最终完成。





