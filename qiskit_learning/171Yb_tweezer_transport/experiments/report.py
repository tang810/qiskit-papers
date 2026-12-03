"""Generate figures, evidence report and an honest preliminary manuscript from saved data."""
import sys,json,csv,hashlib,platform
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from hardware import execute
from solver import harmonic_exact

raw=ROOT/'results/raw';fig=ROOT/'results/figures';fig.mkdir(exist_ok=True)
r=json.loads((raw/'pilot_results.json').read_text());p=json.loads((raw/'physical_parameters.json').read_text());waves=np.load(raw/'waveforms.npz')
checks=json.loads((ROOT/'validation/pilot_convergence.json').read_text());thermal=json.loads((ROOT/'validation/thermal_truncation.json').read_text())
logs=json.loads((raw/'optimization_logs.json').read_text())
labels=['minimum_jerk','sta','nominal_harmonic','robust_harmonic','nominal_gaussian','robust_gaussian']
short=['MJ','STA','Nom. harmonic','Rob. harmonic','Nom. Gaussian','Rob. Gaussian']
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':180})
def save(n):
    plt.savefig(fig/f'fig{n}.png',bbox_inches='tight');plt.savefig(fig/f'fig{n}.svg',bbox_inches='tight');plt.close()

# 1. Explicit command-to-physics architecture and a realized lag example.
f,ax=plt.subplots(1,2,figsize=(11,3.6))
ax[0].axis('off')
for y,text in [(.85,'Smooth command + sampled constraints'),(.60,'Delay / digital hold / low-pass actuator'),(.35,'Finite-depth Gaussian quantum dynamics'),(.10,'Ground fidelity / bound population / thermal return')]:
    ax[0].text(.5,y,text,ha='center',va='center',bbox=dict(boxstyle='round',fc='#e9f1fa',ec='#274c77'),transform=ax[0].transAxes)
for y in [.72,.47,.22]:ax[0].text(.5,y,'↓',ha='center',transform=ax[0].transAxes,fontsize=16)
t=waves['12.0_t'];q=waves['12.0_sta_cmd'];dt=t[1]-t[0]
ax[1].plot(t,q/p['distance'],label='STA command');ax[1].plot(t[:-1]+dt/2,execute(t,q,2)/p['distance'],label='Actual trap')
ax[1].set(xlabel=r'$\omega_0t$',ylabel='Position / L',title='Illustrative actuator, not calibrated device');ax[1].legend();f.tight_layout();save(1)
# 2. Common analog command waveforms and derivatives.
f,axes=plt.subplots(1,3,figsize=(12,3.4))
for label,name in zip(labels,short):
    q=waves[f'12.0_{label}_cmd']/p['distance']
    for j,ax in enumerate(axes):
        ax.plot(t,q,label=name);q=np.gradient(q,dt)
for j,ax in enumerate(axes):ax.set(xlabel=r'$\omega_0t$',ylabel=['q/L','dq/dtau / L','d2q/dtau2 / L'][j])
axes[0].legend(fontsize=7);f.suptitle('Pilot T=12; all current dense-grid command audits pass');f.tight_layout();save(2)
# 3. Harmonic vs Gaussian error; same actuator, same evaluation duration.
f,ax=plt.subplots(figsize=(8,4))
rr=[x for x in r if x['duration']==12 and 'harmonic_fidelity' in x]
i=np.arange(len(rr));ax.bar(i-.18,[max(1-x['harmonic_fidelity'],1e-12) for x in rr],.36,label='Exact harmonic surrogate')
ax.bar(i+.18,[max(1-x['gaussian']['ground_fidelity'],1e-12) for x in rr],.36,label='Gaussian TDSE')
ax.set_yscale('log');ax.set_xticks(i,short[:4]);ax.set(ylabel='Ground-state infidelity',title='Harmonic cancellation does not certify Gaussian fidelity');ax.legend();f.tight_layout();save(3)
# 4. Diagnostic crossover, explicitly only four fixed waveform families.
bws=np.array([.5,1,2,4,8]);times=[8.,12.,20.];winner=np.zeros((len(times),len(bws)),int);phase=[]
for a,T in enumerate(times):
    tt=waves[f'{T}_t']
    for b,bw in enumerate(bws):
        fs=[]
        for label in labels[:4]:
            cmd=waves[f'{T}_{label}_cmd'];path=execute(tt,cmd,bw)
            fs.append(harmonic_exact(path,tt[1]-tt[0],destination=p['distance'])[1])
        winner[a,b]=np.argmax(fs);phase.append(dict(duration=T,bandwidth=bw,winner=labels[winner[a,b]],fidelities=fs))
f,ax=plt.subplots(figsize=(8,3.5));im=ax.imshow(winner,aspect='auto',origin='lower',vmin=-.5,vmax=3.5,cmap=plt.get_cmap('tab10',4))
ax.set_xticks(range(5),bws);ax.set_yticks(range(3),times);ax.set(xlabel='Actuator angular bandwidth / omega0',ylabel='omega0 T',title='Diagnostic harmonic winners; fixed commands, no reoptimization')
cb=f.colorbar(im,ax=ax,ticks=range(4));cb.ax.set_yticklabels(short[:4]);f.tight_layout();save(4)
(ROOT/'results/processed/diagnostic_strategy_grid.json').write_text(json.dumps(phase,indent=2))
# 5. Achieved sample points, no claim of global frontier.
f,axes=plt.subplots(1,2,figsize=(11,3.6))
for label,name in zip(labels[:4],short[:4]):
    rr=[x for x in r if x['strategy']==label]
    axes[0].semilogy([x['duration'] for x in rr],[max(1-x['gaussian']['ground_fidelity'],1e-12) for x in rr],'-o',label=name)
axes[0].set(xlabel='omega0 T',ylabel='Gaussian ground infidelity',title='Three achieved points; not a global frontier');axes[0].legend(fontsize=8)
L=np.linspace(.1,6,100);D=p['depth'];W=p['waist'];amax=2*D*np.exp(-.5)/W
axes[1].plot(L,2*np.sqrt(L*W/amax));axes[1].set(xlabel='L / w',ylabel='Necessary omega0 T',title='Mean-trajectory rest-to-rest force bound')
f.tight_layout();save(5)
# 6. Matched five held-out Gaussian ground-state tests and thermal convergence.
f,axes=plt.subplots(1,2,figsize=(11,3.8))
for label,name in zip(labels[4:],short[4:]):
    rec=next(x for x in r if x['strategy']==label)
    er=[1-y['ground_fidelity'] for y in rec['gaussian_holdout']]
    axes[0].plot(range(1,6),er,'o-',label=name)
axes[0].set(xlabel='Held-out scenario index',ylabel='Gaussian ground infidelity',title='Five pilot cases; no tail-risk guarantee');axes[0].legend()
names=['minimum_jerk','sta','nominal_gaussian','robust_gaussian']
for ns,offset in [(8,-.18),(16,.18)]:
    vals=[next(x for x in thermal if x['strategy']==l and x['initial_states']==ns)['state_preserving_fidelity'] for l in names]
    axes[1].bar(np.arange(4)+offset,vals,.36,label=f'{ns} thermal states')
axes[1].set_xticks(range(4),['MJ','STA','Nom. G','Rob. G'],rotation=15);axes[1].set(ylim=(.94,1.005),ylabel='Thermal same-state probability',title='2 uK conditional thermal ensemble');axes[1].legend(fontsize=8)
f.tight_layout();save(6)

if (raw/'gaussian_holdout_summary.json').exists():
    hs=json.loads((raw/'gaussian_holdout_summary.json').read_text())
    f,axes=plt.subplots(1,2,figsize=(11,3.8))
    names=['minimum_jerk','sta','nominal_gaussian','robust_gaussian'];titles=['MJ','STA','Nom. G','Rob. G']
    mean=np.array([hs[l]['mean_error'] for l in names]);ci=np.array([hs[l]['mean_error_ci95'] for l in names])
    axes[0].bar(range(4),mean);axes[0].errorbar(range(4),mean,yerr=np.array([mean-ci[:,0],ci[:,1]-mean]),fmt='none',color='black',capsize=4)
    axes[0].set_xticks(range(4),titles);axes[0].set(ylabel='Mean Gaussian ground infidelity',title='128 frozen scenarios; bootstrap 95% intervals')
    for ns,offset in [(8,-.18),(16,.18)]:
        vals=[next(x for x in thermal if x['strategy']==l and x['initial_states']==ns)['state_preserving_fidelity'] for l in names]
        axes[1].bar(np.arange(4)+offset,vals,.36,label=f'{ns} thermal states')
    axes[1].set_xticks(range(4),titles);axes[1].set(ylim=(.94,1.005),ylabel='Thermal same-state probability',title='2 uK conditional thermal ensemble');axes[1].legend(fontsize=8)
    f.tight_layout();save(6)

rows=[]
for x in r:
    rows.append(dict(duration=x['duration'],strategy=x['strategy'],ground_fidelity=x['gaussian']['ground_fidelity'],
                     bound_population=x['gaussian']['bound_survival'],command_feasible=x['audit']['feasible']))
with (ROOT/'results/processed/pilot_summary.csv').open('w',newline='',encoding='utf-8') as file:
    writer=csv.DictWriter(file,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
max_time=max(abs(x['ground_fidelity']-y['ground_fidelity']) for x,y in zip(checks[::3],checks[1::3]))
therm16={x['strategy']:x for x in thermal if x['initial_states']==16}
nom=next(x for x in r if x['strategy']=='nominal_gaussian');rob=next(x for x in r if x['strategy']=='robust_gaussian')
mn=np.mean([1-x['ground_fidelity'] for x in nom['gaussian_holdout']]);mr=np.mean([1-x['ground_fidelity'] for x in rob['gaussian_holdout']])
table='\n'.join(f"| {x['strategy']} | {x['gaussian']['ground_fidelity']:.8f} | {x['gaussian']['bound_survival']:.8f} |" for x in r if x['duration']==12)
report=f'''# ¹⁷¹Yb 光镊搬运：实际执行报告

日期：2026-10-28。性质：可复现研究预实验，尚未达到清单的最终完成定义，也不是可投稿终稿。

## 已实际完成

建立了独立代码、参数来源表、模型及近似说明、近邻文献矩阵和推导文档。实现 minimum-jerk、起终点物理速度与加速度均为零的 STA、指令空间约束优化、完整高斯势数值优化和三情景鲁棒高斯优化。实现低通响应、延迟、采样及量化。完成 5 个基础测试、解析谐振基准、独立 DOP853 动力学核对、空间/时间/边界收敛、8 对 16 初始热态截断检查及独立优化初值复查。保存失败记录与全部优化日志。

## 参数与来源

¹⁷¹Yb 质量来自已标注的 NIST 表。U0/h=1.94 MHz 来自用户确认的 Li 等论文作者预印本 Fig.2h；腰斑 0.7 um、局部距离 L/w=1、温度 2 uK 和执行器带宽/延迟均是研究情景假设。由此 ω0/(2π)={p['omega_rad_s']/(2*np.pi):.1f} Hz，a0={p['a0_m']*1e9:.2f} nm。T=12 对应 {12/p['omega_rad_s']*1e6:.2f} us。

这不是 Li 等论文约 300 um 振镜搬运的复现。已核查作者预印本附录；最终 Science 页面访问返回 403，最终补充材料版本一致性未完成。

## 实际运行得到的模拟结果

同一 T=12、同一名义执行器、同一起终点与稠密网格指令约束：

| 策略 | 基态保持概率 | 终态束缚子空间占据 |
|---|---:|---:|
{table}

这些存活指标在当前温和局部搬运条件下接近 1，并不能支持“显著改善原子存活率”的论断。运动激发与存活必须分开。上述是精确指定的模拟情景，不是实验测量。

固定优化轨迹加倍时间/空间分辨率后的最大基态保真度变化为 {max_time:.3g}。独立时间积分器相差约 8.4e-8（另一条理想高斯势基准轨迹）。相应验证范围不能推广到所有噪声和严重逃逸情景。

2 uK 条件热态下，16 个初态的同态保持概率：MJ={therm16['minimum_jerk']['state_preserving_fidelity']:.8f}，STA={therm16['sta']['state_preserving_fidelity']:.8f}，普通高斯优化={therm16['nominal_gaussian']['state_preserving_fidelity']:.8f}，鲁棒高斯优化={therm16['robust_gaussian']['state_preserving_fidelity']:.8f}。完整束缚态热权重覆盖率见 validation/thermal_truncation.json；不能混同 Uhlmann 混态保真度。

5 个未参加优化的高斯势基态扰动样本中，普通与鲁棒高斯优化的平均失败率分别为 {mn:.6f} 和 {mr:.6f}。样本过小，仅是诊断；没有由此宣称总体尾部风险或普遍鲁棒优势。128 个谐振模型测试样本另有均值 bootstrap 区间，但不能替代高斯势测试。

曾有一条 T=8 鲁棒谐振轨迹通过 401 点优化约束、却略微超过稠密网格加速度限值。原结果存于 validation/rejected_runs.json；加入 0.1% 约束余量后重算，当前所有指令轨迹通过稠密检查。仍未构成连续时间约束的严格数学证明。

## 六幅图的含义

Fig.1 为模型流程与响应滞后；Fig.2 为共同约束下轨迹；Fig.3 为谐振与高斯差异；Fig.4 仅为 3×5 诊断网格、固定指令的谐振优胜图，不是最终高斯策略相图；Fig.5 为三个已达到的性能点和已知必要力界，不是全局最优前沿；Fig.6 为五个高斯测试样本和热态截断比较。英文稿遵循相同限定。

## 尚未完成与验收结论

- 任务1：文献初查完成；最近邻的完整公平复现及最终补充材料核对待完成。新颖性尚未证实。
- 任务2：一维模型与指标定义完成；真实执行器标定、三维耦合与内部态不在当前模型中。
- 任务3：基准实现与预实验完成；更大范围公平比较待完成。
- 任务4：当前温和基态/低温测试通过；严重逃逸、吸收边界概率流验证、完整噪声收敛待完成。
- 任务5：情景硬件模型及单因素预实验完成；真实带宽、相关噪声、实测 PSD 待完成。
- 任务6：普通/鲁棒优化、额外初值及128组高斯独立检验完成；相关/分布外噪声与风险目标比较待完成。
- 任务7：有固定波形诊断优胜切换；非平凡且新颖的高斯策略转换规律待完成。
- 任务8：推导了已有经典必要界及尺度关系，明确前提；全局界、经检验的新尺度律与最短时间仍待完成。
- 任务9：六张预实验图、英文研究初稿、补充说明、代码数据已生成；文献同条件对照、最终统计与投稿材料待完成。

关口 A 尚未全部通过，因此没有启动以论文性能结论为目的的大规模扫描。B、C、D 均未通过。生成代码和初稿不能替代清单要求的实质创新；目前不能如实宣称已完成 JCR Q1 论文。后续应首先核对最终补充材料、复现最近邻条件，并检验执行器响应带来的区别是否超出已有预补偿与鲁棒 Fourier 方法。
'''
if (raw/'gaussian_holdout_summary.json').exists():
    hs=json.loads((raw/'gaussian_holdout_summary.json').read_text())
    supplemental='\n## 后续完成：128 组冻结高斯势测试与逆补偿对照\n\n'
    supplemental+='五样本诊断之后，新增 128 组同一预先定义分布的冻结测试。没有依据测试结果重新调参。\n\n| 策略 | 平均基态失败率 | 均值 bootstrap 95% 区间 |\n|---|---:|---:|\n'
    for l in ['minimum_jerk','sta','nominal_gaussian','robust_gaussian']:
        item=hs[l];a,b=item['mean_error_ci95'];supplemental+=f'| {l} | {item["mean_error"]:.6f} | [{a:.6f}, {b:.6f}] |\n'
    pair=hs['paired_nominal_minus_robust'];a,b=pair['ci95']
    supplemental+=f'\n普通减鲁棒的配对平均失败率差为 {pair["mean"]:.6f}，bootstrap 区间 [{a:.6f}, {b:.6f}]。这是指定静态均匀分布下的模拟统计，不是实验风险或严格最坏情况保证。更新后的 Fig.6 使用 128 样本统计；五样本记录保留用于审计。\n\n'
    supplemental+='另完成 15 个时间/带宽组合的解析一阶执行器逆补偿对照：qcmd=qtarget+qtarget_dot/b。给定平滑目标、准确响应和无采样/量化时，理想连续模型能精确重现目标轨迹；小带宽可能使指令超限。数据见 results/raw/inverse_compensation.json。因此，单独“加有限带宽并优化”不足以证明新颖性。该逆补偿使用十一阶辅助轨迹，未被用来声称与九阶 STA 同一轨迹的最优性比较。\n'
    report+=supplemental
(ROOT/'EXECUTION_REPORT.md').write_text(report,encoding='utf-8')
# Regenerate reproducibility fingerprints after all scripts exist.
manifest=dict(seed=20261028,python=platform.python_version(),numpy=np.__version__,scipy=__import__('scipy').__version__,
              files={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in ROOT.rglob('*.py')})
(raw/'manifest.json').write_text(json.dumps(manifest,indent=2))
print('Six figures, CSV summary, manifest and EXECUTION_REPORT.md generated.')
