# EXP010｜iCAST 2025 26T FA：连续扩散布局、驱动能力与 RC 后仿

> **所属论文/技术路线：** [查看论文思路、版本与实验汇总](../../topics/fa-papers/fa-icast26.md)
>
> **逻辑版本：** `FA-ICAST26/V1a、V1b、V2a、V2b` · V1a 7.5T、V1b 9T基线；V2a 9T修复、V2b 7.5T修复 · [专题版本台账](../../topics/standard-cell-fa.md)。历史候选尚未按“Cell内部禁止M3及以上”新硬约束完成验收。
>
> EXP编号与原始报告、实验产物保持不变；逻辑V版本用于追踪设计变化。

2026-12-29，独立 ASAP7 实验（原论文为 TSMC 16nm 1P9M，不是原工艺复现）。

**目标**：验证连续 OD、对称静态 CMOS 与并联驱动器件对面积、输出沿及功耗的影响。

**原始资料**：[IEEE 论文](https://doi.org/10.1109/ICAST68191.2025.11300211)（stamp 未取得PDF）；[同作者学位论文全文、实际原理图和版图 Fig.4.2/4.3/5.3](https://ir.lib.cyut.edu.tw/bitstream/310901800/45592/1/114CYUT0652005-002.pdf)，[机构库记录](https://ir.lib.cyut.edu.tw/handle/310901800/45592)。

## 设计、仿真与结果

作者16nm工艺标记26T（短接器件与并联双驱动计数有差异）。相对于原桥式结构的4个OD区域，论文设计使用连续OD路径。作者表中0.8V、50MHz：新面积归一1.00，carry 48.8ps/135.7nW；28T面积1.28，44.33ps/147.5nW；16T-1992面积1.33，84.68ps/207.4nW。相对28T，作者面积减少约22%，功耗低8%，carry约慢10%；不要把最大PPA倍数当成相对28T的收益。

ASAP7独立实现：共栅16列、18site 972nm宽，7.5T高度270nm面积0.26244µm²，10 DRC含tap；9T高度324nm面积0.314928µm²，3 DRC含tap；LVS匹配。6T单行在所试120个种子未找到合法路由，不代表数学无解。另有双6T 12-site（648×432nm，0.279936µm²）实际LVS通过、33项DRC，未PEX。

前仿三方案统一2Fin真实二级输入驱动、Euler序列56转换/57稳态，0.7V TT、各1fF：28T输出x2（物理32）44.93ps/1.0321fJ/11.70ps输出沿/0毛刺；论文26T物理32 51.40ps/1.0636fJ/11.79ps/3毛刺；旧16T 52.54ps/.8551fJ/51.94ps/9毛刺。实际RC重跑同Euler条件：

| 版本 | 最差ps | 总fJ | 最慢输出沿ps | 毛刺 |
|---|---:|---:|---:|---:|
| 旧16T A |62.60|1.04734|58.43|10|
| 26T 7.5T |61.19|1.19492|12.85|3|
| 26T 9T |59.48|1.18116|12.64|3|
| 原库28T 7.5T |45.39|1.27308|13.53|0|

全部57样本通过。代价：新26T相对旧16T能量高12.8–14.1%，但输出沿改善约78%；相对原库28T（3Fin）能量低约6–7%，延时更长。7.5T18site相对原库28T面积低10%；9T更大。非相同工艺、Fin和物理布局，不能直接把作者TSMC收益迁移为ASAP7或产品收益。适合考察规则扩散与输出恢复，不是当前最省能量的FA。[复现核心包](iCAST2025-FA-core.tar.gz)


**实际版图（KLayout原始截图）**

| 7.5T 实际版图 | 9T 实际版图 | 双6T 实际版图 |
| :---: | :---: | :---: |
| <a href="figures/iCAST2025-7p5T-native.png"><img src="figures/iCAST2025-7p5T-native.png" alt="7.5T 实际版图" width="240"></a> | <a href="figures/iCAST2025-9T-native.png"><img src="figures/iCAST2025-9T-native.png" alt="9T 实际版图" width="240"></a> | <a href="figures/iCAST2025-double6T-native.png"><img src="figures/iCAST2025-double6T-native.png" alt="双6T 实际版图" width="240"></a> |


**同一批GDS的配色版图示意**

![iCAST 26T独立ASAP7三种布局示意](figures/iCAST2025-layouts.png)

![iCAST 26T同序列真实 RC 数据](figures/iCAST2025-RC-comparison.png)

作者 TSMC 原图见[学位论文 PDF Fig.4.2/4.3/5.3](https://ir.lib.cyut.edu.tw/bitstream/310901800/45592/1/114CYUT0652005-002.pdf)；并非这里的 ASAP7 GDS。

## 21:58 追加：固定面积 DRC 修复及后仿复核

**结果：9T 内部几何 DRC 清零，实际 2-site TAP 拼接后开源 deck DRC=0、body-aware LVS 匹配，保持 18-site FA 版图面积不变。7.5T 同面积由10项 DRC 降至4项，但仍待修2项内部规则。**

### 版图与验证

固定晶体管排序及物理列，保持 P/N 各连续扩散、16个共栅列。对旧版与选中版本的边界、NWell、Fin、Gate/GCUT、Active、P/N Select、LIG/LISD/V0/SDT/M1/V1 做独立 GDS Region XOR，全部为0。仅重布 M2 及以上，不增加单元宽。9T 批量生成并完成58个实际 GDS DRC；7.5T 原约束完成13个 DRC、增强约束完成20个、定位约束完成7个；两轮过强约束各120种子均未找到路径（不等于数学无解），余下候选未验证即停。9T 共找到5个仅tap标记的候选，其中4个已完成LVS、RC提取；3个实际TT SPICE完成，其他不视作已通过。

| 真实GDS | Width×Height (nm) | 名义 Cell面积 (µm²) | 独立DRC | 物理tap夹具DRC | LVS/RC |
|---|---:|---:|---|---|---|
| 9T 原 seed19000 |972×324|.314928|3：M3.S.6 + 2tap|未做|匹配/已测|
| **9T seed19022 重布线** |972×324|.314928|2：仅ACTIVE.LUP.1|**0**（夹具1080×324=.349920µm²）|单Cell及body=true夹具均匹配/均后仿|
| 9T seed19035 |972×324|.314928|2：仅tap|**0**|单Cell及夹具均匹配/单Cell后仿通过，夹具RC仿真中止|
| 9T seed19044 |972×324|.314928|2：仅tap|未做|匹配/后仿通过|
| 7.5T 原 seed19000 |972×270|.262440|10（8几何+2tap）|未做|匹配/已测|
| **7.5T seed23023** |972×270|.262440|4（M3.S.6、V2.S.1、2tap）|2几何，body-aware LVS失败|独立Cell LVS匹配/实际RC后仿通过；tap夹具不验收|

tap 采用此前开源6T验证过的2-site实体形状，按行高适配，增加实际 p+ substrate 和 n+ well contact 至电源轨。9T 夹具计入该试验的2-site 共享tap额外面积，不计入名义FA面积；实际阵列的tap共享需另证。独立Cell仍有2项上下文tap规则，不宣称单独GDS DRC0。7.5T TAP夹具虽消除两项上下文DRC，body-aware LVS不匹配，说明行高适配仍有问题，不把它当作已验证结果。

**实际 KLayout 原始版图（未调整金属宽及图层颜色）**

| 9T 原始截图 | 9T + 实体Tap | 同一GDS细金属示意 |
| :---: | :---: | :---: |
| <a href="figures/iCAST2025-9T-fixed-native.png"><img src="figures/iCAST2025-9T-fixed-native.png" alt="9T 原始截图" width="240"></a> | <a href="figures/iCAST2025-9T-tap-native.png"><img src="figures/iCAST2025-9T-tap-native.png" alt="9T + 实体Tap" width="240"></a> | <a href="figures/iCAST2025-9T-fixed-schematic.png"><img src="figures/iCAST2025-9T-fixed-schematic.png" alt="同一GDS细金属示意" width="240"></a> |


[9T 示意 SVG](figures/iCAST2025-9T-fixed-schematic.svg)

**7.5T 仍有2项内部DRC的真实候选**

| 7.5T 原始截图 | 同一GDS细金属示意 |
| :---: | :---: |
| <a href="figures/iCAST2025-7p5T-4DRC-native.png"><img src="figures/iCAST2025-7p5T-4DRC-native.png" alt="7.5T 原始截图" width="345"></a> | <a href="figures/iCAST2025-7p5T-4DRC-schematic.png"><img src="figures/iCAST2025-7p5T-4DRC-schematic.png" alt="同一GDS细金属示意" width="345"></a> |


[7.5T 示意 SVG](figures/iCAST2025-7p5T-4DRC-schematic.svg)

### 同口径真实 RC 后仿

KLayout 0.30.14 导出实际分布 R/C，ngspice44.2、公开 ASAP7 BSIM-CMG、RVT 0.7V、25°C、20ps名义输入沿、56次有向 Euler转换/57稳定样本、150ps间隔、同2Fin二级真实输入驱动、每输出1fF。原9T复跑与早前结果完全一致；全部以下已完成仿真57个稳态全部通过、64条输出转换。总能量包含Cell VDD、输入源与前级驱动供能，不与EXP009的300ps测序直接比较绝对值。

| 名称 | 线C fF | wire R数 | 最差延时 ps | 总能量 fJ/转换 | 最慢输出沿 ps | 毛刺 |
|---|---:|---:|---:|---:|---:|---:|
| 9T 原版 |.7664|334|59.476|1.181162|12.636|3|
| **9T seed19022（内几何0）** |.8169|334|59.667|1.186995|12.642|3|
| **9T seed19022 + 实体tap（DRC0、body LVS通过）** |.8273|581|59.655|1.186297|12.696|3|
| 9T seed19035（内几何0） |.8005|334|59.160|1.182484|12.594|3|
| 9T seed19044（内几何0） |.7966|334|59.398|1.184052|12.608|3|
| 7.5T 原版 | — | — |61.187|1.194922|12.85|3|
| 7.5T seed23023（2内部DRC待修） |.8292|334|60.345|1.196138|12.839|3|

9T seed19022 相对同9T原版延时 +0.32%、总能量 +0.49%，几何面积相同，因此 DRC修复基本未伤害原性能；实际tap fixture后仿仍稳定。seed19035 单Cell性能略优，但其tap仿真未完成；保留seed19022作为完整PVT验证的主候选。7.5T 延时−1.38%、总能量+0.10%，仍待几何修复和body-aware fixture验证。与同Euler历史正相24T+2INV相比，已验证9T fixture总能量低约6.8%、延时高约31.4%，名义Cell面积更大（不同Fin及复合Cell口径），不能宣称普遍优于库FA。相较旧16T，9T输出沿更快，但能量更高。

**9T seed19022 负载/工艺角补测（均57/57稳态通过）**

| 条件 | 最差延时 ps | 总能量 fJ | 最慢输出沿 ps | 毛刺 |
|---|---:|---:|---:|---:|
| TT 0.5fF |57.473|1.032575|9.396|4|
| TT 1fF |59.667|1.186995|12.642|3|
| TT 2fF |63.100|1.488165|18.936|2|
| FF 1fF |52.701|1.293374|10.684|4|
| SS 1fF |69.336|1.106731|15.153|2|

![真实 DRC 及 RC 测量、负载曲线](figures/iCAST2025-9T-fixed-RC.png)

[完整测量 CSV](drcfix_measurements.csv) · [新DRC修复复现包（GDS、CDL、DRC/LVS报告、RC提取、仿真JSON、脚本与检查日志）](EXP010-26T-DRCfix-artifacts.tar.gz)。复现包 SHA256：`3f105508e0934305cefd117b05471099be3d6d25ccfc50681538198f36f179a1`。10组已完成真实SPICE测量，包含原9T复跑；中止的候选不列为通过。全部仍只是公开预测工艺及独立开放验证deck，不是商业签核。脚本的验证步骤分别实际执行；整合的一键重放脚本未做全新环境端到端回归。

## 后续

9T 主候选已有内部几何DRC0及实体tap夹具DRC0/body LVS，完成TT、负载及FF/SS后仿；继续在多级压缩树中评价驱动、功耗和毛刺。7.5T先修正剩余M3.S.6、V2.S.1并完成body-aware tap验证；双6T仍未PEX。在本次同测序下26T是输出沿好但能量/面积未占优的备选，不以管数或单一指标作结论。

[返回实验室总览](../../README.md) · [论文复现及横向数据汇总](../../topics/standard-cell-fa.md)


## 公开复现与可修改源码

- [refinement 阶段源码目录](src/refinement/)
- [initial 阶段源码目录](src/initial/)

按相应归档的运行说明在已安装依赖的独立目录解包，源码目录是同一批脚本的便于浏览副本，不是独立于归档的一键流程。公开版本移除了本地绝对路径；按实际解包位置配置 `FA_SPICE_ENV`、`EXP009_POST`、`ASAP7_VALIDATOR`、`ASAP7_LAYER_PROPS`、`ASAP7_TAP_GDS` 中脚本实际所需的变量。存档是已执行实验的测量与中间件；公开移植后的整套流程尚未在全新机器端到端重跑。作者原始图通过上方来源链接查看。

| 公开归档 | SHA256 |
|---|---|
| [EXP010-26T-DRCfix-artifacts.tar.gz](EXP010-26T-DRCfix-artifacts.tar.gz) | `3f105508e0934305cefd117b05471099be3d6d25ccfc50681538198f36f179a1` |
| [iCAST2025-FA-core.tar.gz](iCAST2025-FA-core.tar.gz) | `3de18a3219379925653c6b137bcb7504ba9fee6219678b552167790385888d79` |

