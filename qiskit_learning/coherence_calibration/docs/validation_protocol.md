# 验证协议与真实实验接入边界

| 要求 | 证据 |
|---|---|
| Rabi 频率恢复 | `test_rabi_frequency_is_recovered` |
| Echo 的相干时间大于 Ramsey | `test_echo_is_longer_than_ramsey_for_nominal_truth` |
| 失败运行不产生标定 | `test_failed_run_is_rejected_without_hardware_command` |
| sequence proposal 不可执行且不存在同通道重叠 | `test_compiled_sequence_is_review_only_and_non_overlapping` |
| 推荐点由仿真层追加、不是分析层越权写入 | `test_adaptive_point_is_added_only_by_simulation_layer` |
| 多 seed 误差 | `scripts/run_benchmark.py` |
| 多轮漂移与失败恢复 | `scripts/run_adaptive_campaign.py` |

真实装置接入前，需要加入 sequence compiler、设备时间基准、原始 shot/event 数据、SPAM 误差模型、漂移监测、独立 reference measurement、访问控制与实验员审批日志。不能把此处合成 benchmark 外推为实际 gate fidelity 或 coherence performance。
