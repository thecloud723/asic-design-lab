# 2026 Ramesh｜7nm 16T 全加器

[返回FA专题总览](../standard-cell-fa.md) · [返回实验室总览](../../README.md)

路线ID：`FA-RAMESH16` · 实验报告数：3个公开（V1–V4） · 更新：2026-12-30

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
| `V4a/V4b` | 选择性1Fin，保持V3 9-site双6T、M1/M2几何不变 | 同V3硬约束；5个真实GDS带Tap DRC0、LVS/PEX | V4a .84813fJ/58.563ps，TT1fF静态/动态毛刺均0；0.5fF仍有毛刺 | [EXP026](../../experiments/EXP026-Ramesh16T-glitch-balance/README.md) |

V编号在本论文/路线内独立，EXP是永久证据包编号。多个V可共用一个EXP；版本和实验数不能相加。失败/未验收与待做明确区分。

### 三个版本的真实版图（KLayout原始截图）

| V1：初始双6T，10 sites | V2：固定底层DRC修复，10 sites | V3：仅M1/M2，9 sites |
| :---: | :---: | :---: |
| <a href="../../experiments/EXP009-Ramesh16T-DRC0/figures/Ramesh-before-native.png"><img src="../../experiments/EXP009-Ramesh16T-DRC0/figures/Ramesh-before-native.png" width="240" alt="Ramesh V1 实际版图"></a> | <a href="../../experiments/EXP009-Ramesh16T-DRC0/figures/Ramesh-after-native.png"><img src="../../experiments/EXP009-Ramesh16T-DRC0/figures/Ramesh-after-native.png" width="240" alt="Ramesh V2 实际版图"></a> | <a href="../../experiments/EXP020-Ramesh16T-M1M2/figures/layout-native.png"><img src="../../experiments/EXP020-Ramesh16T-M1M2/figures/layout-native.png" width="240" alt="Ramesh V3 实际版图"></a> |

V1/V2 使用高层金属的历史实现不满足 V3 的低层金属约束；V3 在右侧放置 Tap Cell 后公开规则 DRC=0。[V3 组合版图](../../experiments/EXP020-Ramesh16T-M1M2/figures/tap-native.png)。

## 4. 与 ASAP7 原库 FA 的 PPA 对比（含最新 V3）

**基线定义：** 原库 24T 是真实单颗标准单元，输出为反相 SN/CON；24T+2INV 是原库 FA 加两颗独立反相器的正相 S/CO 组合，不是单独设计的紧凑28T Cell。Ramesh16T 是单颗正相 S/CO Cell。必须同时保留单24T与24T+2INV两个对照，不能只用三个单元组合衬托16T。

### A. 单 Cell RC 后仿：TT、每输出1fF、实际输入驱动

历史基线取自 EXP009 已完成的28组真实 RC 测量；V3 取自 EXP020 的9-site实际低层金属版图。均使用 ASAP7 RVT、TT 0.7V/25℃、20ps输入沿、相同两级2Fin输入缓冲、56个有向转换/112稳态样本、300ps转换窗口，全部通过各自极性的功能检查。**原库7.5T FA 为3Fin，Ramesh 为2Fin，输出极性也不全相同；是同激励交叉对照，不是严格同Fin、同极性的替代签核。** 两个外加INV的级间连线是理想线。

| 方案 | 输出 / Fin | 名义面积 µm² | Cell供电 fJ | 前级及输入 fJ | 总能量 fJ | 等效功耗 µW | 最差延时 ps | 最慢输出沿 ps | 毛刺 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 原库 7.5T 24T（单Cell） | SN/CON / 3 | .204120 | .53518 | .63349 | 1.16867 | 3.896 | 50.99 | 36.29 | 6 |
| 原库 7.5T 24T+2INV（三Cell） | S/CO / 3 | .291600 | .66576 | .63342 | 1.29918 | 4.331 | 45.66 | 13.28 | 0 |
| Ramesh V1（10-site） | S/CO / 2 | .233280 | .057815 | .927657 | .985472 | 3.285 | 59.431 | 56.264 | 3 |
| Ramesh V2（10-site） | S/CO / 2 | .233280 | .055180 | .921503 | .976683 | 3.256 | 58.303 | 54.393 | 3 |
| **Ramesh V3（9-site，M1/M2）** | S/CO / 2 | **.209952** | .056084 | .907162 | **.963246** | **3.211** | 57.130 | 56.313 | 3 |

V3 相对原库基线，使用已测数值计算的差异（正值表示增加）：

| 对照 | 面积 | 总能量 | 最差延时 |
|---|---:|---:|---:|
| 原库单24T | +2.86% | **−17.58%** | +12.04% |
| 原库24T+2INV | **−28.00%** | **−25.86%** | +25.12% |
| Ramesh V2 | −10.00% | −1.38% | −2.01% |

等效功耗是总能量除以300ps窗口，不是实际业务平均功耗。传输门从输入端取能，必须将前级驱动能量计入，不能只看 FA 的 VDD。V3 的输出沿仍比原库慢；较省能量不意味着相同目标时序下必然更优。单颗紧凑正相28T 尚无独立版图与测量，不将24T+2INV冒充该基线。

### B. 负载变化（实际输入驱动，延时 ps / 总能量 fJ）

| 每个输出负载 | 原库7.5T 单24T | 原库7.5T 24T+2INV | Ramesh V2 | Ramesh V3 |
|---|---:|---:|---:|---:|
| 0.5fF | 41.45 / 1.00945 | 43.55 / 1.15189 | 46.21 / .82327 | 45.078 / .809703 |
| 1fF | 50.99 / 1.16867 | 45.66 / 1.29918 | 58.30 / .97668 | 57.130 / .963246 |
| 2fF | 69.69 / 1.47692 | 49.77 / 1.58649 | 81.38 / 1.27398 | 80.140 / 1.260460 |

负载越大，Ramesh 延时及输出沿的劣势越明显。V2 的历史理想电压源1fF参考（延时/能量）：单24T 37.03/.55813；24T+2INV 31.75/.68900；V2 31.28/.40029。**V3 未测同组理想源结果**，不要用理想源代替实际驱动比较。

### C. 同 2Fin 的原库6T交叉参考（不同 RC 提取器）

| 方案 | 输出 | 名义面积 µm² | 总能量 fJ | 最差延时 ps | 最慢输出沿 ps |
|---|---|---:|---:|---:|---:|
| 原库6T 单24T | SN/CON | .163296 | 1.31421 | 74.20 | 59.44 |
| 原库6T 24T+2INV | S/CO | .233280 | 1.50201 | 70.87 | 22.55 |
| Ramesh V2（前次交叉参考） | S/CO | .233280 | .97674 | 58.31 | 54.38 |
| Ramesh V3（本轮） | S/CO | .209952 | .963246 | 57.130 | 56.313 |

原库6T使用官方 xAct3D RC，而 Ramesh 使用 KLayout RC。虽都是2Fin，但提取器、单/双行高及部分极性不同，仅供参考。不可直接宣称同Fin严格 PPA 收益。

### D. 版本标注明确的对比图（由已有实测 CSV 重新绘制）

**图1｜TT 1fF：原库 FA24 / FA24+2INV 与 Ramesh V1 / V2 / V3**。图内直接标注版本、Fin、尺寸及输出极性，新16T **V3** 为绿色。

![Ramesh V1 V2 V3 与原库 FA24 的标注版量化对比](../../experiments/EXP020-Ramesh16T-M1M2/figures/ramesh-version-fa24-tt1fF.svg)

**图2｜0.5 / 1 / 2fF 负载扫描：Ramesh V2 为橙色虚线，V3 为绿色实线，V1 仅有1fF实测点。** 原库两条曲线分别注明单24T及24T+2INV。

![Ramesh V1 V2 V3 及原库 FA24 实际输入驱动负载扫描](../../experiments/EXP020-Ramesh16T-M1M2/figures/ramesh-version-load-sweep.svg)

**图3｜同2Fin原库6T与Ramesh V2、V3交叉参考**。图内标明 xAct3D 与 KLayout 提取器的差异。

![2Fin 原库6T与Ramesh V2 V3 交叉参考](../../experiments/EXP020-Ramesh16T-M1M2/figures/ramesh-version-6T-2Fin-reference.svg)

原图保留：[历史 V2 1fF 对比](../../experiments/EXP009-Ramesh16T-DRC0/figures/FA24_1fF_comparison.png) · [历史 V2 负载曲线](../../experiments/EXP009-Ramesh16T-DRC0/figures/FA24_load_comparison.png) · [历史 V2 同2Fin交叉参考](../../experiments/EXP009-Ramesh16T-DRC0/figures/FA24_6T_cross_reference.png) · [V3 原始负载扫描](../../experiments/EXP020-Ramesh16T-M1M2/figures/load-sweep.png)。

原始证据：[EXP009完整报告](../../experiments/EXP009-Ramesh16T-DRC0/README.md) · [原库对比28组CSV](../../experiments/EXP009-Ramesh16T-DRC0/figures/fa24_comparison.csv) · [EXP020测量CSV](../../experiments/EXP020-Ramesh16T-M1M2/data/measurements.csv)。版本图只使用原实测数据，未新增仿真。

## 5. 进入实际算链后的对比（Ramesh V2，非本轮V3）

单 Cell 对比不能说明完整算链一定节能。进一步已完成以下两类真实仿真，均对比相同逻辑功能，并保留可利用库24T反相极性的实现。

| 物理边界 | 结构 | R16 V2 能量 / 最差延时 | 原库24T交替极性 能量 / 最差延时 | 原库24T+2INV逐FA |
|---|---|---:|---:|---:|
| Cell RC，级间理想线 | 2FA 5:3 | 1.503fJ / 101.93ps | 2.138fJ / 76.50ps | 2.314fJ / 72.84ps |
| Cell RC，级间理想线 | 8FA 两级CSA | 4.527fJ / 99.77ps | 7.432fJ / 77.17ps | 8.300fJ / 71.02ps |
| 完整顶层真实GDS及RC | 2FA 5:3 | 1.520fJ / 104.65ps | 2.188fJ / 79.23ps | 未测 |
| 完整顶层真实GDS及RC | 8FA 两级CSA | 4.974fJ / 115.27ps | 8.160fJ / 97.46ps | 未测 |

从完整8FA物理后仿看，V2能量−39.04%、延时+18.28%；布局通道宽松，实际bbox面积不占优。以上使用400ps转换窗口，与单Cell 300ps测试不同，不直接比较绝对能量。**V3 尚未完成相同2/8FA完整布局与RC，下一步需验证 pin access、相邻单元拼接、Liberty，再以相同功能/面积/目标时序开展算链 PPA。**

[EXP016：Cell RC级联报告](../../experiments/EXP016-fa-cascade/README.md) · [EXP018：完整布局、RC与真实波形](../../experiments/EXP018-fa-tree-physical/README.md)

## 6. 实验报告入口（3个公开）

- [EXP026-Ramesh16T-glitch-balance](../../experiments/EXP026-Ramesh16T-glitch-balance/README.md)：真实Fin配比、原版图RC、实际器件尺寸及两级毛刺传播。

- [EXP009-Ramesh16T-DRC0](../../experiments/EXP009-Ramesh16T-DRC0/README.md): 详细流程、实际图件及数据见该报告。
- [EXP020-Ramesh16T-M1M2](../../experiments/EXP020-Ramesh16T-M1M2/README.md): 详细流程、实际图件及数据见该报告。

## 7. 当前判断与下一步

当前优先候选 V4a：能量下降、TT/1fF 阈值毛刺清零，但输出 slew 增大，轻载与级联仍需评估。后续比较单/双行、实际轨道相位 pin access、邻接、Liberty，且在压缩树上用完整互连 RC 验证。

## 毛刺定位补充实验（2026-12-30）

原 V3 56 种跳变精确复现：S 有 3 处静态阈值毛刺（14.76/21.96/19.01ps），另有 CO 动态重越 1 处（3.68ps）。24 个单输入跳变未发现静态阈值毛刺。CI 直达与 A/B 经 XOR/XNOR 的路径时序差、多输入竞争共同作用；去掉 FA RC 仍有毛刺。CI 激励后移 15ps，在 TT/1fF 时静态/动态阈值毛刺均为 0（112/112 稳态通过），但 TT/0.5fF 仍有 3+1 处。只作路径平衡诊断，不是 V4 实物版图或 PPA 结论。

[查看实际仿真波形与实验数据](../../experiments/EXP020-Ramesh16T-M1M2/glitch/README.md)。V4 增加晶体管尺寸/内部路径平衡及实际级联毛刺传播验证。

## V4 尺寸平衡与实际级联（EXP026）

| 版本 | 名义面积 µm² | TT1fF 能量 fJ | 最坏延时 ps | 最坏输出 slew ps | 静态/动态阈值毛刺 |
|---|---:|---:|---:|---:|---:|
| V3（同轮重提取）| .209952 | .963248 | 57.151 | 56.31 | 3/1 |
| **V4a F12111** | .209952 | **.848131** | 58.563 | 79.43 | 0/0 |
| V4b F11111 | .209952 | .832026 | 63.681 | 85.00 | 0/0 |

53种代理尺寸配比、5个真实9-site GDS；M1/M2及via几何完全相同，只改ACTIVE/SDT，实际 Tap DRC0、体端LVS通过。V4a TT1fF 能量−11.95%，延时+2.47%，输出slew+41%；轻载仍有毛刺。两级目标48转换，实际Cell PEX+理想级间线：V4a能量−15.5%/−17.3%（1/.5fF），延时+9.2%/+8.2%，S1毛刺减但未清零。历史 V1–V3/FA24 对比表的“毛刺”计数是静态阈值毛刺，V3另有1处动态重越（EXP020补充）。

[完整实验及实际版图、原始数据、PVT和级联波形](../../experiments/EXP026-Ramesh16T-glitch-balance/README.md)

![真实后仿比较](../../experiments/EXP026-Ramesh16T-glitch-balance/figures/single-cell-comparison.svg)
