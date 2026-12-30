# FA 低功耗标准单元｜论文和实验汇总

[返回总体路线](../README.md)

目的：在公开预测工艺下筛选可用于压缩树的低功耗FA，比较真实版图、DRC/LVS、摆幅、输出沿和同激励RC。论文公开可读性和独立复现状态分别记录。

| 技术路线 | 来源 | 公开实验 |
|---|---|---|
| 旧16T PTL | [Electronics 2023](https://doi.org/10.3390/electronics12153209) | [EXP006双行](../experiments/EXP006-fa16-double-height/README.md)、[EXP007 RC](../experiments/EXP007-fa-rc-post/README.md)、[EXP008 DRC0](../experiments/EXP008-fa-drc/README.md) |
| 新16T Ramesh | [2026 7nm 16T](https://doi.org/10.1088/2631-8695/ae724e) | [EXP009](../experiments/EXP009-Ramesh16T-DRC0/README.md)：独立实际版图、原库参考与 PEX |
| 级联与互补极性 | 同上两种FA及公开ASAP7原库 | [EXP016](../experiments/EXP016-fa-cascade/README.md)：2/8FA 真实单元RC级联；[EXP018](../experiments/EXP018-fa-tree-physical/README.md)：实际顶层布线与全RC，8FA能量−39.04%，延时+18.28%，当前宽松固定布局无面积优势 |
| 26T 连续扩散 | [iCAST2025](https://doi.org/10.1109/ICAST68191.2025.11300211) | [EXP010](../experiments/EXP010-iCAST26T/README.md)：9T实体Tap DRC0、RC实测 |
| 21T传输门 | [FTGHFA2025](https://journals.nirmauni.ac.in/index.php/technology/article/view/205) | [EXP011](../experiments/EXP011-FTGHFA21T/README.md)：实际双行、RC实测，DRC未清 |
| 多行布局方法 | [ISEDA2025](https://yibolin.com/publications/papers/CELL_ISEDA2025_Guo.pdf) | [EXP012](../experiments/EXP012-ISEDA25-multirow/README.md)：独立多行算法、局部重布及RC |
| 极少管数12T | [ISSCC2022 DIMC](https://doi.org/10.1109/ISSCC42614.2022.9731659) | [EXP013](../experiments/EXP013-ISSCC12T/README.md)：真实GDS、Tap DRC0；严格摆幅失败 |
| 12T的14T恢复（普通A/B输入，SN/CO） | [公开专利Fig.6](https://patents.google.com/patent/US20230266943A1/en) 的独立恢复方案 | [EXP017](../experiments/EXP017-fa14-restored/README.md)：真实GDS、实体Tap DRC0、112/112严格摆幅；延时劣于16T |
| GDI 10T/16T | [2026论文](https://doi.org/10.1080/21681724.2026.2731905) | 摘要线索，缺详细原理图，尚未复现 |
| TGDI FA | [2026论文](https://doi.org/10.1016/j.vlsi.2025.102594) | 摘要线索，缺Fig.1、3，尚未复现 |

## 按论文/技术路线管理 V 版本

**公开范围**：8篇核心文献中5篇FA电路与1篇多行布局方法已有公开实验，2篇缺原始电路图；14T是12T的派生版本，不另计论文。历史未发布版本仅标状态，不复制未审核资料。本轮六路低层金属实际实验中4路通过开放DRC/LVS/RC并公开，另外2路未验收暂不发布。

### FA-PTL16｜2023 PTL 16T FA

[论文来源](https://doi.org/10.3390/electronics12153209)

| 版本 | 布局/设计变化 | 内部布线约束 | 状态/结果（不是同口径PPA总排名） | EXP证据 |
|---|---|---|---|---|
| `V1` | 原始晶体管级版图（非标准行高） | 未按新约束验收 | 历史版本未公开，待发布审查 | 尚未发布 |
| `V2` | 单行7.5T（270nm） | 未按新约束验收 | 历史版本未公开，待发布审查 | 尚未发布 |
| `V3` | 双6T行（432nm），2Fin | 未按新约束验收 | 历史版本未公开，待发布审查 | 尚未发布 |
| `V4` | 双6T，固定10-site；晶体管排列/过孔布线搜索 | 未按M1/M2约束验收 | 7几何+2tap DRC；同口径线C降低6.47%；RC测量另归EXP007 | [EXP006](../experiments/EXP006-fa16-double-height/README.md) · [EXP007](../experiments/EXP007-fa-rc-post/README.md) |
| `V5` | 双6T 10-site 固定晶体管与面积，局部DRC修复 | 使用M2–M5；不满足低层金属约束 | 内部几何DRC0；实体tap DRC0/LVS；1.05775fJ/62.42ps | [EXP008](../experiments/EXP008-fa-drc/README.md) |
| `V6` | 严格低层金属（LIG/LISD + M1/M2），允许重新排列、比较行高/site | 禁止M3及以上 | 双6T 10-site，实体tap DRC0/body-LVS，1.06642fJ/64.21ps；6组全幅，正式pin access待验 | [EXP021](../experiments/EXP021-PTL16-M1M2/README.md) |

### FA-RAMESH16｜2026 Ramesh 16T FA

[论文来源](https://doi.org/10.1088/2631-8695/ae724e)

| 版本 | 布局/设计变化 | 内部布线约束 | 状态/结果（不是同口径PPA总排名） | EXP证据 |
|---|---|---|---|---|
| `V1` | 双6T、10-site、2Fin初始布局 | 未按M1/M2约束验收 | 初选10项DRC（8几何+2tap），实际RC 0.98547fJ/59.43ps | [EXP009](../experiments/EXP009-Ramesh16T-DRC0/README.md) |
| `V2` | 双6T、10-site、固定底层，M2以上局部修复 | 已使用M4/M5；不满足低层金属约束 | 内部几何DRC0；实体tap DRC0/LVS；0.97668fJ/58.30ps | [EXP009](../experiments/EXP009-Ramesh16T-DRC0/README.md) |
| `V3` | 严格禁止M3及以上；重新排列晶体管、扩散共享、低层路由 | LIG/LISD + M1/M2 | 双6T 9/10/12-site均tap DRC0/LVS/RC；9-site .209952µm²、.963246fJ/57.13ps；5组全幅 | [EXP020](../experiments/EXP020-Ramesh16T-M1M2/README.md) |
| `V4` | V3基础上比较单行/双行、site和驱动 | 同V3硬约束 | 待做：相同功能/Fin/负载下寻优，验收pin access及RC | — |

### FA-ICAST26｜2025 iCAST 26T FA

[论文来源](https://doi.org/10.1109/ICAST68191.2025.11300211)

| 版本 | 布局/设计变化 | 内部布线约束 | 状态/结果（不是同口径PPA总排名） | EXP证据 |
|---|---|---|---|---|
| `V1a/V1b` | 7.5T/9T两个行高的连续OD候选 | 未按M1/M2约束验收 | 18-site；真实GDS/LVS与RC，基线分别仍有DRC | [EXP010](../experiments/EXP010-iCAST26T/README.md) |
| `V2a` | 9T 18-site固定面积修复 | 未按M1/M2约束验收 | 实体tap DRC0/body-LVS，1.18630fJ/59.66ps，输出沿较快 | [EXP010](../experiments/EXP010-iCAST26T/README.md) |
| `V2b` | 7.5T 18-site局部DRC修复（并行分支） | 未按M1/M2约束验收 | DRC10→4（含2tap），独立LVS；实体tap LVS未过 | [EXP010](../experiments/EXP010-iCAST26T/README.md) |
| `V3` | 低层金属行高与驱动优化 | 禁止M3及以上 | 9T 30-site tap DRC0/body-LVS，1.21980fJ/61.57ps，面积+66.7%；6组通过 | [EXP022](../experiments/EXP022-iCAST26T-M1M2/README.md) |

### FA-FTGHFA21｜2025 FTGHFA 21T FA

[论文来源](https://journals.nirmauni.ac.in/index.php/technology/article/view/205)

| 版本 | 布局/设计变化 | 内部布线约束 | 状态/结果（不是同口径PPA总排名） | EXP证据 |
|---|---|---|---|---|
| `V1` | 双6T、13-site真实布局及RC；交替极性另有16bit前仿 | 未按M1/M2约束验收 | 7 DRC实测1.26374fJ/50.33ps；最佳物理候选仍4几何+2tap | [EXP011](../experiments/EXP011-FTGHFA21T/README.md) |
| `V2` | 固定面积局部DRC修复 | 未按新约束验收 | 修复探索尚未达到验收，暂不公开数据 | 尚未发布 |
| `V3` | 低层金属重排、布线与级联尝试 | 禁止M3及以上 | 实际限层探索，仍未验收 | 尚未发布 |

### LAY-ISEDA25｜2025 ISEDA 多行布局方法（不是新FA拓扑）

[论文来源](https://yibolin.com/publications/papers/CELL_ISEDA2025_Guo.pdf)

| 版本 | 布局/设计变化 | 内部布线约束 | 状态/结果（不是同口径PPA总排名） | EXP证据 |
|---|---|---|---|---|
| `V1` | 行划分、Euler/共栅及HPWL代理枚举 | 未按M1/M2约束验收 | 独立方法实现，非原工业软件/库复跑 | [EXP012](../experiments/EXP012-ISEDA25-multirow/README.md) |
| `V2a/V2b` | 9-site/10-site实际多行GDS候选 | 未按M1/M2约束验收 | 面积优先9-site仍21 DRC；10-site初始15 DRC | [EXP012](../experiments/EXP012-ISEDA25-multirow/README.md) |
| `V3` | 10-site固定底层局部重布 | 未按M1/M2约束验收 | DRC15→9，RC 1.08910fJ/65.65ps；不及新16T | [EXP012](../experiments/EXP012-ISEDA25-multirow/README.md) |
| `V4` | 在低层金属硬约束下验证分行、排列与布局方法 | 禁止M3及以上 | 双6T 16-site tap DRC0/body-LVS，1.05167fJ/63.18ps；面积+60%、CO pin access几何预筛待解决 | [EXP024](../experiments/EXP024-ISEDA25-M1M2/README.md) |

### FA-DIMC｜2022 ISSCC DIMC 12T FA 及14T恢复分支

[论文来源](https://doi.org/10.1109/ISSCC42614.2022.9731659)

| 版本 | 布局/设计变化 | 内部布线约束 | 状态/结果（不是同口径PPA总排名） | EXP证据 |
|---|---|---|---|---|
| `V1` | 原12T，7.5T、14-site、2Fin | 未按M1/M2约束验收 | 实体tap DRC0/LVS；59/112严格摆幅失败；不能替代全摆幅FA | [EXP013](../experiments/EXP013-ISSCC12T/README.md) |
| `V2` | 14T恢复型，7.5T、17-site、2Fin，SN/CO混合极性 | 未按M1/M2约束验收 | 实体tap DRC0/LVS；五组严格全幅通过；1.00169fJ/138.28ps，暂不优先 | [EXP017](../experiments/EXP017-fa14-restored/README.md) |
| `V3` | 低层金属与弱节点拓扑联合改进 | 禁止M3及以上 | 实际限层与弱节点探索，仍未验收 | 尚未发布 |

### FA-GDI26｜2026 GDI 10T/16T FA

[论文来源](https://doi.org/10.1080/21681724.2026.2731905)

| 版本 | 布局/设计变化 | 内部布线约束 | 状态/结果（不是同口径PPA总排名） | EXP证据 |
|---|---|---|---|---|
| `V0` | 摘要与论文线索 | — | 缺原始电路图，未复现；EXP014预留 | — |

### FA-TGDI26｜2026 TGDI FA

[论文来源](https://doi.org/10.1016/j.vlsi.2025.102594)

| 版本 | 布局/设计变化 | 内部布线约束 | 状态/结果（不是同口径PPA总排名） | EXP证据 |
|---|---|---|---|---|
| `V0` | 摘要与论文线索 | — | 缺Fig.1/3，未复现；EXP015预留 | — |

### 版本编号与硬约束（从此轮起）

- `技术路线ID/Vn` 是实验的**逻辑版本**，例如 `FA-RAMESH16/V3`；V1 只在该技术路线内有意义。并行配置用 Vna/Vnb；未得到可复现资料用 V0。
- EXP 编号是**证据包**的永久 ID，一个 EXP 可以记录多个候选或版本（例如 EXP009 的 V1/V2）；一个版本也可引用组合证据（例如 EXP006 布局与 EXP007 RC）。原 EXP 链接、文件、原始数据和历史版本保持不变，不因编号变更而覆盖。
- 后续每个新 V 版本必须明确父版本、行高/Fin/site、Cell内部允许金属层、实际GDS分层及 pin/OBS、单独/真实tap拼接DRC、独立LVS、全摆幅、pin access、提取器/RC、同刺激功耗/延时/slew、文件与命令。未测项写“未验证”，失败结果保留，不能仅以DRC0判定可作为标准单元。
- **新验收原则（ASAP7）**：单元内采用 LIG/LISD 等局部互连及 M1/M2，禁止 M3 及以上信号金属/过孔；以 GDS 真实几何审计和 LEF pin/OBS 校验，不用放宽到高层金属来换DRC0。标准单元间的跨Cell布线是另一个层级，M3/M4及以上可按真实路由预算使用。已发布的高层金属试验是早期物理验证基线，不能称为可直接替换的库Cell。

来源与口径：已检查固定版本 [ASAP7 7.5T RVT LEF](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/blob/ab3f839e9229a2276ae3d50084233c7431d7bd2b/flow/platforms/asap7/lef/asap7sc7p5t_28_R_1x_220121a.lef)（212个macro中212含M1、38含M2）与 [6T RVT LEF](https://github.com/The-OpenROAD-Project/asap7sc6t_26/blob/390b49923f5e9acb4f0a945c2590c5627c89bcdb/LEF/asap7sc6t_26_R_1x_210923b.lef)（241个macro中241含M1、99含M2）；二者均未在 pin/OBS 中出现 M3+。此为 LEF 抽象统计，并非逐层 GDS 计数。

## 2026-12-30 低层金属实测（公开筛选）

全部为真实 GDS，Cell 内部 M1/M2、V0/V1 和局部互连，无 M3+。实体 tap 拼接开放 DRC=0，独立及 body-aware LVS匹配。名义面积不含tap；TT1fF同路线刺激，26T与16T测试序列不同。**正式库 pin access、任意相邻cell拼接及Liberty均未全面验收。**

| 方案 | sites / 行高 | 面积 µm² | 总能量 fJ | 最差延时 ps | 对父版 |
|---|---|---:|---:|---:|---|
| [Ramesh16T V3](../experiments/EXP020-Ramesh16T-M1M2/README.md) | 9 / 双6T | .209952 | **.963246** | **57.130** | 面积−10%，能量−1.38%，延时−2.01% |
| [PTL16 V6](../experiments/EXP021-PTL16-M1M2/README.md) | 10 / 双6T | .23328 | 1.066415 | 64.214 | 面积不变，能量+0.82%，延时+2.88% |
| [iCAST26 V3](../experiments/EXP022-iCAST26T-M1M2/README.md) | 30 / 9T | .52488 | 1.219798 | 61.565 | 面积+66.7%，强驱动备选 |
| [ISEDA V4](../experiments/EXP024-ISEDA25-M1M2/README.md) | 16 / 双6T | .373248 | 1.051671 | 63.182 | 面积+60%，CO pin access未验 |

首选新16T，先完成相同轨道相位的实际pin access、Liberty与邻接，然后在2/8FA实际全互连条件下比较。各实验报告保留原始图、细金属示意、真实数据与源码压缩包。失败路线暂不纳入公开结果。

## 横向实测比较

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
