# EXP020｜Ramesh 16T FA：仅 M1/M2 的实际双行标准单元

> **所属论文/技术路线：** [查看论文思路、版本与实验汇总](../../topics/fa-papers/fa-ramesh16.md)
>
> **逻辑版本 FA-RAMESH16/V3**（父版本 V2，EXP009）。2026-12-30。独立 ASAP7 公开预测工艺实验，非商业工艺签核，非原论文版图复刻。本轮仅推进双行分支；单行/驱动全面比较仍属 V4。

[原路线（EXP009）](../EXP009-Ramesh16T-DRC0/README.md)；[论文来源](https://doi.org/10.1088/2631-8695/ae724e)。原 Ramesh Fig.2 为16T并行 XOR/XNOR + Sum/Carry 传输门拓扑，沿用原晶体管网表和 2Fin。原 V2 虽完成内部 DRC0、相邻放置 Tap Cell 后 LVS/RC，但使用 M4/M5。本轮硬约束为单 Cell 内 LIG/LISD、M1、M2、V0、V1，**禁止 M3 及以上金属和过孔**。

## 1. 结论

完成 **9、10、12 个 site 宽、双6T行高、2Fin 的低层金属 FA 版图**。三种 FA 单独检查均 LVS 匹配，内部几何 DRC 为 0，仅剩两项 ACTIVE.LUP.1 阱接触检查；在 FA 右侧放置双行 Tap Cell 后，组合版图通过公开 DRC（0 项违例）、包含衬底/阱连接的 LVS 和 RC 提取。9-site 486×432nm，名义面积 0.209952µm²，相对 V2 10-site 面积 **−10%**。同真实前级驱动、同负载 TT1fF 的56有向转换稳态检查全通过，总能量 0.963246fJ、最差延时 57.130ps。对同线程复跑 V2 0.976683fJ/58.303ps：能量 −1.38%、延时 −2.01%，输出 slew 56.31ps vs 54.39ps（慢3.53%）。

**低金属、几何合法、真实RC低功耗且紧凑的 Ramesh16T 可行；但不能直接等同完整可交付库 Cell：LEF/实际APR pin access、邻接/拼接组合和 Liberty 完整表征待做。**

## 2. 三种版图尺寸与实际版图

**尺寸与阱接触说明：** ASAP7 一个 site 是 54 nm 的水平放置网格宽度。9-site 的 FA 自身宽 486 nm、高 432 nm（双6T行）。Tap Cell（阱接触单元）用于将 N-well 接到 VDD、P-well/衬底接到 VSS，通常可由周围多个标准单元共享。图三是在 FA 右侧增加 2-site 宽（108 nm）的双行 Tap Cell，验证组合版图是否满足阱接触 DRC 规则；FA 本体尺寸及电路不变。组合宽度 594 nm，不把 Tap Cell 面积计入 FA 名义面积。

| FA 原始版图（486×432 nm） | 同一 FA 细金属示意 | FA + 右侧 Tap Cell（组合 DRC=0） |
|:---:|:---:|:---:|
| <a href="figures/layout-native.png"><img src="figures/layout-native.png" width="240"></a> | <a href="figures/layout-thin.png"><img src="figures/layout-thin.png" width="240"></a> | <a href="figures/tap-native.png"><img src="figures/tap-native.png" width="240"></a> |

细金属示意根据同一真实 GDS 几何绘制，金属显示变细仅利于观察，不改变实际版图尺寸/连线。原始截图采用 ASAP7 KLayout 层显示配置。

| 候选 | 行高/Fin | 名义面积 µm² | FA单独DRC（几何+阱接触） | FA+Tap Cell DRC / 含阱连接LVS | FA单独RC C fF/R个数 | FA+Tap Cell RC C fF/R个数 |
|---|---|---:|---|---|---|---|
| 9-site |432nm/2Fin| **.209952** |0+2 | 0 / Match | .6934 /69 | .7090 /82 |
| 10-site |432nm/2Fin| .233280 |0+2 | 0 / Match | .6946 /73 | .7102 /88 |
| 12-site |432nm/2Fin| .279936 |0+2 | 0 / Match | .7102 /81 | .7255 /100 |
| V2 10-site（对照） |432nm/2Fin| .233280 |0+2 | 0 / Match | .8417 /76 | .8572 /91 |

9-site wire-capacitance 对 V2 −17.62%，不是完整业务功耗 −17.62%。表中名义面积仅指 FA 本体，不含相邻共享的 Tap Cell。

[9-site实际GDS](layout/site9/fa16_12t.gds) · [FA 与 Tap Cell 组合 GDS](layout/site9/tap_fixed.gds) · [层审计](layout/site9/layer-audit.json) · [draft LEF](layout/site9/abstract-draft.lef) · [9-site真实RC SPICE](layout/site9/pex.sp)

## 3. 方法与修复路线

- 从原 V2 相同晶体管拓扑及双行 placement 出发，严格使用两个 routing-metal layer 建图。早期顺序最短路径及随机顺序、行偏移、site宽度、保留/拆开扩散共享均多次堵塞。记录约2077个配置尝试（含不可放置参数及中止轮次的完成配置，不是2077个真实GDS）；独立DRC/LVS检查27个有编号候选，均LVS匹配。
- 将逐网占用改为 negotiated-congestion/rip-up。对碰撞网多轮加代价、重布，找到无短路代理的12-site完整实连候选；真实deck初版出现72条DRC。代理间距不作为验收。
- M2 via orientation 改正72→32；M1/M2连续线段合并、去掉转弯多余端延伸，32→9；去掉多余的XNP/XNN内部V1、消除CI两次层间切换，9→6；移除不需的内部V0/M1、A冗余M2 landing、修B单侧端包围与S上方转弯，6→2（仅剩两项阱接触规则）。在 FA 右侧放置 Tap Cell 后 DRC 为 0。
- 信号布线区最右实际仅至378nm左右，无需12-site宽度。剪掉空余 gate/site 边界并搬移独立VSS M2桥至右侧，10/9-site仍DRC0+body LVS；晶体管/主要信号路径不变。
- B标签从同网狭窄旧landing移至M2水平段(270,72)nm，**仅文字标签变化、几何未变**；再次实际组合版图 DRC/LVS/RC 提取通过（含 Tap Cell 的 RC 数值一致）。9-site独立RC及仿真来自标签移位前同几何版本。最终GDS为pinB版；route graph metrics是原始路径记录，最终层级以GDS与layer-audit为准。

| 阶段 | 实际DRC | 独立LVS |
|---|---:|---|
| 初始路由 |72| match |
| M2 landing朝向修复 |32| match |
| 连续线段及端部修复 |9| match |
| 内部冗余V1/CI detour移除 |6| match |
| 局部物理修复 |2（均为阱接触）| match |
| 9-site FA + 右侧 Tap Cell |**0**| body-aware match |

9-site原始形状数：M1(19/0)=56、M2(20/0)=40、V1(21/0)=34、V0(18/0)=53；没有M3+及上行via。包括power routing，非只核查信号网。LEF draft从实际几何选择pin rectangle并生成其余obstruction，仅M1/M2，未经LEF/OpenROAD完整legalize。B pin几何V2 landing代理从0个改至2个；A1、CI1、S5、CO5，使用两种可能的M3相位合并统计，不代表同一官方轨道相位下均可用。下一步应核对官方track grid/真实via enclosure、统一pin access及验证OpenROAD multi-cell abutment。禁止Cell内M3+不排斥在Cell外进行合法V2/M3接入。

## 4. 同口径真实 RC 后仿

KLayout CLI 0.30.14、ngspice44.2、公开ASAP7 RVT BSIM-CMG。TT0.7V/25℃，相同2级2Fin实际输入缓冲、20ps输入10–90%沿、300ps/转换、0.5ps步长、两个输出各1fF，全部56有向转换/112稳态样本/64有效输出弧；能量含前级驱动和Cell VDD。ngspice固定num_threads=1，原V2修复PEX同脚本复跑逐数一致（0.9766834168630227fJ /58.30327346673948ps）。

| 方案 | 功能错误 / 弧 | 总能量fJ | Cell供电fJ | 延时ps | 输出slew ps | 不变输出毛刺 |
|---|---|---:|---:|---:|---:|---:|
| 原V1（重跑） |0/64| .985472 | .057815 | 59.431 | 56.264 |3 |
| 原V2（重跑） |0/64| .976683 | .055180 | 58.303 | 54.393 |3 |
| 初版12-site（DRC72，仅诊断） |0/64|1.018594|.064531|60.045|60.216|3|
| **9-site FA（内部几何 DRC=0）** |0/64| **.963246** | .056084 | **57.130** | 56.313 |3 |
| 9-site FA + Tap Cell |0/64| .963383 | .056103 |57.143|56.242|3 |
| 10-site FA（内部几何 DRC=0） |0/64| .962173 | .056060 |57.128|56.311|3 |

[EXP020 原始 RC 比较图](figures/rc-compare.png)，V1/V2/V3 显式标注的最新对比见第4A节。

9-site比10-site能量仅高0.11%左右、面积再省10%，选择9-site；不能只看Cell VDD，因为传输门输入驱动能量占主要部分。3个不变输出毛刺与V2相同。负载/PVT：

| 9-site条件 | 功能检查通过 | 总fJ | delay ps | slew ps | 毛刺 |
|---|---:|---:|---:|---:|---:|
| TT .5fF |112/112|.809703|45.078|36.155|8|
| TT 1fF |112/112|.963246|57.130|56.313|3|
| TT 2fF |112/112|1.260460|80.140|94.967|0|
| FF 1fF |112/112|1.029056|47.809|44.698|4|
| SS 1fF |112/112|.912519|68.962|71.763|3|

严格90%/10%稳定摆幅判定全部通过，不只是50%逻辑阈值。大负载驱动和较慢输出沿仍是性能限制；进一步在压缩树真实互连及同目标时序下比较。

[V3（9-site）原始负载扫描](figures/load-sweep.png)，新版含 V1/V2/V3 与原库的图例对照见第4A节。

![Ramesh V3（9-site，仅M1/M2）真实提取RC波形节选](figures/waveform.png)

[完整测量汇总CSV](data/measurements.csv) · [源码/原始报告/全测量JSON及波形节选CSV复现包](EXP020-artifacts.tar.gz)；完整DAT可按同一56-transition SPICE脚本重跑。真实GDS、DRC/LVS报告、PEX均已保留，未发布第三方模型和工具本体。

## 4A. 与 ASAP7 原库 FA 的 PPA 对比（含最新 V3）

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

![Ramesh V1 V2 V3 与原库 FA24 的标注版量化对比](figures/ramesh-version-fa24-tt1fF.svg)

**图2｜0.5 / 1 / 2fF 负载扫描：Ramesh V2 为橙色虚线，V3 为绿色实线，V1 仅有1fF实测点。** 原库两条曲线分别注明单24T及24T+2INV。

![Ramesh V1 V2 V3 及原库 FA24 实际输入驱动负载扫描](figures/ramesh-version-load-sweep.svg)

**图3｜同2Fin原库6T与Ramesh V2、V3交叉参考**。图内标明 xAct3D 与 KLayout 提取器的差异。

![2Fin 原库6T与Ramesh V2 V3 交叉参考](figures/ramesh-version-6T-2Fin-reference.svg)

原图保留：[历史 V2 1fF 对比](../EXP009-Ramesh16T-DRC0/figures/FA24_1fF_comparison.png) · [历史 V2 负载曲线](../EXP009-Ramesh16T-DRC0/figures/FA24_load_comparison.png) · [历史 V2 同2Fin交叉参考](../EXP009-Ramesh16T-DRC0/figures/FA24_6T_cross_reference.png) · [V3 原始负载扫描](figures/load-sweep.png)。

原始证据：[EXP009完整报告](../EXP009-Ramesh16T-DRC0/README.md) · [原库对比28组CSV](../EXP009-Ramesh16T-DRC0/figures/fa24_comparison.csv) · [EXP020测量CSV](data/measurements.csv)。版本图只使用原实测数据，未新增仿真。

**算链关联：** [EXP016 2/8FA单元RC级联](../EXP016-fa-cascade/README.md) 和 [EXP018 2/8FA完整顶层物理RC](../EXP018-fa-tree-physical/README.md) 已用 Ramesh V2 与原库24T交替极性进行等功能对比；完整8FA V2能量−39.04%、延时+18.28%。V3 的完整算链实验尚未完成。

## 5. 重建

先按公开 EXP009 恢复 pinned ASAP7 DRC/LVS deck、KLayout Python/CLI 0.30.14、公开 ngspice44.2/OSDI模型。解包本目录artifacts后设置 PYTHONPATH、ASAP7_VALIDATOR、SPICE_ENV，执行 bash src/replay.sh（此整合脚本尚未从全新环境端到端重跑；脚本对应实际已执行各阶段）。Pin B/9-site final几何、图、数字均来自实际工具。商业DRC/LVS、实际APR、库时序表征和多级算链实际PPA均尚未在本轮验收。

## 毛刺定位补充实验（2026-12-30）

原 V3 56 种跳变精确复现：S 有 3 处静态阈值毛刺（14.76/21.96/19.01ps），另有 CO 动态重越 1 处（3.68ps）。24 个单输入跳变未发现静态阈值毛刺。CI 直达与 A/B 经 XOR/XNOR 的路径时序差、多输入竞争共同作用；去掉 FA RC 仍有毛刺。CI 激励后移 15ps，在 TT/1fF 时静态/动态阈值毛刺均为 0（112/112 稳态通过），但 TT/0.5fF 仍有 3+1 处。只作路径平衡诊断，不是 V4 实物版图或 PPA 结论。

[详细根因、波形、偏斜扫描、PVT/负载及可重放脚本](glitch/README.md)

![真实后仿波形](glitch/waveforms.svg)

**下一版本已完成：** [EXP026 V4 尺寸平衡](../EXP026-Ramesh16T-glitch-balance/README.md)。保持9-site、双6T及M1/M2几何不变，5个实际GDS通过Tap DRC0/LVS/PEX；V4a减能量、降低毛刺，轻载仍需优化。
