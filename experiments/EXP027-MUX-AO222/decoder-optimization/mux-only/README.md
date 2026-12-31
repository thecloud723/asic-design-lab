# EXP027：独立 MUX4 与 AO222 的选择逻辑功耗

2026-12-31 · [逐 cell 译码归因](../power-audit/README.md)

**边界纠正：** 原始 EXP027 RTL 实际未在 MUX2 后打拍，和最初业务结构要求不一致。以下第1节只描述已实现 RTL，不作为目标结构的完整收益结论。第2节独立末级是结构对照，仍需重新构建 MUX2 后打拍的完整 RTL 才能完成目标对比。

## 1. 既有完整网表的真实逻辑锥

原 MUX4 前一级 MUX2 与末级 MUX4 经 Yosys/ABC 优化融合，不能从现有网表分离出纯 MUX4 的每个门。以下功耗排除 FF、CTS、输出 QN 后 INV，保留整个选择组合逻辑。

| SDF µW | V0 MUX | V4 AO | V10 AO |
|---|---:|---:|---:|
| 每 bit 选择逻辑 | 9.86940 | 5.58975 | 4.90913 |
| 共享译码 | 7.54339 | 5.74264 | 7.48160 |
| 独立系数选择 | 已融合 | 0.08895 | 0.08793 |
| 合计 | 17.41280 | 11.42134 | 12.47866 |

V0 每 bit 五个门（OR2x2、OAI221xp5 ×2、NOR2xp33、OA22x2），8 bit 共40门；x 共享译码为 2 INVx1 + 4 NAND2xp33。V0 功耗在 V4 仿真同一 VCD 的原始 DUT scope 上重新读取得到，复现既有全组合 23.94056 µW，包括输出 INV 6.52776 µW。V4 选择完整逻辑相对 V0 −34.41%，不代表全设计功耗。

## 2. 新建真正独立的末级选择电路

两套实际 ASAP7 TT 布线设计，均为直接输入选择电路、输出 8 FF 提供负载。无输入 FF、无前级系数 MUX、AO222 的 xp 理想逻辑值外部产生，不计 xp 产生及驱动功耗。两个设计同 die、core、pin placement、500ps、20ps输入 slew、3.898fF 输出负载，同 seed、系数每512拍变化、x每拍更新，数据与原始试验的 d0/d1/d2/d3 或 AO 的 d0/d1/d2 公式一致。

- MUX4：每 bit 为 1 NAND2xp33、3 NAND3xp33、1 NAND4xp25，另共享 2 INVx1 + 1 NOR2xp33。没有库内完整 MUX4 cell，按逻辑综合。
- AO：8 个 AO222x2，xp 输入来自测试平台，不包含译码器。两者实际输入线负载不同，外部驱动能量没有进入本实验。
- 两者零延时及 SDF 均 2048/2048 穷举 PASS、16384/16384 长激励 PASS。详细布线 DRC 报告 0，最大 setup WNS +163.42ps (MUX)、+241.78ps (AO)，min +112.99/+112.29ps。实际 SDF 沿用库与 extracted RC 的 typ 传播，1fs。
- 该独立实验外部 xp 三线同时逻辑更新，不重现 V4/V10 译码不平衡的入射毛刺，仅用于区分结构功耗；不应将外部输入的功耗假设为零来预测完整方案。

| 指标 | MUX4 | AO222 |
|---|---:|---:|
| 每 bit 选择 cell 数 | 5 | 1 |
| 共享译码 cell 数 | 3 | 0 |
| bit 选择逻辑 SDF internal µW | 2.75403 | 3.77806 |
| bit 选择逻辑 SDF switching µW | 2.95790 | 1.01302 |
| bit 选择逻辑 SDF leakage µW | 0.00207 | 0.00170 |
| bit 选择逻辑 SDF total µW | **5.71400** | **4.79278** |
| 共享译码 SDF total µW | 3.14825 | 外部提供 |
| 独立选择 SDF total µW | 8.86225 | 4.79278 |
| bit 选择逻辑 zero µW | 4.68261 | 4.79236 |
| 共享译码 zero µW | 3.14803 | 外部提供 |
| 独立选择 zero µW | 7.83064 | 4.79236 |

SDF 下仅逐 bit 的逻辑，AO222 比 MUX4 低 16.1%，尽管零延时下 AO222 反而高约 2.3%。此结果表明门级映射及延时影响具有实际意义。若包括 MUX4 内部共享译码而不计 AO222 外部 xp 译码，差值是 45.9%，不是完整电路净收益。

## 3. 数据与复现

- [每实例功耗、cell及 pin 连接](results/instances.csv)、[分组数据](results/groups.csv)；均含零延时/SDF。
- [实际物理归档、仿真和逐实例工具报告](results/physical-and-raw-reports.tar.gz)（ODB、DEF、SPEF、SDF、routed.v、SDF coverage、报告），源代码 [MUX4](src/isolated_mux4.v)、[AO222](src/isolated_ao222.v)、[TB](src/tb_isolated.sv)。
- [复现脚本](scripts/reproduce.sh)，从 EXP027 根目录执行。各步骤实际跑通；整理后的一键脚本尚未从空环境再次执行。功耗为 OpenSTA Liberty/SPEF/VCD 估计，不是晶体管级能量积分。
