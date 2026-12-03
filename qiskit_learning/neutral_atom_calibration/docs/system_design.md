# 系统设计

## 状态与数据流

```text
Simulator (truth sealed away) → image + run_id → QC → lattice alignment → occupancy
                                              └─ rejected → reacquisition recommendation
accepted alignment → state estimator → drift uncertainty → review recommendation
```

`CalibrationPipeline.analyze(image, run_id)` 不接收 truth。只有 `scripts/run_benchmark.py` 可以将 pipeline 输出与 simulator truth 比较。

## 推荐策略

| 状态 | 触发条件 | 输出 |
|---|---|---|
| 正常 | QC 接收，漂移与占据正常 | `continue_monitoring` |
| 警告 | 位移超过 warning 或占据率偏低 | `human_review_recommended` |
| 严重 | 位移超过 critical | `recalibration_recommended` |
| 数据故障 | 低 SNR / 饱和 QC 拒绝 | `data_reacquisition_recommended` |

任何状态都不会生成设备命令。真实设备接入必须采用经过审批的独立控制层，并保持默认 fail-safe。
