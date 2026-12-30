# 算链拓扑与物理实现｜实验汇总

[返回总体路线](../README.md) · [FA专题](standard-cell-fa.md)

- [EXP001 8×8乘法器](../experiments/EXP001-mul8/README.md)：公开数字 P&R 基线，281 Cell，实际SPEF、GDS、功能穷举通过，暂未功耗寻优。
- [EXP016 两级压缩树](../experiments/EXP016-fa-cascade/README.md)：2/8FA基于实际单Cell PEX的级联SPICE；8FA新16T能量4.527fJ、延时99.77ps；交替极性24T 7.432fJ、77.17ps；正相组合参考8.300fJ、71.02ps。级间互连理想，非完整物理PPA。
- [EXP018 2/8FA完整物理网络](../experiments/EXP018-fa-tree-physical/README.md)：两拓扑真实GDS与全顶层RC、DRC0、body-LVS匹配。2FA R16 1.520fJ/104.65ps，I24 2.189fJ/79.23ps；8FA R16 4.974fJ/115.27ps，I24 8.160fJ/97.46ps。8FA能量−39.04%、延时+18.28%、实际bbox较大；固定放置宽松通道而非自动APR，未寻优面积。仅为本次激励与预测工艺数据。
- 下一步固定同一门级网表，实际布局布线，对比自由放置和基于算链结构的相对位置约束，提取完整互连 RC 后进行等功能、同激励功耗分析。

