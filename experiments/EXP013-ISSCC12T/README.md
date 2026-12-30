# EXP013｜ISSCC 2022 12T FA：正相/互补输入、真实标准单元版图及 RC 后仿

> **所属论文/技术路线：** [查看论文思路、版本与实验汇总](../../topics/fa-papers/fa-dimc.md)
>
> **逻辑版本：** `FA-DIMC/V1` · 原12T；后仿全摆幅失败 · [专题版本台账](../../topics/standard-cell-fa.md)。历史候选尚未按“Cell内部禁止M3及以上”新硬约束完成验收。
>
> EXP编号与原始报告、实验产物保持不变；逻辑V版本用于追踪设计变化。

2026-12-29。采用公开 ASAP7 RVT（预测工艺），不宣称原论文 28nm 工艺复刻或商业签核。

**结论：12T 原始电路在 ASAP7 有明显 Vt-drop，低管数不等于可直接替换标准全摆幅 FA。** 找到 756×270nm、14-site、2Fin 实际版图，独立 cell 内部几何 DRC=0（仍有2个 tap 规则）；相邻 2-site 实体 tap 拼接开源 DRC=0，body-aware LVS 匹配，实际 RC 后仿完成。相同物理前级 1fF 负载下，12T 的 S/CO 在 50% 判据 112/112 正确，但 90/10 摆幅判据 59/112 不通过，延时远大于已修复 Ramesh16T；能量偏低不是等价低功耗收益。

## 1. 原始资料、拓扑与真值验证

- [Wang 等 ISSCC 2022，DOI](https://doi.org/10.1109/ISSCC42614.2022.9731659)，[NSF 开放原文](https://par.nsf.gov/servlets/purl/10342205#page=2) Fig.16.1.3；搜索索引可读正文，但本轮 NSF PDF 文件直接获取失败。
- [同一发明人的公开美国专利 US20230266943A1](https://patents.google.com/patent/US20230266943A1/en)，[公开 PDF](https://patentimages.storage.googleapis.com/fe/23/f8/dd0b4cdfae4729/US20230266943A1.pdf) Fig.6、7、8（2023-08-24）。专利原始 Fig.6–8 与论文描述对应，通过上述公开PDF查看；本仓只展示独立实现与测量图。
- [同作者 JSSC 2024 扩展文章](https://doi.org/10.1109/JSSC.2023.3313519) Fig.6(a,b,c)。原论文报告28nm FA面积1.764µm²，工艺不同，不直接与 ASAP7 面积作收益比较。

原始 Fig.6 常规 A/B、Fig.7 互补 A/B、Fig.8 极性级联可从上述专利 PDF 查看。

按图逐管连接（4个 inverter MOS，2个 XNOR 选择 MOS，2个 Sum pass MOS，4个 Carry TG MOS，合计12个）。定义内部节点 X=XNOR(A,B)，Y=NOT(X)=XOR(A,B)。普通输入：A 反相得到 AB；B 选 X（B=0 P 传 AB，B=1 N 传 A）。互补输入变体：物理端口 A/B 接逻辑反相数据，A 通过 inverter 得到正相 AR；Bbar=1 N 传 Abar、Bbar=0 P 传 AR，仍得到 XNOR。S 的两个单 pass gate 由 CI 控制（CI=1 NMOS传 X，CI=0 PMOS传 Y），CO 的两组 transmission gate 由 X/Y 控制（X=1 传 A，Y=1 传 CI），输出正相 S/CO。

TT 0.7V RVT、25°C、2Fin实际两级输入驱动、20ps输入沿、输出各1fF，56 directed 转换/112稳态样本/300ps窗口，原始网表前仿（无 Cell 内金属RC），旧测用普通数值方法。

| 前仿电路 | 50%逻辑失败 | 90/10摆幅失败 | 最差50%延时 ps | 总能量 fJ |
|---|---:|---:|---:|---:|
| Fig6 普通输入 | 0/112 | 57/112 | 142.54 | 0.77389 |
| Fig7 互补 A/B | 0/112 | 56/112 | 167.58 | 0.79515 |

![实际 SPICE 输出电压包络，红色区域为非全摆幅](figures/12T-swing-envelope.png)

节点 S 的弱高、弱低由 pass gate 阈值压降产生；不能因 50% 逻辑判据正确就宣称可可靠驱动下一级。CO使用 TG，通常接近满摆幅。论文自己的设计依赖将反相恢复和下一阶段极性组合运用在完整算链；本次未完成原 Fig.8 整体级联的物理后仿。

## 2. 实际标准单元布局搜索与 DRC/LVS

统一 ASAP7 CPP/site 宽54nm，所有12个 MOS 2Fin。实际枚举 P/N 共栅列位置、Euler diffusion trail、器件左右反向、扩散断点，再跨层布线。

- 6T 单行在本轮试验的24种排列、有限种子下未生成布通候选，不代表无解。
- 7.5T单行 12/13-site 有6项 ACTIVE.S.2A（两个扩散区间要求92nm），部分13-site仅剩内部扩散DRC加tap，继续增加局部扩散断点间距。
- 采用两个空 CPP 相隔（扩散边缘间92nm），形成14–16-site。83个真实布通 GDS（原4、扩大扩散间距77、双6T 2）。已独立检查16个候选，16个 LVS 匹配；14-site 中多份只剩2项 contextual tap 检查。
- 双6T 9-site（486×432nm=0.209952µm²）两个候选 LVS 匹配，分别4/3项DRC（2项tap）。不优于本次选中的7.5T 14-site。
- 最终 v14s30302o0f0p50r1m2e14.5_yang270：756×270nm = 0.20412µm²（与原库7.5T 24T原生反相单元面积相同；2Fin vs 3Fin；不可仅按管数推断面积）。独立 GDS 2项 ACTIVE.LUP.1，内部几何0；LVS匹配。PEX线C=0.6214fF、104个线电阻。
- 右侧拼接实体2-site tap（由已通过独立验证的 ASAP7 6T tap 几何适应7.5T行高），fixture 864×270nm（0.23328µm²），**开源DRC=0、扁平body-aware LVS匹配**；PEX线C=0.6318fF、155个线电阻。Tap可能共享，需实际阵列中复核。

**最终独立 cell KLayout 默认原始配色截图（真实 GDS，不改变线宽）**

| 12T实际截图 | 同一GDS细金属示意 | 12T+Tap实际截图 |
| :---: | :---: | :---: |
| <a href="figures/12T-native.png"><img src="figures/12T-native.png" alt="12T实际截图" width="240"></a> | <a href="figures/12T-thinmetal.png"><img src="figures/12T-thinmetal.png" alt="同一GDS细金属示意" width="240"></a> | <a href="figures/12T-tap-native.png"><img src="figures/12T-tap-native.png" alt="12T+Tap实际截图" width="240"></a> |


[可编辑 SVG](figures/12T-thinmetal.svg)

## 3. 真实 RC 后仿与基准对照

相同TT 0.7V RVT、25°C、1fF/输出、20ps输入沿、同一2Fin真实前级驱动。已采用 Gear+rshunt=1e12 数值条件；8次 Gray共同转换（000→001→011→010→110→111→101→100→000），每转换300ps，9个稳定样本与12个输出弧。

| 方案 | 最差50%延时 ps | 总能量 fJ | 90/10摆幅失效 |
|---|---:|---:|---:|
| 12T独立 GDS RC | 77.34 | .70806 | 5/9 |
| 12T+Tap fixture RC | 77.35 | .70816 | 5/9 |
| 新Ramesh16T RC | 48.71 | .81876 | 0/9 |
| 原库24T (SN/CON) RC | 48.35 | .96721 | 0/9 |
| 24T+2INV正相 RC | 42.94 | 1.14532 | 0/9 |
| 14T恢复反相器 S、仅前仿 | 81.00 | .77854 | 0/9 |

![共同8次转换的真实 RC 短序列测量](figures/12T-short-rc-comparison.png)

进一步完成，与 EXP009 存档的同 Gear、56 directed 转换、112稳定样本、300ps间隔/0.5ps步长、实际前级驱动统一条件。原库裸24T SN/CON与组合24T+2INV（正相）须分别评价。能量均包含所有源及输入驱动，不只 Cell VDD；12T 50%逻辑阈值全部112/112通过且64有效输出弧找到，但严格摆幅失败。

| 方案 | 90/10稳态失败 | 最差50%延时 ps | 总能量 fJ | 最慢输出沿 ps* | 毛刺数 |
|---|---:|---:|---:|---:|---:|
| 12T+Tap fixture RC | **59/112** | 153.90 | .88983 | 98.10 | 4 |
| Ramesh16T RC | 0/112 | 58.31 | .97674 | 54.38 | 3 |
| 原库7.5T 24T反相 RC | 0/112 | 51.00 | 1.16873 | 36.28 | 6 |
| 24T+2INV正相组合 RC | 0/112 | 45.69 | 1.29907 | 13.28 | 0 |
| 14T普通输入、S反相恢复，**前仿** | 0/112 | 114.88 | .86404 | 79.67 | 2 |
| 14T互补 A/B、S反相恢复，**前仿** | 0/112 | 107.81 | .86423 | 112.54 | 0 |

*12T的许多转换未达到10/90电压，因此该输出沿数值仅表示找到两个阈值交叉的有效子集，并不代表完整输出沿合格。12T 的 S 高电压最小0.438V，S低电压最大0.276V；两者均在阈值区间内，必须恢复全摆幅。前三个标准基线值来自EXP009的同Gear真实RC档案，短Gray已独立重跑对齐；14T前仿与RC不可公平混排。14T是从12T添加一个2Fin CMOS inverter（S→SN），此处输出混合极性 SN/CO，只能配合下一阶段极性设计；并非原始12T Cell的完整功能替代。当前未完成14T版图/PEX/多级算链。

![完整56次统一转换的实测结果；红柱表示严格功能失败，灰色是前仿](figures/12T-full-rc-comparison.png)

**后续更新（2026-12-30）：** [EXP017 的真实 14T 恢复布局及 RC](../EXP017-fa14-restored/README.md) 已完成。恢复全摆幅，但输出混合 SN/CO 极性，且延时显著劣于新16T。以下保留本实验当时的结论。

## 4. 结论与下阶段

- 12T实际降低器件数量，但在当前已通过开源几何DRC的14-site设计中名义面积未低于原库24T，且弱输出使其不能作为相同功能的低功耗Cell。
- 14T反相恢复前仿112/112稳定通过，CO/SN极性保留给下一阶段，可在后续固定布局和多级压缩树设计中比较恢复开销、延迟和摆幅。是否采用还需要同RC与同等功能的算链测试。对12T本次只完成普通输入 Fig.6 的实际布图及PEX；互补输入 Fig.7 已完成晶体管网表前仿。公开底层刻蚀约束与28nm原工艺不同，非商业工艺签核，不声称论文面的收益已复现。

## 5. 复现文件

[实际GDS/DRC/LVS/PEX、两个拓扑SPICE、实际输入驱动基准、布局脚本、全部实测JSON/数据、日志、工具恢复说明](ISSCC12T-EXP013-artifacts.tar.gz)，SHA256 `068af5ec6ca640adb5a27385a52e03d2061c2fcb6468f89a53e674e9fda29851`。原始 full waveform 可由已保存仿真脚本生成，压缩包记录实际稳定样本与选取的波形区段；未保存每轮15MB全波形。只包含公开工具、预测工艺与独立布局数据，

[实验室总览](../../README.md)｜[论文复现与横向汇总](../../topics/standard-cell-fa.md)


## 公开复现与可修改源码

- [replay 阶段源码目录](src/replay/)

按相应归档的运行说明在已安装依赖的独立目录解包，源码目录是同一批脚本的便于浏览副本，不是独立于归档的一键流程。公开版本移除了本地绝对路径；按实际解包位置配置 `FA_SPICE_ENV`、`EXP009_POST`、`ASAP7_VALIDATOR`、`ASAP7_LAYER_PROPS`、`ASAP7_TAP_GDS` 中脚本实际所需的变量。存档是已执行实验的测量与中间件；公开移植后的整套流程尚未在全新机器端到端重跑。作者原始图通过上方来源链接查看。

| 公开归档 | SHA256 |
|---|---|
| [ISSCC12T-EXP013-artifacts.tar.gz](ISSCC12T-EXP013-artifacts.tar.gz) | `068af5ec6ca640adb5a27385a52e03d2061c2fcb6468f89a53e674e9fda29851` |

