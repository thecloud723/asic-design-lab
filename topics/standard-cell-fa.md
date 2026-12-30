# FA 低功耗标准单元｜论文和实验汇总

[返回总体路线](../README.md)

目的：在公开预测工艺下筛选可用于压缩树的低功耗FA，比较真实版图、DRC/LVS、摆幅、输出沿和同激励RC。论文公开可读性和独立复现状态分别记录。

| 技术路线 | 来源 | 公开实验 |
|---|---|---|
| 旧16T PTL | [Electronics 2023](https://doi.org/10.3390/electronics12153209) | [EXP006双行](../experiments/EXP006-fa16-double-height/README.md)、[EXP007 RC](../experiments/EXP007-fa-rc-post/README.md)、[EXP008 DRC0](../experiments/EXP008-fa-drc/README.md) |
| 新16T Ramesh | [2026 7nm 16T](https://doi.org/10.1088/2631-8695/ae724e) | [EXP009](../experiments/EXP009-Ramesh16T-DRC0/README.md)：独立实际版图、原库参考与 PEX |
| 级联与互补极性 | 同上两种FA及公开ASAP7原库 | [EXP016](../experiments/EXP016-fa-cascade/README.md)：2/8FA 真实单元RC级联；[EXP018](../experiments/EXP018-fa-tree-physical/README.md)：实际顶层布线与全RC，8FA能量−39.04%，延时+18.28%，无面积优势 |
| 26T 连续扩散 | [iCAST2025](https://doi.org/10.1109/ICAST68191.2025.11300211) | [EXP010](../experiments/EXP010-iCAST26T/README.md)：9T实体Tap DRC0、RC实测 |
| 21T传输门 | [FTGHFA2025](https://journals.nirmauni.ac.in/index.php/technology/article/view/205) | [EXP011](../experiments/EXP011-FTGHFA21T/README.md)：实际双行、RC实测，DRC未清 |
| 多行布局方法 | [ISEDA2025](https://yibolin.com/publications/papers/CELL_ISEDA2025_Guo.pdf) | [EXP012](../experiments/EXP012-ISEDA25-multirow/README.md)：独立多行算法、局部重布及RC |
| 极少管数12T | [ISSCC2022 DIMC](https://doi.org/10.1109/ISSCC42614.2022.9731659) | [EXP013](../experiments/EXP013-ISSCC12T/README.md)：真实GDS、Tap DRC0；严格摆幅失败 |
| 12T的14T恢复（普通A/B输入，SN/CO） | [公开专利Fig.6](https://patents.google.com/patent/US20230266943A1/en) 的独立恢复方案 | [EXP017](../experiments/EXP017-fa14-restored/README.md)：真实GDS、实体Tap DRC0、112/112严格摆幅；延时劣于16T |
| GDI 10T/16T | [2026论文](https://doi.org/10.1080/21681724.2026.2731905) | 摘要线索，缺详细原理图，尚未复现 |
| TGDI FA | [2026论文](https://doi.org/10.1016/j.vlsi.2025.102594) | 摘要线索，缺Fig.1、3，尚未复现 |

统一主对照组（TT、1fF、真实相同输入驱动，56有向转换、300ps）：

| 实现 | 面积µm² | 能量fJ/转换 | 延时ps | 输出沿ps |
|---|---:|---:|---:|---:|
| 原库7.5T单24T，反相，3Fin | .20412 | 1.16867 | 50.99 | 36.29 |
| 原库7.5T 24T+2INV，正相，3Fin | .29160 | 1.29918 | 45.66 | 13.28 |
| 旧16T修复，正相，2Fin双6T | .23328 | 1.05775 | 62.42 | 57.74 |
| 新16T修复，正相，2Fin双6T | .23328 | .97668 | 58.30 | 54.39 |

新16T能量方向有优势，但输出极性、Fin和布局不同，必须通过等功能完整算链验证。前级驱动提供能量，不能只统计Cell VDD。EXP018已引入真实树级布线与完整RC；后续需在匹配驱动与时序目标下开展面积、负载和物理寻优。  


其它路线的后仿摘要（详细激励和Fin见各报告；不直接混入上面统一主表）：

| 实现 | 面积µm² | 能量fJ/转换 | 延时ps | 限制 |
|---|---:|---:|---:|---|
| iCAST26T 9T（独立cell面积；Tap fixture后仿） | .314928 | 1.18630 | 59.66 | 56转换，实体Tap DRC0 |
| FTGHFA21T 双6T | .303264 | 1.26374 | 50.33 | 仍有DRC |
| ISEDA多行10-site | .23328 | 1.08910 | 65.65 | 局部修正，仍有DRC |
| DIMC12T 7.5T（独立cell面积；Tap fixture后仿） | .20412 | .88983 | 153.90 | 59/112严格摆幅失败，非等价FA |
| DIMC12T派生14T（独立cell面积；Tap fixture后仿） | .24786 | 1.00169 | 138.28 | 112/112严格摆幅通过，混合SN/CO极性；非等价FA |
