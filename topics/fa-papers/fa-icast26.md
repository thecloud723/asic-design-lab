# 2025 iCAST｜26T 连续扩散全加器

[返回FA专题总览](../standard-cell-fa.md) · [返回实验室总览](../../README.md)

路线ID：`FA-ICAST26` · 实验报告数：2个公开（V1a/b、V2a/b、V3） · 更新：2026-12-30

## 1. 论文的研究对象与技术思路

作者采用连续OD、对称静态CMOS及并联驱动恢复，减少扩散断点并改善输出沿。26T为文献名义计数，物理并联/短接器件计数另见报告。原TSMC 16nm 1P9M实验对28T基线面积约低22%、功耗低约8%、carry延时约慢10%；不可直接迁移到ASAP7。

原文：[A Low-Power Full Adder Design with Compact Layout](https://doi.org/10.1109/ICAST68191.2025.11300211)；[同作者学位论文 Fig.4.2/4.3/5.3（原理图及版图）](https://ir.lib.cyut.edu.tw/bitstream/310901800/45592/1/114CYUT0652005-002.pdf)。IEEE全文未取得，学位论文提供可核对的电路。

## 2. 我们做了什么、目前结果

早期18-site 7.5T/9T两路实验，9T在V2a清零带tap DRC。V3限层M1/M2，9T 30-site、面积0.524880µm²，带tap DRC0/LVS，TT 1fF 1.219798fJ/61.565ps；面积较18-site增加66.7%。输出沿比16T明显更快。

实验基于公开ASAP7预测工艺的独立实现，真实GDS/RC不等于原论文工艺复现或商业签核。

## 3. 版本演进与对应实验

| 版本 | 布局/设计变化 | 内部布线约束 | 状态/结果（不是同口径PPA总排名） | EXP证据 |
|---|---|---|---|---|
| `V1a/V1b` | 7.5T/9T两个行高的连续OD候选 | 未按M1/M2约束验收 | 18-site；真实GDS/LVS与RC，基线分别仍有DRC | [EXP010](../../experiments/EXP010-iCAST26T/README.md) |
| `V2a` | 9T 18-site固定面积修复 | 未按M1/M2约束验收 | 实体tap DRC0/body-LVS，1.18630fJ/59.66ps，输出沿较快 | [EXP010](../../experiments/EXP010-iCAST26T/README.md) |
| `V2b` | 7.5T 18-site局部DRC修复（并行分支） | 未按M1/M2约束验收 | DRC10→4（含2tap），独立LVS；实体tap LVS未过 | [EXP010](../../experiments/EXP010-iCAST26T/README.md) |
| `V3` | 低层金属行高与驱动优化 | 禁止M3及以上 | 9T 30-site tap DRC0/body-LVS，1.21980fJ/61.57ps，面积+66.7%；6组通过 | [EXP022](../../experiments/EXP022-iCAST26T-M1M2/README.md) |

V编号在本论文/路线内独立，EXP是永久证据包编号。多个V可共用一个EXP；版本和实验数不能相加。失败/未验收与待做明确区分。

## 4. 实验报告入口（2个公开）

- [EXP010-iCAST26T](../../experiments/EXP010-iCAST26T/README.md): 详细流程、实际图件及数据见该报告。
- [EXP022-iCAST26T-M1M2](../../experiments/EXP022-iCAST26T-M1M2/README.md): 详细流程、实际图件及数据见该报告。

## 5. 当前判断与下一步

作为强输出驱动备选，不是当前低能耗首选；7.5T分支与正式库接入未完成。26T测试序列不同，不直接混入16T排名。
