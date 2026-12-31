# 算术电路结构与映射优化（二级专题）

目标：针对算链低功耗电路变换，在相同算术功能、流水边界、激励、时序与库约束下，分离稳态翻转、实际映射、门级延时/毛刺及功耗结果。与 FA Cell 设计、压缩树物理布局分开记录。

| 技术路线 | 实验 | 目前结论 | 下一步 |
|---|---|---|---|
| MUX4 → one-hot/zero-hot AO222 | [EXP027](../experiments/EXP027-MUX-AO222/README.md) | 16,384 拍零失配，系数每512拍更新；[P&R/SDF](../experiments/EXP027-MUX-AO222/pnr/README.md) 后 V1/V2 组合功耗−1.98%/−22.81%，总功耗+2.25%/+0.60% | 从真实毛刺定位到无竞争编码探索 |

## 版本

- V1：原始 MUX2+MUX4 与行为级 AO222 自由映射；相同输入输出寄存器，稳态输出 toggle 完全相同。
- V2：显式 8bit AO222x2 cell；其余逻辑仍由 ABC 映射。实际保留 8 个 AO222，零延时 gate 仿真和 OpenSTA VCD 功耗完成。
- V3（完成）：三个版图 CTS/布线/RC/SDF 延时模型仿真及 VCD 功耗。SDF 后原版/V1/V2 组合输出分别45,492/63,408/57,392位跳变。显式版 xp 瞬间 zero-hot，已定位 bit4 60.88ps 低脉冲。后续探索编码无竞争或保持选择有效的实现，并验证功耗时序。

[返回总台账](../README.md)

- [EXP027 V3–V17 译码寻优](../experiments/EXP027-MUX-AO222/decoder-optimization/README.md)：15个新版本、TT/FF/SS验证，V17 预译码重定时。
