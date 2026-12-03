# 原子相干控制自动标定平台

面向 Rabi、Ramsey 与 spin-echo 序列的**离线、合成数据**标定项目：模拟 shots 级观测，拟合拉比频率、失谐和相干时间，量化不确定度，并推荐下一测量时刻。

> 本项目验证相干控制的数据分析和实验设计闭环。它不连接、控制或配置脉冲发生器、激光器、相机、FPGA 或任何真实实验硬件。

```text
synthetic shot counts → QC → nonlinear fit + covariance → next measurement recommendation
                       └─ failed / undersampled run → reacquisition recommendation
```

## 快速运行

```powershell
cd D:\ferrite\qiskit_learning\coherence_calibration
& ..\.venv\Scripts\python.exe -m pip install -r requirements.txt
& ..\.venv\Scripts\python.exe scripts\reproduce.py --seed 11
& ..\.venv\Scripts\python.exe scripts\run_benchmark.py --seeds 12
& ..\.venv\Scripts\python.exe scripts\run_adaptive_campaign.py --cycles 12 --seed 23
& ..\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

生成：

- `results/coherence_summary.png`：三类序列的 shot 数据、误差条和拟合曲线；
- `results/calibration_report.json`：拟合值、标准差、拟合质量、下一点建议与输入哈希；
- `results/benchmark.json`：多随机种子误差汇总。
- `results/adaptive_campaign_ledger.json`：冻结漂移 law 下的运行记录、质控决定和仅供审批的 sequence proposal；
- `results/adaptive_campaign.png`：多轮拟合估计、合成真值和被拒绝运行。

## 实现与边界

- Rabi：估计 Rabi frequency、contrast 与 offset；
- Ramsey / Echo：估计 detuning、`T2*` / `T2`、contrast 与 offset；
- 拟合使用 binomial measurement uncertainty 加权非线性最小二乘；
- 下一测量时刻由拟合协方差下的局部预测方差选择；在 campaign 中，仅由 simulator 层模拟审批后追加该点并重新拟合；
- sequence compiler 只产生带 hash 的 pulse metadata，明确标注为 `not_authorized`，不能成为设备命令；
- prospective campaign 注入预定义漂移和失败运行，验证异常运行不会产出 fit 或 sequence proposal；
- failed run 和 shots 不足的 scan 会被拒绝，不能产生标定参数；
- 所有报告均写入 `hardware_control: disabled`。

详情见 [PROJECT_CARD.md](PROJECT_CARD.md) 和 [docs/validation_protocol.md](docs/validation_protocol.md)。
