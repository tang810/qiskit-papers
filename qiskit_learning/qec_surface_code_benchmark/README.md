# Surface Code Decoder Benchmark

面向量子算法/量子纠错岗位的可复现项目：使用 [Stim](https://github.com/quantumlib/Stim) 生成旋转表面码记忆电路的 detector events，用 [PyMatching](https://github.com/oscarhiggott/PyMatching) 的 minimum-weight perfect matching（MWPM）解码，并统计逻辑错误率及其 binomial 标准误差。

> 所有结果均为 stabilizer-circuit simulation。噪声参数是模型设定，不是任何真实量子硬件的表征；有限次数扫描也不构成阈值证明。

## 复现

```powershell
cd D:\ferrite\qiskit_learning\qec_surface_code_benchmark
& ..\.venv\Scripts\python.exe -m pip install -r requirements.txt
& ..\.venv\Scripts\python.exe scripts\reproduce.py
& ..\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

输出：

- `results/surface_code_benchmark.json`：配置 hash、库版本、每个 `(distance, p)` 的 failures、逻辑错误率和标准误差；
- `results/surface_code_logical_error_rate.png`：`d=3/5/7` 的 MWPM 曲线及未解码 raw observable baseline；
- `repetition_code_reference`：三比特 repetition code 的独立教学型参考。

## 方法

```text
surface_code memory circuit → noisy detector events + logical observable
                             ↓
       detector error model → PyMatching MWPM decoder
                             ↓
              predicted observable vs sampled observable → logical failure
```

decoder 仅接收 detector events 和由 circuit 导出的 detector error model；它不接收真实错误位置。

## 作品集要点

- 分别报告 raw observable flip 与解码后 logical failure；
- 扫描距离 `d=3,5,7` 和一组固定的噪声概率；
- 保存配置 hash、Stim/PyMatching 版本、shots 与统计不确定度；
- 某个配置未观测到 logical failure 时，以有限 shots 下的 `3/N` 近似 95% 上界展示，绝不把它写成真实 `p_L=0`；
- 覆盖零噪声、repetition code 单错误和 decoder 优于 raw baseline 的自动化测试。

详细边界见 [docs/limitations.md](docs/limitations.md)，面试版说明见 [PROJECT_CARD.md](PROJECT_CARD.md)。
