# EXP017｜ISSCC 12T 的 14T 恢复式 FA：真实 GDS、DRC/LVS、全摆幅与 RC 后仿

> **所属论文/技术路线：** [查看论文思路、版本与实验汇总](../../topics/fa-papers/fa-dimc.md)
>
> **逻辑版本：** `FA-DIMC/V2` · 14T恢复型；真实RC、严格全摆幅通过，混合极性 · [专题版本台账](../../topics/standard-cell-fa.md)。历史候选尚未按“Cell内部禁止M3及以上”新硬约束完成验收。
>
> EXP编号与原始报告、实验产物保持不变；逻辑V版本用于追踪设计变化。

2026-12-30。**本次实验完成 14T 真实标准行版图及 RC 后仿；修复摆幅有效，但暂不适合替代新16T。** 公开 ASAP7 RVT 预测工艺、2Fin，独立开发。不是原文 28nm 工艺复刻，也不是商业签核。

## 1. 目标与拓扑

承接 [EXP013](../EXP013-ISSCC12T/README.md)：[ISSCC 2022 DIMC](https://doi.org/10.1109/ISSCC42614.2022.9731659) 的原始12T依靠单管 pass gate 实现 Sum，实际 ASAP7 RC 后仿在1fF负载出现 59/112 稳态样本未达到90/10全摆幅。按[同一作者专利 US20230266943A1 Fig.6](https://patents.google.com/patent/US20230266943A1/en) 的普通 A/B 输入拓扑，增加一个 2Fin CMOS inverter 恢复 Sum。14个器件=7P+7N；原弱摆幅节点改名 SX，驱动输出恢复反相器。

**输出极性注意：本次 14T 是 SN/CO（反相 Sum、正相 Carry），不是与正相 S/CO 完全等效的可直接替换 Cell。** GDS 中标签 S 沿用源实验命名，含义为 SN；脚本中旧 cell 名 ISSCC12T 也仅为兼容原始生成器，CDL 和独立 LVS 均为实际14器件。未对 Fig.7 互补 A/B 的14T完成真实版图；其前仿结果不混入当前真实RC排名。

## 2. 实际布局与开源验证

基于EXP013已有12T扩散共享路径，保留实际 P/N 共栅的六列器件网络，尝试将新增恢复反相器置于左/右侧、源漏两个方向、宽度余量，并对物理端口执行多层布线搜索。30个实际GDS均完成独立DRC/LVS，30/30 LVS匹配；20个候选仅剩2项tap规则，其他为局部via/金属几何冲突。选中 17-site v17s173004（不是数学最优证明）。

| 实现 | 名义宽×高 nm | 面积 µm² | Fin | 内部几何 DRC | tap DRC | LVS | 真实提取线 C / 线电阻数 |
|---|---:|---:|---:|---:|---:|---|---|
| 14T 单元 | 918×270 | .24786 | 2 | 0 | 2 | match | .6332fF / 155 |
| 14T+相邻实体2-site tap | 1026×270 | .27702 | 2 | 0 | 0 | body-aware match | .6436fF / 259 |

带tap fixture 由独立实体 ASAP7 tap 几何适配7.5T行高并扁平化进行 body-aware LVS，不是文字标签虚构连接。Tap可能在阵列共享，不计入单Cell面积；尚未验证标准库pin access、任意相邻组合、全芯片签核。

| 真实 KLayout 原始截图 | 同一GDS细金属示意（非实际线宽） | 带实体 tap 的真实版图 |
|:---:|:---:|:---:|
| <a href="figures/14T-native.png"><img src="figures/14T-native.png" width="240"></a> | <a href="figures/14T-thinmetal.png"><img src="figures/14T-thinmetal.png" width="240"></a> | <a href="figures/14T-tap-native.png"><img src="figures/14T-tap-native.png" width="240"></a> |

[细金属示意 SVG](figures/14T-thinmetal.svg)。细金属仅用于显示，淡轮廓保留真实金属足迹。

## 3. 等口径 RC 后仿

KLayout 0.30.14、公开ASAP7 deck；ngspice44.2、BSIM-CMG107、RVT TT 0.7V、25°C。两输出各1fF，完全相同实际两级2Fin INV输入驱动、20ps输入沿。统一56有向转换/112稳定样本、64个预期变化输出弧、300ps窗口、0.5ps步长、Gear method/rshunt=1e12/单线程。能量包括 Cell VDD、前级及输入源供能，传输门不能只看自身 VDD。

| Cell | 输出极性 | 名义面积 µm²* | 90/10 摆幅失败样本/112 | 延时 ps | 总能量 fJ/转换 | 最慢有效输出沿 ps | 毛刺 |
|---|---|---:|---:|---:|---:|---:|---:|
| 原12T +tap RC (EXP013) | S/CO | .20412 | **59** | 153.90 | .88983 | 98.10** | 4 |
| 14T独立RC | SN/CO | .24786 | 0 | 138.28 | 1.00169 | 92.15 | 3 |
| **14T+tap RC** | SN/CO | .24786 | **0** | **138.28** | **1.00169** | **92.15** | 3 |
| Ramesh 16T RC | S/CO | .23328 | 0 | 58.31 | .97674 | 54.38 | 3 |
| 原库7.5T 单24T RC | SN/CON | .20412 | 0 | 51.00 | 1.16873 | 36.28 | 6 |
| 24T+2INV 三Cell RC | S/CO | .29160 | 0 | 45.69 | 1.29907 | 13.28 | 0 |

*名义面积不含tap、走线或输入driver；单24T为3Fin，14T/16T为2Fin，不同极性、行高及Fin数量不能当成严格等功能面积排名。**12T未达全摆幅时，此值只包括找到双阈交叉的有效子集。

- 14T tap TT1fF 实际 112/112 全幅通过，并找到64/64输出弧。SN 高最小0.69715V、低最大0.00158V，CO 高最小0.69897V、低最大0.00045V；恢复器确实解决弱摆幅。Cell VDD/前级输入供能分别0.43336/0.56833fJ。
- 与原12T相比修复了全幅，但能量增加约12.57%；不能将未通过全幅的12T直接视为可用低功耗基准。
- 与现有新16T相比，能量约高2.56%，最坏延时约增加137.13%，名义面积增加6.25%。虽然比反相24T少约14.29%能量，但两者输出极性不同。**新16T仍优先进入算链 P&R。** 14T的主要问题是弱 pass gate 内部节点驱动恢复器及较慢输出沿；未证明可以通过更紧凑布局解决。

![真实 RC 测量横向对照（红色为未通过严格摆幅的12T）](figures/14T-RC-comparison.png)

![实际导出波形：000 到 001，输出 SN/CO](figures/14T-waveform.png)

## 4. 负载与 PVT

以下同一物理 tap fixture，每组112个稳定样本全部通过90/10，64个有效输出弧。

| 条件 | 总能量 fJ/转换 | 最差延时 ps | 最慢输出沿 ps | 毛刺 |
|---|---:|---:|---:|---:|
| TT 0.5fF | .84957 |114.66|68.29|8|
| TT 1fF |1.00169|138.28|92.15|3|
| TT 2fF |1.29727|173.45|140.82|2|
| FF 1fF |1.08009|113.62|75.16|3|
| SS 1fF |.93973|171.86|113.83|3|

结果显示负载增加后延时和输出沿进一步恶化；该混合极性14T不是同功能等速的库替换方案。后续若再探索，应对弱节点拓扑和驱动恢复器设计进行联合调整，再按等功能树级完整P&R/PEX验证，不建议仅继续盲目缩宽。

## 5. 文件与复现

[TT 1fF 对照原始 CSV](TT1fF.csv) · [实际负载/PVT CSV](load-pvt.csv) · [实际波形 CSV](14T-transition-waveform.csv)。

[下载完整复现档案](EXP017-fa14-restored-artifacts.tar.gz)（148391 bytes，83 entries，SHA256：`6c2995a56a2b82942f5cd596b3b39473bcb37513b826a52a212e34566c3a8ce9`）：真实选定GDS/CDL、实体tap、实际DRC/LVS/PEX、全部测量JSON、全部6轮生成SPICE deck与日志、布局和测试脚本、候选搜索/验证记录及重跑步骤 REPLAY.md。旧机器实际生成的 SPICE deck 路径换为占位符，源代码重新生成；未将完整15MB/轮波形或PDK/工具本体入库。

## 6. 公开复现与可修改源码

- [运行说明](src/replay/REPLAY.md) · [布局搜索](src/replay/layout/study14.py) · [单元生成器](src/replay/layout/gen_fa270.py) · [DRC/LVS/PEX](src/replay/layout/validate_final.sh) · [SPICE测试](src/replay/simulate_fa14.py)。
- 源码目录便于浏览；完整归档含相同脚本、实际 GDS/CDL/RC、数据及输入依赖。请解包后按 REPLAY.md 配置公开 validator / SPICE 环境使用。发布版已清除本地绝对路径，并可通过公开工具/模型链接安装；完整流程未在另一台全新机器独立回归。论文原图通过来源链接查看。

[返回实验室总览](../../README.md) · [EXP013 原12T](../EXP013-ISSCC12T/README.md) · [EXP009 新16T/24T基准](../EXP009-Ramesh16T-DRC0/README.md)
