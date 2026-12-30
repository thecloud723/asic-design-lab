# EXP012｜ISEDA 2025 多行标准单元布局：独立算法实验

> **所属论文/技术路线：** [查看论文思路、版本与实验汇总](../../topics/fa-papers/lay-iseda25.md)
>
> **逻辑版本：** `LAY-ISEDA25/V1、V2a、V2b、V3` · V1布局方法、V2a 9-site候选、V2b 10-site候选、V3局部修复 · [专题版本台账](../../topics/standard-cell-fa.md)。历史候选尚未按“Cell内部禁止M3及以上”新硬约束完成验收。
>
> EXP编号与原始报告、实验产物保持不变；逻辑V版本用于追踪设计变化。

2026-12-29，独立 ASAP7 实验。

**目标**：验证分行、共栅及布线联合搜索对标准单元面积和互连的影响。

**原始资料**：[Multi-Row Standard Cell Layout Synthesis with Enhanced Scalability (ISEDA 2025)](https://yibolin.com/publications/papers/CELL_ISEDA2025_Guo.pdf)。工业库和原作者专用代码未获得，以下是自主实现，不是原论文工具的复跑。

## 方法与实测

作者方法：连通性/分支聚类→Z3最小最大行宽和跨行span→Euler扩散路径/DDB→模拟退火共栅、HPWL→A*布线与进化重布。独立实验扩展到不等P/N分行，28,322种行划分，5,176种合法排列组合；HPWL代理最优2,835nm对A 3,195nm减少11.27%。
实际生成262 GDS，56个DRC/LVS全通过LVS：9-site面积0.209952µm²（−10%），21 DRC（含tap），线C1.011fF（+19%）；10-site最佳15 DRC、.9397fF（+10.6%）。不优于旧A。说明仅以面积、HPWL为目标不够，必须将DRC和RC纳入搜索。[复现核心包](ISEDA25-multirow-independent-FA-artifacts.tar.gz)


| 9-site实际版图 | 10-site实际版图 |
| :---: | :---: |
| <a href="figures/ISEDA25-9site.png"><img src="figures/ISEDA25-9site.png" alt="9-site实际版图" width="345"></a> | <a href="figures/ISEDA25-10site.png"><img src="figures/ISEDA25-10site.png" alt="10-site实际版图" width="345"></a> |



## 2026-12-29 晚：DRC/RC 驱动局部布线修正

**新结果：10-site 保持原晶体管布局和面积，DRC 由15→9（带实体tap拼接7）；真实RC后仿112/112稳定样本通过。** 9-site 的面积优势仍在，但本轮未降低其21项DRC标记。该方案仍不优于旧16T A和Ramesh新16T。

### 1. 过程

- 依据原GDS、CDL、种子和布线程序恢复两份候选路由图；真实GDS几何区域XOR与存档逐层吻合。第一轮整套重新布线生成24个候选并独立DRC/LVS，最佳29项DRC（不优于原存档），说明单靠代理规则即使更严格也不一定改善真实规则。
- 从实际DRC报告定位 V2、V3、M3、M4 的冲突位置及涉及的网；固定原来布局，按受影响信号尝试局部rip-up。生成41个局部候选；去除重复路由后30个独立DRC测试。对M3平移尝试1个实际GDS（17项DRC）。两种修正单独取得13项及11项DRC。
- 将不重叠的A、H、CI布线修正合并为5个真实GDS，再逐个真实DRC。两个合并版本均达到9项。选择线C较低的 v10s6100000o0f0p80r0m2e14.5_fixed；独立LVS匹配，提取线电容0.9356fF与102段电阻。
- 对最终GDS的100/1/2/7/10/11/12/13/16/17/18/88/19/21层执行区域XOR，全部无几何变动（边界、well、Fin、Gate、Active、LIG、LISD、SDT、M1/V1）。仅M2及以上布线变化。FA宽540nm、高432nm、名义面积0.23328µm²不变。
- 采用EXP008中实际公开6T tap修复版，在两行右侧拼接两个镜像tap；实测DRC7，不再有ACTIVE.LUP.1。此fixture仅做DRC，尚未测body-aware LVS，不能宣称签核。独立cell的LVS/RC通过。
- 9-site基线单独提取了完整RC（线C1.011fF、89段电阻），10-site基线亦提取了RC；并与最终修正后进行同条件全序列SPICE。此前只有电容，没有真实延时和能量。

|实际版图|面积 µm²|独立cell DRC|内部几何|LVS|线C fF|线电阻数|
|---|---:|---:|---:|---|---:|---:|
|9-site 基线|0.209952|21|19|通过|1.011|89|
|10-site 基线|0.23328|15|13|通过|.9397|102|
|10-site 局部H、CI修正|0.23328|11|9|见局部合并候选|.9324*|102*|
|10-site A、H、CI合并（选定）|0.23328|9|7|通过|.9356|102|
|10-site 合并另一种|0.23328|9|7|通过|.9383|102|

*局部11项候选的0.9324/102为同DRC另一variant v10s4400501 的实测，最终合并版本使用 v10s4400504，不能把前者电容归给后者。独立15→9主要减少4项M4及2项V2；剩4 V2.S.2、2 M3.S.6、1 V3.S.1、2 ACTIVE.LUP.1。

### 2. 真实版图与版图示意

以下为最终选择的10-site、540×432nm、2Fin双行真实GDS。

| 10-site修复实际版图 | 同一GDS细金属示意 |
| :---: | :---: |
| <a href="figures/ISEDA25-10site-refined-native.png"><img src="figures/ISEDA25-10site-refined-native.png" alt="10-site修复实际版图" width="345"></a> | <a href="figures/ISEDA25-10site-refined-schematic.png"><img src="figures/ISEDA25-10site-refined-schematic.png" alt="同一GDS细金属示意" width="345"></a> |


### 3. 真实RC后仿与PPA对照

KLayout0.30.14 RC PEX，ngspice44.2、TT RVT 0.7V、25°C，20ps输入沿，每输出1fF，三输入使用同一物理2Fin两级反相驱动。56次定向转换及112稳态检查，300ps窗口，0.5ps输出步长；所有三种EXP012样本及64个有效输出转换全部通过，参考A/new16T使用EXP007/009同口径实测值。驱动与输入取能都计入总能量。最早两基线确为实际完整RC后仿而非电容估算。最终修正版以单线程执行，避免多任务并行时ngspice超额线程占用，未改变仿真方法及窗口。

|方案|名义面积 µm²|总能量 fJ/转换|最差延时 ps|最慢沿 ps|不变输出毛刺|
|---|---:|---:|---:|---:|---:|
|EXP006 A|0.23328|1.063713|62.903|58.028|10|
|EXP009 Ramesh修复后|0.23328|.976683|58.303|54.393|3|
|9-site 基线|0.209952|1.114431|65.238|59.001|11|
|10-site 基线|0.23328|1.090714|65.840|60.827|10|
|10-site 修正后|0.23328|1.089098|65.652|60.709|10|

10-site从原基线到修正版：DRC −40%，线C −0.44%，总能量 −0.15%，最差延时 −0.29%，面积不变。相比A虽拥有相同9项独立DRC，但线C高10.1%、总能量高2.39%、延时高4.37%。9-site虽然节省10%名义面积，其能量比A高4.77%、延时高3.71%，还存在19个内部DRC。因此原论文行分配/HPWL代理指标仅可用于预筛，不能代替DRC、真实RC和功耗验证。

![真实DRC、RC、能量、延时横向对照](figures/ISEDA25-refinement-comparison.png)

![修正后最慢S输出弧000→010，实际RC SPICE波形，与旧10-site同条件对照](figures/ISEDA25-refinement-waveform.png)

[完整实测CSV](figures/ISEDA25-refinement-data.csv) · [GDS、CDL、路由图、真实DRC/LVS/RC、仿真记录、搜索脚本复现包](ISEDA25-DRC-RC-refinement-artifacts.tar.gz) · SHA256 `d1b8964fc5fb1fb628330f646959fba6cdf64f65a2fab1867092476f06678f03`

## 下一步

当前旧A或Ramesh新16T仍比多行寻优的候选更优；下一步重点是把pin access、实际DRC、RC、功耗联合评分融入标准单元/乘加算链的布局搜索，而不是单纯最小化HPWL。该实验已完成本轮固定布局DRC优化与真实RC后仿，仍有7项内部几何违例，不能签核。

[返回实验室总览](../../README.md) · [论文复现及横向数据汇总](../../topics/standard-cell-fa.md)


## 公开复现与可修改源码

- [initial 阶段源码目录](src/initial/)
- [refinement 阶段源码目录](src/refinement/)

按相应归档的运行说明在已安装依赖的独立目录解包，源码目录是同一批脚本的便于浏览副本，不是独立于归档的一键流程。公开版本移除了本地绝对路径；按实际解包位置配置 `FA_SPICE_ENV`、`EXP009_POST`、`ASAP7_VALIDATOR`、`ASAP7_LAYER_PROPS`、`ASAP7_TAP_GDS` 中脚本实际所需的变量。存档是已执行实验的测量与中间件；公开移植后的整套流程尚未在全新机器端到端重跑。作者原始图通过上方来源链接查看。

| 公开归档 | SHA256 |
|---|---|
| [ISEDA25-multirow-independent-FA-artifacts.tar.gz](ISEDA25-multirow-independent-FA-artifacts.tar.gz) | `e37b0d501e6f81c2efa337918710f1994f433a22edd5864050cf67e22b798461` |
| [ISEDA25-DRC-RC-refinement-artifacts.tar.gz](ISEDA25-DRC-RC-refinement-artifacts.tar.gz) | `d1b8964fc5fb1fb628330f646959fba6cdf64f65a2fab1867092476f06678f03` |

