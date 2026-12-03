# 验证协议与结果主张边界

## 已覆盖的验收项

| 需求 | 可执行证据 |
|---|---|
| 已知平移的恢复 | `test_translation_is_recovered_to_search_precision` |
| 坏帧不会污染滤波状态 | `test_saturated_frame_is_rejected_and_cannot_update_filter` |
| 不会发出设备命令 | `test_reports_never_enable_hardware_control` |
| 可复现运行 | `python scripts/reproduce.py --frames 50 --seed 7` |

## 当前数值模型

图像由二维 Gaussian PSF、Poisson shot noise、Gaussian read noise、缓慢背景梯度和可控故障构成。`truth` 只由 simulator 返回以评估 benchmark；`CalibrationPipeline` 的输入只有图像及 run id，不能访问 simulator truth。

## 不应作出的主张

- 不应称为中性原子装置的真实稳定性数据；
- 不应把像素级阈值直接转换为光镊位置、频率、温度或保真度指标；
- 不应将 `recalibration_recommended` 解释为真实硬件动作；
- 不应将合成占据率 classifier 的性能外推为真实相机或原子损失率。

## 真实实验接入前的最低补充

需要经版本化的相机标定、暗场/平场、真实 PSF、时钟同步、设备状态、原始图像存储、盲测标注集、异常恢复 SOP 和独立装置专家审批。接入后还必须按真实采集条件重新标定各阈值与不确定度模型。
