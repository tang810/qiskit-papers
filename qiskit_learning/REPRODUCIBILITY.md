# Hall 主动学习可复现记录

本项目在 Windows、Python `3.12.10`、NumPy `2.5.3`、Matplotlib `3.11.2`、Qiskit `2.5.2` 与 Qiskit Aer `0.17.2` 上运行并验证。完整直接依赖已固定于 `requirements.txt`；虚拟环境外的操作系统、BLAS 实现和实验室数据管理系统不在本仓库控制范围内。

## 公开数据

公开作图数据来自 Zenodo record 7485725。下载的 `datasets.zip` SHA-256 是：

```text
9D61EA38D9BC1D36D1424606648E8CF88F09C48AB8D8A49DC3589B9E0DC4AFD2
```

本地解压目录为 `data/zenodo_7485725/`。Fig. 2–4 是处理后作图数据；Fig. S10B 是用于离线样本效率验证的 DMRG 曲线。两者都不是 prospective 原始实验日志。

## 从干净环境复跑

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -W error 21_prepare_zenodo_hall_data.py
python -W error 22_prepare_zenodo_fig2_timecourse.py
python -W error 24_dmrg_s10_active_learning.py
python -W error 25_dmrg_s10_multi_seed_benchmark.py --seeds 20 --tube-average 20
python -W error 25_dmrg_s10_multi_seed_benchmark.py --seeds 20 --tube-average 25
python -W error 25_dmrg_s10_multi_seed_benchmark.py --seeds 20 --tube-average 30
python -W error 28_dmrg_s10_plateau_benchmark.py --seeds 20 --posterior-samples 400
python -W error -m unittest discover -s tests -v
python -m pip check
```

也可用一键入口：

```powershell
.\.venv\Scripts\python.exe 34_reproduce_hall_project.py
```

`--quick` 会降低 multi-seed 数量，仅用于冒烟复现；默认模式生成完整结果与 `results/hall_reproduction_manifest.json`。

运行 `28` 会覆盖其同名结果 CSV/JSON；它是确定性的。每次 prospective 实验分析则应保留输入 CSV、`26_validate_hall_measurements.py` 输出的 SHA-256 质控报告、每轮计划 JSON 和本仓库的 commit 标识。

## 不能从本仓库复现的事项

无法复现或证实：原始 TOF/SG 图像处理、装置校准、每轮实验耗时、运行失败率和真实实验效率。因此本仓库的 DMRG 结果只能表述为离线数值规划验证。真实数据进入流程前，使用 `data/templates/prospective_hall_summary_template.csv`，并执行 `26_validate_hall_measurements.py --strict-prospective`。
