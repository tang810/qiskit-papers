# 中性原子阵列标定与漂移监控数字孪生

一个**离线、合成数据、无硬件控制权限**的中性原子光镊阵列标定项目。它模拟荧光成像，拟合阵列平移，判定格点占据，拒绝低质量帧，并用状态估计追踪漂移，最终输出仅供人工复核的建议。

> 这是用于算法和数据治理验证的数字孪生，**不是**真实中性原子实验结果，也不会连接或控制相机、SLM、AOM、FPGA、激光器或任何实验设备。

## 问题与系统边界

```text
synthetic fluorescence images
       ↓
image QC ── rejected frame → reacquisition recommendation
       ↓ accepted frame
lattice translation + site occupancy
       ↓
Kalman-style drift estimate
       ↓
continue / human review / recalibration recommendation
```

输出报告携带输入 SHA-256、质量指标、参数不确定度和推荐理由。报告只有建议语义；`hardware_control` 始终为 `disabled`。

## 快速开始

```powershell
cd neutral_atom_calibration
python -m pip install -r requirements.txt
python scripts/reproduce.py --frames 50 --seed 7
python scripts/run_benchmark.py
python -m unittest discover -s tests -v
```

运行后生成：

- `results/calibration_summary.png`：合成荧光图像、名义阵列和漂移估计；
- `results/calibration_report.json`：逐帧 QC、占据估计、漂移与建议；
- `results/summary.json`：可复现运行摘要。

## 已实现能力

- `8×8` 二维方格阵列与二维 Gaussian PSF；
- 原子缺失、Poisson/readout noise、背景梯度、随机/线性漂移；
- low-SNR、defocus、saturation 故障注入；
- 以 aperture signal 对齐名义 lattice，得到全局 `(x, y)` 平移，并作局部旋转/均匀格距拟合；
- 逐格点 SNR 与占据概率；
- 饱和与低 SNR 的质量控制；
- 仅允许 accepted 帧更新的二维 Kalman-style drift filter；
- 基于阈值的、可追溯的人工复核/重标定建议。

## 验证规则

自动测试验证：已知整数像素平移可被恢复；饱和帧被拒绝且不更新状态；所有报告永久禁用硬件控制。详细验证范围、指标和真实实验接入前的缺口见 [docs/validation_protocol.md](docs/validation_protocol.md)。

`scripts/run_benchmark.py` 可在独立 benchmark 阶段读取 simulator truth，报告不同故障下的平移 RMSE、占据 F1 和帧拒绝数；生产分析管线不读取这些真值。

## 面试表述

我实现了一个中性原子阵列的离线数字孪生标定系统：从含噪合成荧光图像中拟合阵列位移、估计占据状态，并持续追踪漂移。质量不合格的图像无法更新标定状态；所有输出都附带不确定度、输入哈希和人工审批边界。该系统验证的是标定分析与数据治理闭环，不宣称真实硬件实验结果。
