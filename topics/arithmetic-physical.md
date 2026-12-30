# 算链拓扑与物理实现｜实验汇总

[返回总体路线](../README.md) · [FA专题](standard-cell-fa.md)

- [EXP001 8×8乘法器](../experiments/EXP001-mul8/README.md)：公开数字 P&R 基线，281 Cell，实际SPEF、GDS、功能穷举通过，暂未功耗寻优。
- [EXP016 两级压缩树](../experiments/EXP016-fa-cascade/README.md)：2/8FA基于实际单Cell PEX的级联SPICE；8FA新16T能量4.527fJ、延时99.77ps；交替极性24T 7.432fJ、77.17ps；正相组合参考8.300fJ、71.02ps。级间互连理想，非完整物理PPA。
- 下一步固定同一门级网表，实际布局布线，对比自由放置和基于算链结构的相对位置约束，提取完整互连 RC 后进行等功能、同激励功耗分析。

