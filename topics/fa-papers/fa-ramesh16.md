# 2026 Ramesh｜7nm 16T 全加器

[返回FA专题总览](../standard-cell-fa.md) · [返回实验室总览](../../README.md)

路线ID：`FA-RAMESH16` · 实验报告数：2个公开（V1–V3） · 更新：2026-12-30

## 1. 论文的研究对象与技术思路

原图采用8T并行 XOR/XNOR、4T Sum、4T Carry，避免串行反相，目标是在低管数下改善速度和能耗。输出为正相 S/CO。

原文：[Ramesh 2026](https://doi.org/10.1088/2631-8695/ae724e)；[原始 Fig.2](https://www.researchgate.net/figure/Architectural-view-showing-a-suggested-HFA_fig2_405179133)。原电路图已取得，未找到作者原版图；本仓为独立ASAP7实现。

## 2. 我们做了什么、目前结果

V1/V2是10-site双6T初版及固定面积DRC修复，V3严格仅用M1/M2并重新排列，9/10/12-site 三种 FA 均在右侧放置 Tap Cell（阱接触单元）后通过 DRC（0项违例）、LVS 和 RC 提取。一个 site 宽54nm，9-site 的 FA 本体为486×432nm，面积0.209952µm²，TT 1fF总能量0.963246fJ、最差延时57.130ps，较V2面积−10%、能量−1.38%、延时−2.01%。

实验基于公开ASAP7预测工艺的独立实现，真实GDS/RC不等于原论文工艺复现或商业签核。

## 3. 版本演进与对应实验

| 版本 | 布局/设计变化 | 内部布线约束 | 状态/结果（不是同口径PPA总排名） | EXP证据 |
|---|---|---|---|---|
| `V1` | 双6T、10-site、2Fin初始布局 | 未按M1/M2约束验收 | 初选10项DRC（8项几何+2项阱接触），实际RC 0.98547fJ/59.43ps | [EXP009](../../experiments/EXP009-Ramesh16T-DRC0/README.md) |
| `V2` | 双6T、10-site、固定底层，M2以上局部修复 | 已使用M4/M5；不满足低层金属约束 | 内部几何DRC0；相邻放置 Tap Cell 后 DRC0/LVS；0.97668fJ/58.30ps | [EXP009](../../experiments/EXP009-Ramesh16T-DRC0/README.md) |
| `V3` | 严格禁止M3及以上；重新排列晶体管、扩散共享、低层路由 | LIG/LISD + M1/M2 | 双6T 9/10/12-site 均在相邻放置 Tap Cell 后 DRC0/LVS/RC；9-site .209952µm²、.963246fJ/57.13ps；5组全幅 | [EXP020](../../experiments/EXP020-Ramesh16T-M1M2/README.md) |
| `V4` | V3基础上比较单行/双行、site和驱动 | 同V3硬约束 | 待做：相同功能/Fin/负载下寻优，验收pin access及RC | — |

V编号在本论文/路线内独立，EXP是永久证据包编号。多个V可共用一个EXP；版本和实验数不能相加。失败/未验收与待做明确区分。

## 4. 实验报告入口（2个公开）

- [EXP009-Ramesh16T-DRC0](../../experiments/EXP009-Ramesh16T-DRC0/README.md): 详细流程、实际图件及数据见该报告。
- [EXP020-Ramesh16T-M1M2](../../experiments/EXP020-Ramesh16T-M1M2/README.md): 详细流程、实际图件及数据见该报告。

## 5. 当前判断与下一步

当前优先候选。V4继续比较单行/双行和驱动、实际轨道相位pin access、邻接、Liberty；此后在压缩树上用完整互连RC验证，不以单Cell结果代替整树PPA。
