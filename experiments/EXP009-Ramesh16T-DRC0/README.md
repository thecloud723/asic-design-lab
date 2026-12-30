# EXP009｜新7nm 16T：固定晶体管位置，消除内部DRC并完成RC后仿

> **所属论文/技术路线：** [查看论文思路、版本与实验汇总](../../topics/fa-papers/fa-ramesh16.md)
>
> **逻辑版本：** `FA-RAMESH16/V1、V2` · V1原候选，V2固定底层DRC修复；已知内部使用M4/M5，不满足新低层金属约束 · [专题版本台账](../../topics/standard-cell-fa.md)
>
> EXP编号与原始报告、实验产物保持不变；逻辑V版本用于追踪设计变化。

2026-12-29，采用公开 ASAP7，非商业工艺签核。本实验集中推进 Ramesh 2026 新16T，固定晶体管位置。论文 [原文](https://doi.org/10.1088/2631-8695/ae724e)、[原始原理图 Fig.2](https://www.researchgate.net/figure/Architectural-view-showing-a-suggested-HFA_fig2_405179133)。公开可见的是电路图和 HSPICE 测试，并未找到作者原始 layout；本实验基线使用 [已有独立复现](Ramesh2026_16T_core.tar.gz) 的实际10-site GDS (v10s130141)，不是作者原版 layout。


## 前序原理图复现与布局探索

Ramesh 原始 Fig.2 采用 8T 并行 XOR/XNOR、4T Sum、4T Carry，避免串行反相。按公开晶体管图重新建立网表；尚未取得原作者版图。原始独立生成134个10-site候选和2个宽松候选，5个独立DRC/LVS验算全部LVS匹配。初选 v10s130141 的内部几何8项、tap2项；固定底层后进入本实验 DRC 修正。[前序原理图、网表、原始GDS、测量与复现包](Ramesh2026_16T_core.tar.gz)（SHA256：24ef51fa5eac5dc42165039a04a8db2d9de0a743ca3bafb87f78bab4ddf411a8）。

与旧16T同名义面积、同Fin，修复前真实驱动能量−7.36%、延时−5.52%；理想输入能量−22.48%、延时−9.88%。上述为修复前数据，最终比较见后面表格。

版图示意参考 [ISSCC 2022 Fig.16.1.3](https://par.nsf.gov/servlets/purl/10342205#page=2)，只改变显示，不改变实际GDS几何或连接。

## 图件：论文拓扑、真实修复后版图、结果曲线

论文原始电路：[Ramesh 2026 Fig.2](https://www.researchgate.net/figure/Architectural-view-showing-a-suggested-HFA_fig2_405179133)。尚未取得作者原始 layout；以下为独立 ASAP7 真实 GDS，不是论文原版图。

**实际版图：KLayout 原始截图**

| 修复前 · DRC 10 | 修复后 · 内部 DRC 0 | 带 tap · 开源 DRC 0 |
| :---: | :---: | :---: |
| <a href="figures/Ramesh-before-native.png"><img src="figures/Ramesh-before-native.png" alt="修复前 · DRC 10" width="240"></a> | <a href="figures/Ramesh-after-native.png"><img src="figures/Ramesh-after-native.png" alt="修复后 · 内部 DRC 0" width="240"></a> | <a href="figures/Ramesh-tap-fixture-native.png"><img src="figures/Ramesh-tap-fixture-native.png" alt="带 tap · 开源 DRC 0" width="240"></a> |
| [原图](figures/Ramesh-before-native.png) | [原图](figures/Ramesh-after-native.png) | [原图](figures/Ramesh-tap-fixture-native.png) |

独立修复后 Cell 尚余两项 tap 检查；与实体 tap 拼接后开源 DRC 为 0。

**版图示意：真实 GDS 的论文式细金属显示（不改变几何）**

<a href="Ramesh16T_DRC0_layout.png"><img src="Ramesh16T_DRC0_layout.png" alt="版图示意（同一GDS）" width="430"></a>

[原尺寸 PNG](Ramesh16T_DRC0_layout.png) · [SVG](Ramesh16T_DRC0_layout.svg)

![同实际驱动与同负载的 RC 实测对比](figures/RC-comparison.png)

![修复后真实驱动 RC：负载–延时/输出沿/能量曲线](figures/load-sweep.png)

图表从实验原始测量记录绘制，没有新增 EDA 运行。

## 补充：单独24T、24T+2INV、新16T的公平口径对比（20:14）

单独24T的反相输出同样有价值；不能只以三个Cell组合出的正相28T评价单Cell新16T。故保留三条基线：原库24T（SN/CON）、原库24T+两颗独立INV（S/CO）、Ramesh新16T（S/CO）。前两者使用同一7.5T原库3Fin FA、真实KLayout RC，后者为双6T、2Fin真实RC。对单独24T以反相真值验证，不人为增加任何反相器。另测原库6T 2Fin的24T及24T+2INV，用官方xAct3D RC（口径不同，仅交叉参考）。

统一条件：TT RVT 0.7V、25℃、每输出0.5/1/2fF、输入20ps(10–90%)、56个有向输入转换/112稳定样本、300ps窗口、0.5ps仿真步长。28组SPICE实际完成，每组112稳态、64个有效输出转换均通过；复跑新16T和原正相28T 1fF得到与历史一致的数据。实际前级为每个输入相同的两级2Fin INV驱动链。28T的两个外加INV使用实际独立Cell RC，组合内两条连线仍理想，未独立设计紧凑28T版图。

**真实输入驱动、每输出1fF：**

| 方案 | 输出 | Fin | 名义面积 µm² | Cell VDD fJ | 驱动及输入 fJ | 总能量 fJ | 窗口等效功耗 µW | 最差延时 ps | 最慢输出沿 ps | 不变输出毛刺 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 原库7.5T 24T（单Cell） | SN/CON |3|0.20412|0.53518|0.63349|1.16867|3.896|50.99|36.29|6|
| 原库7.5T 24T+2INV（三Cell） | S/CO |3|0.29160|0.66576|0.63342|1.29918|4.331|45.66|13.28|0|
| 修复后Ramesh 16T（单Cell） | S/CO |2|0.23328|0.05518|0.92150|**0.97668**|3.256|58.30|54.39|3|

等效功耗为本测试所选300ps转换窗口的平均能量/300ps，不是任意业务波形下功耗。驱动链消耗必须计入（传输门向输出负载取能会转移到输入驱动）。新16T相对单独7.5T 24T的真实驱动总能量减少 **16.43%**，延时增加14.34%，名义面积增加14.29%，输出沿更慢；对原库24T+2INV则减少24.82%能量、延时增加27.69%、面积减少20%。两个参考代表不同电路极性，不等同同功能替换。附加INV不仅影响面积能量，也确实改善输出驱动（相较裸24T，1fF输出沿36.29→13.28ps），故不能认为三Cell在所有指标必然更差。

![原生24T、新16T和24T+2INV：固定前级及1fF负载真实RC比较](figures/FA24_1fF_comparison.png)

**真实输入驱动负载 sweep（delay/energy）：**

| 负载 | 单24T 7.5T | 24T+2INV 7.5T | 新16T |
|---|---:|---:|---:|
| 0.5fF |41.45ps / 1.00945fJ|43.55ps / 1.15189fJ|46.21ps / 0.82327fJ|
| 1fF |50.99ps / 1.16867fJ|45.66ps / 1.29918fJ|58.30ps / 0.97668fJ|
| 2fF |69.69ps / 1.47692fJ|49.77ps / 1.58649fJ|81.38ps / 1.27398fJ|

理想电压源1fF：单24T 37.03ps/.55813fJ；24T+2INV 31.75ps/.68900fJ；新16T 31.28ps/.40029fJ。前级实际驱动结果更接近系统，不能只引用理想驱动结果。

![三者在0.5/1/2fF的真实RC能量和延时曲线：理想源及实际前级驱动](figures/FA24_load_comparison.png)

**同为2Fin的6T交叉参考**（相同Gear+rshunt数值条件，均112个稳态通过；6T官方xAct3D vs新16T KLayout提取器不完全同口径）：

| 方案 | 输出 | 名义面积 µm² | 最差ps | 总fJ | 最慢输出沿ps | 毛刺 |
|---|---|---:|---:|---:|---:|---:|
| 原库6T单24T* | SN/CON |0.163296|74.20|1.31421|59.44|5|
| 原库6T 24T+2INV* | S/CO |0.23328|70.87|1.50201|22.55|0|
| 新16T | S/CO |0.23328|58.31|0.97674|54.38|3|

![同为2Fin交叉参考：6T单24T及正相组合与16T（不同RC提取器）](figures/FA24_6T_cross_reference.png)

当前可证实的是在本公开工艺、给定激励与负载下的单元能量差，不代表实际压缩树一定节能。**下一步应把可用互补极性的24T与正相16T/正相组合放到相同逻辑功能的多级压缩树，进行实际布局布线、整树RC和相同波形后仿，关注真实扇出、毛刺传播、输出沿及整个算链能量。** 不先断言24T必须逐级加两个INV。单元集成28T版图目前不存在，后续可用紧凑单元做进一步对照。

[28组实测完整 CSV](figures/fa24_comparison.csv) · [PEX、脚本、测量JSON和日志](FA24-RC-supplement-artifacts.tar.gz)（SHA256：bbad395d08381ce36e3911cfd8d0d4840012fa9bd7987799c8d0e06798f2ea1f）。脚本沿用EXP009并加反相功能判据，模型/工具版本不变；重建脚本整合独立已成功步骤，未另做完整全新环境一键回归。

## 1. 真实DRC/LVS

固定 P/N 排列、扩散区、栅极和 10 sites × 双6T（540×432nm，16管均2Fin，面积0.23328µm²）。GDS区域 XOR 独立比对，100/1/2/7/10/11/12/13/16/17/18/88/19/21 数据层均相同（边界、NWell、Fin、Gate/GCUT、Active、implant、LIG/LISD/V0/SDT/M1/V1）。只动 M2 以上布线。

| 版本 | 独立cell DRC | 内部几何 | LVS |
|---|---:|---:|---|
| 原10-site | 10 | 8：V2 4、M3 3、V3 1 | 匹配 |
| A/XOR针对性重布线 v10s1302303 | 5 | M4 2、M3 1 | 匹配 |
| XOR via stack位置移到已连接M4分支 v10s1303000 | 3 | M3 1 | 匹配 |
| CI 局部M3平移，v10s1303001 | 2 | 0 | 匹配 |
| 与实体tap拼接的双行 fixture | **0** | **0** | body=true 匹配 |

40个固定晶体管位置的针对性上层路由候选经独立KLayout DRC/LVS均LVS匹配；选择标记少的候选，再做两处确定性的局部修正。V2/V3间距先靠重布A、XOR去除；将XOR在(27,288)nm的M3/M4/M5堆叠via移至已连接M4分支(27,216)，延长M5，消除两个M4端距标记；CI的局部M3 x162→216nm，M2 y252延伸至新via，连接原M4 y288，消除最后M3角间距。

两项ACTIVE.LUP.1用右侧附加两个6T实体tap解决，修正tap中心GCUT以满足此公开deck的4nm规则。FA名义面积不变，tap拼接结构648×432nm（0.279936µm²，单个tap列108nm宽），但实际库使用tap可周期共享，不能把整个fixture当作仅FA面积。tap body-aware LVS及RC均通过。尚无商业DRC、pin-access、实际P&R环境签核。

## 2. 同基准真实RC后仿

KLayout CLI 0.30.14、ngspice44.2、ASAP7 RVT BSIM-CMG、TT0.7V 25℃，20ps输入10–90%沿，两个输出各1fF，56种有向输入转换/112稳态检查，300ps间隔、0.5ps步长，与EXP007及原新16T实验相同。标准28T是实际7.5T库24T加两INV（3Fin），不同Fin口径。

| 指标 | 旧16T A | 原Ramesh | 修复后Ramesh | 带tap修复后 | 标准28T 7.5T |
|---|---:|---:|---:|---:|---:|
| 线电容fF | .8498 | .8346 | .8417 | .8572 | — |
| 线电阻数 |93|76|76|91|—|
| 理想输入最大delay ps |35.657|32.134|31.275|未测|31.751|
| 理想输入总能量 fJ |.530500|.411241|.400292|未测|.688997|
| 理想输入毛刺数 |11|0|0|未测|0|
| 同真实前级驱动最大delay ps |62.903|59.431|58.303|58.269|45.661|
| 同真实前级驱动总能量 fJ |1.063713|.985472|.976683|.976617|1.299178|
| 同真实驱动不变输出毛刺数 |10|3|3|3|0|

全部112稳态样本功能通过。修复后相较原Ramesh真实驱动总能量−0.89%、延时−1.90%；相比原16T A总能量−8.18%、延时−7.31%；相比7.5T 28T总能量−24.82%、最大延时+27.69%。驱动器与输入源取能全部计入，不能仅比较Cell VDD；未宣称真实产品收益。

## 3. 负载和工艺角复核（修复后真实输入驱动，全部56转换、112稳态）

| 条件 | 最大延时 ps | 最慢输出沿 ps | 总能量 fJ/转换 | 不变输出过半电压毛刺 |
|---|---:|---:|---:|---:|
| TT 0.5fF |46.207|36.376|.823269|7|
| TT 1fF |58.303|54.393|.976683|3|
| TT 2fF |81.383|92.624|1.273978|0|
| FF 1fF |48.757|43.220|1.042452|4|
| SS 1fF |70.426|69.247|.925974|3|

全部112稳态样本通过。较大负载仍显著拉慢输出沿；低负载下出现更多毛刺，问题仍需在实际压缩树中测传播、驱动、功耗，不能认为已完整替代静态28T。后续重点：同实际负载的多级压缩树、输出驱动调整及全PVT，而非重做整个版图。

## 4. 复现与展示
复现包保留原始及两次中间、最终真实GDS/CDL、route graph、DRC/LVS报告、body-aware tap fixture、实际PEX SPICE、测量JSON、仿真脚本和回放补丁。重跑须恢复EXP006/007公开验证deck、KLayout0.30.14、ASAP7模型/OSDI；restore_rc.sh 的初次www主机返回503，经klayout.org官方同包下载恢复，SHA256已核对：7a9ce3a5001894dc6a4bd61057b7cf8f95e76152e0e754d2c4cf7fa8bcc4ddf0。图按ISSCC风格，细金属仅是显示处理，半透明真实占位保留了真实GDS形状。


[实际版图 KLayout原图](figures/Ramesh-after-native.png) · [细金属版图示意](Ramesh16T_DRC0_layout.png) · [SVG](Ramesh16T_DRC0_layout.svg) · [源码/GDS/RC/实测复现包](EXP009-Ramesh16T-DRC0-artifacts.tar.gz)
SHA256: 4ed1f64894e817aae097650875f10921f80da1e7b57d8d91819c7c4ad278626c

## 5. 公开仓库复现入口

从本实验目录，先安装 Python NumPy、Matplotlib（依赖已公开），再运行：
```bash
bash run.sh prepare
bash run.sh simulate fa16_fixed tt 1
bash run.sh simulate std75t tt 1
```
[run.sh](run.sh) 解包真实 GDS/PEX 和测量，使用 [src/](src/) 中可编辑的源文件覆盖归档快照；默认工作目录 .run/ 不污染历史数据。依赖安装从公开来源下载并校验 ngspice、OpenVAF 和 CMC，不发布第三方工具或工艺库本体。归档中的旧日志/已生成 deck 路径改为占位符，需要由脚本重新生成；数字、GDS、CDL 和提取 RC 未改。原始布局阶段脚本见 src/layout、src/initial，公开验证deck下载见 src/layout/bootstrap_validator.sh。完整新环境安装与从头重建未重新执行，**公开导出的实际 PEX 仿真已复跑：fa16_fixed TT1fF 0错误、58.303273ps、0.976683fJ、3毛刺，与存档一致**（使用已恢复的公开模型）。
