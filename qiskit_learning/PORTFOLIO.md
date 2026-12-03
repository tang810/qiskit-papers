# 量子算法 / QEC 投递作品集

## 推荐投递顺序

1. **[Surface Code Decoder Benchmark](qec_surface_code_benchmark/PROJECT_CARD.md)**：量子纠错、detector events、MWPM、逻辑错误率与 Monte Carlo 不确定度；
2. **[手写 VQE 与 Pauli 测量验证](VQE_PROJECT_CARD.md)**：量子算法与数值验证基础；
3. **[物理约束主动学习：冷原子 Hall 标定](HALL_PROJECT_CARD.md)**：研究方法、数据血缘、盲测和负结果；
4. **[中性原子阵列标定](neutral_atom_calibration/PROJECT_CARD.md)**、**[原子相干控制自动标定](coherence_calibration/PROJECT_CARD.md)**：Additional Projects，仅在实验系统岗位前移。

## 投递陈述

主张应与每个项目证据一致：所有现有 QEC/VQE 结论来自模拟；Hall 项目来自公开 DMRG、有限 ED 和合成 prospective 验证；原子阵列和相干标定项目为 synthetic-only digital twin。没有项目可表述为真实硬件控制或真实硬件性能。

## 复现入口

```powershell
# QEC 主项目
cd qec_surface_code_benchmark
& ..\.venv\Scripts\python.exe scripts\reproduce.py

# VQE 基础项目
cd ..
& .\.venv\Scripts\python.exe 13_two_qubit_vqe_exact.py
& .\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
