# 算链拓扑与物理实现｜实验汇总

[返回总体路线](../README.md) · [FA专题](standard-cell-fa.md)

## TREE-CSA｜压缩树相对布局版本树

| 版本 | 结构和设计变化 | 物理验证边界 | 当前结果及下一步 | EXP证据 |
|---|---|---|---|---|
| `V1` | 2/8FA Cell-PEX级联，级间理想线 | 真实单Cell RC + 理想跨Cell线 | 8FA R16 4.527fJ/99.77ps；I24 7.432fJ/77.17ps | [EXP016](../experiments/EXP016-fa-cascade/README.md) |
| `V2` | 2FA固定坐标、真实金属/Via布线 | 完整两颗FA真实GDS/全网PEX | 顶层DRC0/body-LVS；R16 1.520fJ/104.65ps，I24 2.188fJ/79.23ps | [EXP018](../experiments/EXP018-fa-tree-physical/README.md) |
| `V3` | 8FA固定坐标、真实金属/Via布线 | 完整八颗FA真实GDS/全网PEX | 顶层DRC0/body-LVS；能量−39.04%、延时+18.28%，宽松布局无面积优势 | [EXP018](../experiments/EXP018-fa-tree-physical/README.md) |
| `V4` | 固定等功能网表，搜索每颗FA的相对位置/朝向/排列/间距 | Cell内部限定低层金属，Cell之间允许M3+；与自由布局公平对比 | 待做：记录实例坐标、网间距、分层线长、真实RC、占位及pin access | — |
| `V5` | 同面积/目标时序/负载下PPA寻优，拓展压缩树/乘加网络 | 同一功能、同激励，同等布局容积/时序约束，实际后仿 | 待做；研究延时与输出沿代价、插入buffer后的能量 | — |

**版本验收**：每个候选必须固定或显式记录网表及Cell版本、实例ID与site/row坐标、朝向、间距、布局边界、金属层预算、端口/真实互连、独立DRC/LVS、SPEF/PEX、同波形/同负载能量、WNS/延时、slew与毛刺。区分单元内部金属与单元间走线。V4/V5必须比较同功能、同目标、相同布局条件的基线，不能把V2/V3宽松固定通道的面积当作最终收益。

- [EXP001 8×8乘法器](../experiments/EXP001-mul8/README.md)：公开数字 P&R 基线，281 Cell，实际SPEF、GDS、功能穷举通过，暂未功耗寻优。
- [EXP016 两级压缩树](../experiments/EXP016-fa-cascade/README.md)：2/8FA基于实际单Cell PEX的级联SPICE；8FA新16T能量4.527fJ、延时99.77ps；交替极性24T 7.432fJ、77.17ps；正相组合参考8.300fJ、71.02ps。级间互连理想，非完整物理PPA。
- [EXP018 2/8FA完整物理网络](../experiments/EXP018-fa-tree-physical/README.md)：两拓扑真实GDS与全顶层RC、DRC0、body-LVS匹配。2FA R16 1.520fJ/104.65ps，I24 2.189fJ/79.23ps；8FA R16 4.974fJ/115.27ps，I24 8.160fJ/97.46ps。8FA能量−39.04%、延时+18.28%、实际bbox较大；固定放置宽松通道而非自动APR，未寻优面积。仅为本次激励与预测工艺数据。
- 下一步固定同一门级网表，实际布局布线，对比自由放置和基于算链结构的相对位置约束，提取完整互连 RC 后进行等功能、同激励功耗分析。

