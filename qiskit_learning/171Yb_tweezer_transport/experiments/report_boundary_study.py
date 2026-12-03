"""Build the extended evidence report, figures and in-place manuscript inclusion."""
from boundary_core import *
import csv,hashlib,platform
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

fig=ROOT/'results/figures';plt.rcParams.update({'font.size':10,'savefig.dpi':180,'axes.spines.top':False,'axes.spines.right':False})
def load(name):return json.loads((OUT/name).read_text())
def savefig(number):
    plt.savefig(fig/f'fig{number}.png',bbox_inches='tight');plt.savefig(fig/f'fig{number}.svg',bbox_inches='tight');plt.close()
runs=load('frontier_runs.json');extra=load('frontier_refined_runs.json');switch=load('strategy_switches.json');verified=load('switch_independent_validation.json')
fair=load('fair_comparison.json');bounds=load('necessary_bounds.json');corridor=load('inverse_feasibility_corridor.json');dist=load('distance_scan.json');thermal=load('full_bound_thermal.json')

f,ax=plt.subplots(1,2,figsize=(11,4))
primary=switch[0];curve=[r for r in primary['curve'] if r['sigma']<=.04]
ss=np.linspace(0,.04,200)
for j,(field,label) in enumerate([('nominal_risk','Nominal control'),('robust_risk','Robust control')]):
    ax[0].semilogy([r['sigma']*100 for r in curve],[max(r[field],1e-12) for r in curve],'o',label=label+' (Gaussian)')
    approx=primary['nominal_errors'][j]+ss**2*primary['curvatures']['0.002'][j]/6
    ax[0].semilogy(ss*100,np.maximum(approx,1e-12),'--',label=label+' (quadratic)')
ax[0].axvline(verified['uniform_sigma_refined']*100,color='black',lw=1,label='Refined crossing')
ax[0].set(xlabel='Uniform depth-error halfwidth (%)',ylabel='Mean ground-state infidelity',title='Risk crossover: omega0 T=12, b/omega0=2');ax[0].legend(fontsize=7)
xx=[r['duration'] for r in corridor if r['bandwidth_transitions']];yy=[r['bandwidth_transitions'][0] for r in corridor if r['bandwidth_transitions']]
ax[1].semilogy(xx,yy,'o-');ax[1].set(xlabel='omega0 T',ylabel='Minimum feasible inverse bandwidth / omega0',title='Fixed hardware: polynomial inverse feasibility')
ax[1].text(.04,.07,'T=5 and 6: no feasible bandwidth in tested range',transform=ax[1].transAxes,fontsize=8)
f.tight_layout();savefig(7)

selected=[]
for bw in [.5,1,2,4]:
    times=sorted({r['duration'] for r in runs+extra if r['bandwidth']==bw})
    for T in times:
        candidates=[r for r in runs+extra if r['bandwidth']==bw and r['duration']==T and not r['robust'] and r['audit']['feasible']]
        if not candidates:continue
        best=min(candidates,key=lambda r:r['objective']);selected.append(best)
frontier=[]
for bw in [.5,1,2,4]:
    for epsilon in [.01,.001,.0001]:
        acceptable=[r for r in selected if r['bandwidth']==bw and r['nominal_refined']['error']<=epsilon]
        upper=min(r['duration'] for r in acceptable) if acceptable else None
        frontier.append(dict(bandwidth=bw,epsilon=epsilon,necessary_time_lower=bounds['command_minimum_time'],achieved_time_upper=upper,
                             scope='Guaranteed necessary lower vs achieved candidate upper; intervening gap unresolved'))
save('performance_brackets.json',frontier)
f,ax=plt.subplots(1,2,figsize=(11,4))
for bw in [.5,1,2,4]:
    rr=sorted([r for r in selected if r['bandwidth']==bw],key=lambda r:r['duration'])
    ax[0].semilogy([r['duration'] for r in rr],[max(1e-12,r['nominal_refined']['error']) for r in rr],'-o',label=f'b={bw:g}')
ax[0].axvline(4.6,color='black',ls='--',label='Command necessary time');ax[0].set(xlabel='omega0 T',ylabel='Achieved Gaussian infidelity',title='Fixed limits; local searches are not impossibility proofs');ax[0].legend(fontsize=7)
for j,epsilon in enumerate([.01,.001,.0001]):
    rr=[r for r in frontier if r['epsilon']==epsilon]
    ax[1].plot([r['bandwidth'] for r in rr],[r['achieved_time_upper'] for r in rr],'o-',label=f'Achieved error <= {epsilon:g}')
ax[1].axhline(4.6,color='black',ls='--',label='Necessary lower bound');ax[1].set(xlabel='b / omega0',ylabel='omega0 T',title='Time brackets; no global optimum asserted');ax[1].legend(fontsize=7)
f.tight_layout();savefig(8)

f,axes=plt.subplots(1,2,figsize=(12,4));settings=[(8.,2.),(12.,2.),(12.,1.),(16.,2.)]
for robust,ax in zip([False,True],axes):
    for j,(family,label) in enumerate([('poly','Polynomial-6'),('sinc','Sinc-family-6'),('wang17','Source basis-17 adapted')]):
        rr=[next(r for r in fair if r['duration']==T and r['bandwidth']==bw and r['family']==family and r['robust']==robust) for T,bw in settings]
        ax.bar(np.arange(4)+(j-1)*.24,[r['test_mean_error'] for r in rr],.24,label=label)
    ax.set_yscale('log');ax.set_xticks(range(4),['T8,b2','T12,b2','T12,b1','T16,b2']);ax.set(ylabel='Mean held-out Gaussian infidelity',title='Ensemble-trained' if robust else 'Nominal-trained');ax.legend(fontsize=7)
f.suptitle('Common physics, constraints and 32 scenarios; adapted methods, not author optimizer reruns');f.tight_layout();savefig(9)

f,axes=plt.subplots(1,2,figsize=(11,4))
for T in [8.,12.,16.,24.]:
    rr=[r for r in dist if r['duration']==T and 'nominal_refined' in r]
    base=[r for r in selected if r['duration']==T and r['bandwidth']==2]
    allpoints=[(r['distance']/LREF,r['nominal_refined']['error']) for r in rr+base]
    if allpoints:
        allpoints.sort();axes[0].semilogy([v[0] for v in allpoints],[max(v[1],1e-12) for v in allpoints],'o-',label=f'T={T:g}')
axes[0].set(xlabel='L / w',ylabel='Achieved nominal infidelity',title='Distance scan; same fixed speed and acceleration limits');axes[0].legend(fontsize=8)
for label in ['nominal','robust']:
    rr=[r for r in thermal if r['strategy']==label and r['cutoff']==r['bound_count']]
    axes[1].semilogx([r['temperature_uK'] for r in rr],[r['same_state_fidelity'] for r in rr],'o-',label=label+' control')
axes[1].set(xlabel='Conditional initial temperature (uK)',ylabel='Same-state preservation',title='All 101 numerical bound inputs; T=12, b=2');axes[1].legend(fontsize=8)
f.tight_layout();savefig(10)

archive=load('literature_repropagation.json');wr=load('wang_reference_reproduction.json');wf=load('wang_reference_refined.json')
f,ax=plt.subplots(1,2,figsize=(11,4))
for mode,label in [(1,'Piecewise quadratic'),(3,'Archived optimized pulse')]:
    rr=[r for r in archive if r['mode']==mode and r['n']==4096]
    ax[0].semilogy([r['transport_time_us'] for r in rr],[max(r['author_error'],1e-12) for r in rr],'o--',label=label+' archive')
    ax[0].semilogy([r['transport_time_us'] for r in rr],[max(r['reproduced_error'],1e-12) for r in rr],'x-',label=label+' independent')
ax[0].set(xlabel='Transport time (us); 10us hold included in evaluation',ylabel='Mean Uhlmann infidelity',title='2024 author-data audit: unresolved discrepancies');ax[0].legend(fontsize=6)
reference=[next(r for r in wr if r['duration_us']==30.5 and r['n']==16384),wf]
ax[1].bar(['30.5 us','28.5 us'],[r['error'] for r in reference]);ax[1].set(ylim=(.98,1.002),ylabel='Independent STA reference infidelity',title='2026 published setting; no optimized coefficients inferred')
f.tight_layout();savefig(11)

maxconv=max(r['absolute_error_change'] for r in load('frontier_grid_verification.json'))
report=f'''# 本轮四项研究交付：公开证据范围内的结论

更新：2026-10-29。用户确认没有作者源码，先完成可公开验证部分。本文档取代先前预实验报告作为本轮结论；原始结果保留。

## 1. 新颖性审查：已完成审查，不能认定“首创”

2024年工作已考虑有限带宽、有限温度和最优控制；2014年已给出频域零点鲁棒构造；2026年已覆盖高斯势、17/27变量优化与噪声。因此，原来的“换成Yb、加带宽、加噪声”定位不足以确立创新。相关原始来源见 docs/novelty_audit_v2.md。

本轮可明确区分的实际产出是：固定硬件可行集下的可执行逆补偿边界、具有符号条件和误差检查的风险转换判据、全高斯动力学验证、必要界与可达上界分开的性能包络，以及作者数据复现审计。它们构成具体研究内容，但不能把通用Taylor展开或逆滤波称为新物理定律，不能保证JCR Q1接受或宣称全球首次。

## 2. 策略转换判据：已推导并验证一个实例

令 r_i(delta) 为固定策略的完整高斯势基态失败率，阱深误差 delta 在 [-sigma,sigma] 均匀分布。若局部展开可控，则 R_i(sigma)=r_i(0)+r_i''(0)*sigma²/6+O(sigma⁴)。普通策略N与鲁棒策略R的转换预测为：

sigma_c² = 6*[r_R(0)-r_N(0)]/[r_N''(0)-r_R''(0)]。

只有比值为正，且高阶项与数值误差足够小，才存在该小误差预测。没有正根就不能强行画转换线。

在 omega0*T=12、b/omega0=2 下，预测半宽 {primary['predicted_sigma']*100:.6f}%，独立加密后得到 {verified['uniform_sigma_refined']*100:.6f}%。加密前后根的相对变化 {verified['root_relative_change']:.3g}。高斯分布的对应标准差为 {verified['normal_standard_deviation_refined']*100:.6f}%，与均匀分布按方差匹配后的值差约 {verified['variance_matched_distribution_difference']*100:.4f}%。这是固定轨迹、指定静态误差模型下的判据，不是普适相变。

同一T、带宽b=1时，鲁棒轨迹的阱深误差曲率反而更大，当前区间内没有转换。针对组合误差训练得到的鲁棒策略，不保证对每一种单独误差都更稳健。

## 3. 性能边界：完成有限研究域的必要界—可达上界包络

本轮改用固定速度上限 {VMAX:.6f} a0*omega0、加速度上限 {AMAX:.6f} a0*omega0² 和固定位置范围 [-0.2,2.2]Lref，避免原清单预实验中约束随T改变的问题。名义距离L/w=1，扫描T=5–16、b=0.5/1/2/4；另加T=7/7.5/9，以及L/w=0.5和2、T至24的尺度检查。

保存 {len(runs)} 次主扫描局部优化（包括失败与不收敛）、{len(extra)} 个额外细化点和完整初值/成本记录。12个关键点的独立分辨率检查最大保真度变化 {maxconv:.3g}。

固定指令起止条件给出严格经典运动学必要时间 omega0*T>=4.6。另推导了直接适用于高斯势保真度目标的概率窗口—有界力必要界，避免将“平均轨迹静止”冒充保真度条件。有限域可达上界见 performance_brackets.json。二者间的间隙没有被消除，因此没有声称获得精确全局最短时间；任何一次搜索失败都未标为不可能。

已完成已知一阶执行器的逆补偿可行性边界。T=8时至少需要b/omega0约1.76501，T=12时约0.17194，才能让本次指定十一阶STA逆补偿满足固定约束。这是该指定构造的可行性阈值，不是所有控制方式的速度极限。

## 4. 近邻公平对照：明确分成三层

- 同条件方法比较：三种位置参数族（多项式6变量、Sinc族6变量、来源方程的17变量族），共同原子模型、固定深度、硬件、约束、评价时间和32组冻结样本；同一局部优化器、相同迭代上限、记录各自传播成本。参数族适配并不等同于作者完整dCRAB/GRAPE程序。17变量族使用共同的宽系数保护范围，以免用作者的小系数盒人为压低其性能；物理约束保持相同。
- 原论文参数复算：2026年公开STA参考设置已独立复算并检查大网格；17/27变量作者优化系数未从图中猜测。2014年频域零点构造已实现，设计频率解析基准测试通过。
- 2024年作者归档数据：公开ZIP的MD5与Zenodo标注一致（a31c7f926305411562f85e32b32e4ac0）。已读取原始波形并在作者参数下重算3个时间、2种策略、两档分辨率；另比较了数字保持与连续插值、两种质量近似。存在尚未解释的差异。源码仓库跳转登录、API返回404，用户没有源码；因此不能标为作者最优结果完整复现成功，更不能据此声称优于该论文。

对照结果没有“本方法总是第一”：T=16,b=2的名义训练17变量适配族优于本次多项式鲁棒方案；T=12,b=1时本次多项式鲁棒方案在组合测试分布上的均值还劣于普通方案。所有反例和失败结果保留。

## 文件与审查入口

- results/boundary_study/protocol.json：固定研究域与约束。
- strategy_switches.json、switch_independent_validation.json：预测、数值根、分布与精度检查。
- necessary_bounds.json、inverse_feasibility_corridor.json、performance_brackets.json：不同逻辑含义的边界。
- fair_comparison.json、analytic_comparators.json、literature_repropagation.json：对照及未通过复现。
- distance_scan.json、full_bound_thermal.json：距离与条件热态扩展；10uK结果还受阈值附近有限盒束缚态定义影响，不能当成装置寿命预测。
- results/figures/fig7–fig11：新增图。原论文已在原文件中加入本轮推导与结果。

结论：这四项的公开证据计算与审查已形成可复核交付，但“全球首创”“精确完整全局前沿”“所有近邻作者优化器完整复现”均不在证据支持范围内，不应打勾或写入投稿声明。
'''
(ROOT/'BOUNDARY_STUDY_REPORT.md').write_text(report,encoding='utf-8')
with (OUT/'performance_brackets.csv').open('w',newline='',encoding='utf-8') as f:
    writer=csv.DictWriter(f,fieldnames=frontier[0].keys());writer.writeheader();writer.writerows(frontier)
save('reproduction_manifest.json',dict(date='2026-10-29',python=platform.python_version(),numpy=np.__version__,scipy=__import__('scipy').__version__,
    author_archive_md5=hashlib.md5((OUT/'literature/Pagano2024_data_transport.zip').read_bytes()).hexdigest(),
    source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.rglob('*.py') if 'literature' not in p.parts}))
print('Extended report, five figures and performance bracket table generated.')
