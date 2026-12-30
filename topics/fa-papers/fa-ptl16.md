# 2023 Electronics｜16T PTL 全加器

[返回FA专题总览](../standard-cell-fa.md) · [返回实验室总览](../../README.md)

路线ID：`FA-PTL16` · 实验报告数：4个公开（V4–V6） · 更新：2026-12-30

## 1. 论文的研究对象与技术思路

两个6T XOR生成 H=A⊕B 和 S=H⊕CI，再用两组2T传输门实现 CO=H?CI:B；通过低管数与扩散共享降低面积/开关电容。原论文是28nm planar CMOS，Fig.9是电路、Fig.19是原版图；我们的ASAP7 FinFET结果不能直接与原工艺绝对值比较。

原文：[Low-Power Pass-Transistor Logic-Based Full Adder and 8-Bit Multiplier](https://doi.org/10.3390/electronics12153209)。本路线源于 Zhuang & Wu 1992 的16T PTL结构。

## 2. 我们做了什么、目前结果

从非标准行高到7.5T单行，再到双6T，之后固定面积做晶体管排序及DRC修复；最新V6重新布线，单元内部禁止M3及以上。10-site双6T、面积0.233280µm²，带实际tap DRC0/LVS，TT 1fF能量1.066415fJ、延时64.214ps；相对V5能量+0.82%、延时+2.88%。

实验基于公开ASAP7预测工艺的独立实现，真实GDS/RC不等于原论文工艺复现或商业签核。

## 3. 版本演进与对应实验

| 版本 | 布局/设计变化 | 内部布线约束 | 状态/结果（不是同口径PPA总排名） | EXP证据 |
|---|---|---|---|---|
| `V1` | 原始晶体管级版图（非标准行高） | 未按新约束验收 | 历史版本未公开，待发布审查 | 尚未发布 |
| `V2` | 单行7.5T（270nm） | 未按新约束验收 | 历史版本未公开，待发布审查 | 尚未发布 |
| `V3` | 双6T行（432nm），2Fin | 未按新约束验收 | 历史版本未公开，待发布审查 | 尚未发布 |
| `V4` | 双6T，固定10-site；晶体管排列/过孔布线搜索 | 未按M1/M2约束验收 | 7几何+2tap DRC；同口径线C降低6.47%；RC测量另归EXP007 | [EXP006](../../experiments/EXP006-fa16-double-height/README.md) · [EXP007](../../experiments/EXP007-fa-rc-post/README.md) |
| `V5` | 双6T 10-site 固定晶体管与面积，局部DRC修复 | 使用M2–M5；不满足低层金属约束 | 内部几何DRC0；实体tap DRC0/LVS；1.05775fJ/62.42ps | [EXP008](../../experiments/EXP008-fa-drc/README.md) |
| `V6` | 严格低层金属（LIG/LISD + M1/M2），允许重新排列、比较行高/site | 禁止M3及以上 | 双6T 10-site，实体tap DRC0/body-LVS，1.06642fJ/64.21ps；6组全幅，正式pin access待验 | [EXP021](../../experiments/EXP021-PTL16-M1M2/README.md) |

V编号在本论文/路线内独立，EXP是永久证据包编号。多个V可共用一个EXP；版本和实验数不能相加。失败/未验收与待做明确区分。

## 4. 实验报告入口（4个公开）

- [EXP006-fa16-double-height](../../experiments/EXP006-fa16-double-height/README.md): 详细流程、实际图件及数据见该报告。
- [EXP007-fa-rc-post](../../experiments/EXP007-fa-rc-post/README.md): 详细流程、实际图件及数据见该报告。
- [EXP008-fa-drc](../../experiments/EXP008-fa-drc/README.md): 详细流程、实际图件及数据见该报告。
- [EXP021-PTL16-M1M2](../../experiments/EXP021-PTL16-M1M2/README.md): 详细流程、实际图件及数据见该报告。

## 5. 当前判断与下一步

保留为低功耗备选。正式pin access、邻接和Liberty未验，需与Ramesh V3统一条件比较。
