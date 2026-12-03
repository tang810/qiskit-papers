"""Consistent evidence ledger and local source package. Does not assert research completion."""
from pathlib import Path
import json,shutil,hashlib,sys,subprocess
ROOT=Path(__file__).resolve().parents[1]
source=Path('D:/Users/ymt/Downloads/171Yb_%E5%85%89%E9%95%8A%E9%B2%81%E6%A3%92%E6%90%AC%E8%BF%90_%E4%BB%BF%E7%9C%9F%E8%AE%BA%E6%96%87%E4%BB%BB%E5%8A%A1%E6%B8%85%E5%8D%95.md')
if source.exists():shutil.copyfile(source,ROOT/'CHECKLIST_SOURCE.md')
paper=ROOT/'paper/manuscript.tex'
s=paper.read_text(encoding='utf-8')
s=s.replace('A three-scenario robust optimization improves several held-out examples, but the Gaussian test sample is too small for population risk claims.',
            'A three-scenario robust optimization reduces mean error in 128 frozen Gaussian scenarios under an explicitly assumed uncertainty distribution.')
paper.write_text(s,encoding='utf-8')
report=ROOT/'EXECUTION_REPORT.md';s=report.read_text(encoding='utf-8')
s=s.replace('Fig.6 为五个高斯测试样本和热态截断比较','Fig.6 已更新为 128 个高斯测试样本和热态截断比较')
s=s.replace('、逆补偿对照、充分大的高斯独立样本','、相关噪声分布外验证')
report.write_text(s,encoding='utf-8')
ledger='''# 按原清单逐项验收记录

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
'''
(ROOT/'TASK_STATUS.md').write_text(ledger,encoding='utf-8')
print('Task-by-task evidence ledger and consistent manuscript status updated.')
