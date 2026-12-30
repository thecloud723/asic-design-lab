# 2022 ISSCC DIMC｜12T 低管数 FA 与恢复支路

[返回FA专题总览](../standard-cell-fa.md) · [返回实验室总览](../../README.md)

路线ID：`FA-DIMC` · 实验报告数：2个公开（V1–V2） · 更新：2026-12-30

## 1. 论文的研究对象与技术思路

在数字存算阵列中以12T传输管实现低功耗算术。原电路含4T反相器、2T XNOR选择、2T Sum pass MOS、4T Carry传输门，使用互补极性级联；单管传输阈值压降使Sum弱高/弱低。

[ISSCC 2022 DIMC](https://doi.org/10.1109/ISSCC42614.2022.9731659) · [公开论文 Fig.16.1.3版图示意](https://par.nsf.gov/servlets/purl/10342205#page=2) · [同作者专利 Fig.6–8](https://patents.google.com/patent/US20230266943A1/en) · [JSSC 2024 Fig.6扩展论文](https://doi.org/10.1109/JSSC.2023.3313519)。原始28nm工艺与ASAP7不同。

## 2. 我们做了什么、目前结果

V1原12T 14-site 7.5T带tap DRC0/LVS，但真实RC有59/112严格摆幅失败。V2增加恢复形成14T、17-site，输出SN/CO混合极性，全部严格摆幅样本通过；TT1fF 1.00169fJ/138.28ps，远慢于新16T。

实验基于公开ASAP7预测工艺的独立实现，真实GDS/RC不等于原论文工艺复现或商业签核。

## 3. 版本演进与对应实验

| 版本 | 布局/设计变化 | 内部布线约束 | 状态/结果（不是同口径PPA总排名） | EXP证据 |
|---|---|---|---|---|
| `V1` | 原12T，7.5T、14-site、2Fin | 未按M1/M2约束验收 | 实体tap DRC0/LVS；59/112严格摆幅失败；不能替代全摆幅FA | [EXP013](../../experiments/EXP013-ISSCC12T/README.md) |
| `V2` | 14T恢复型，7.5T、17-site、2Fin，SN/CO混合极性 | 未按M1/M2约束验收 | 实体tap DRC0/LVS；五组严格全幅通过；1.00169fJ/138.28ps，暂不优先 | [EXP017](../../experiments/EXP017-fa14-restored/README.md) |
| `V3` | 低层金属与弱节点拓扑联合改进 | 禁止M3及以上 | 实际限层与弱节点探索，仍未验收 | 尚未发布 |

V编号在本论文/路线内独立，EXP是永久证据包编号。多个V可共用一个EXP；版本和实验数不能相加。失败/未验收与待做明确区分。

## 4. 实验报告入口（2个公开）

- [EXP013-ISSCC12T](../../experiments/EXP013-ISSCC12T/README.md): 详细流程、实际图件及数据见该报告。
- [EXP017-fa14-restored](../../experiments/EXP017-fa14-restored/README.md): 详细流程、实际图件及数据见该报告。

## 5. 当前判断与下一步

保留作极低管数与极性级联研究；不可把弱摆幅的低能量视为等功能收益。目前不优先引入主算链。
