# EXP024｜ISEDA 多行布局：仅 M1/M2 的实际寻优

> **所属论文/技术路线：** [查看论文思路、版本与实验汇总](../../topics/fa-papers/lay-iseda25.md)
>
> **逻辑版本：** `LAY-ISEDA25/V4`，父版本 EXP012/V3。此处沿用公开 PTL16 FA 晶体管拓扑，不是新 FA 电路；也不是原论文工业工具复跑。仅使用公开 ASAP7 预测工艺及开源 KLayout DRC/LVS/RC，不代表商业工艺签核。

**结论：** 多行分配、扩散链镜像/拉伸和低层金属联合路由，首次在该路线得到真实双6T、2Fin、16-site（864×432nm）仅M1/M2的内部几何 DRC0、实体tap DRC0、body-aware LVS及完整56定向转换实测。代价：面积比旧10-site +60%；CO 输出 pin access 几何预筛尚未通过，**不能称为可交付标准单元**。14-site 电性更好但仍5项内部DRC。

原论文：[Multi-Row Standard Cell Layout Synthesis with Enhanced Scalability (ISEDA 2025)](https://yibolin.com/publications/papers/CELL_ISEDA2025_Guo.pdf)。继承 [EXP012](../EXP012-ISEDA25-multirow/README.md) 的旧候选与同口径仿真。

## 1. 实际搜索方法

- 继承历史双6T镜像行、电源轨、PTL16晶体管和 2Fin；保留精确晶体管连通和扩散共享。随机分配 P/N 四个器件到每行，枚举 Euler 源漏顺序、共栅条件及扩散断开；生成13组可用初始排列（历史3组及新分行10组）。再按实际扩散断点做行镜像、平移和拉伸，而非按面积代理直接宣称成果。
- 第一阶段自实现五个两金属几何A*变体：1,856 个实际路由配置（360+360+480+360+296；最后一组在296处主动停止）均无完整通路。失败原因是被 M1 电源轨、固定 gate/SD terminal 及此前已占用 net 阻塞，不代表理论不可路由。
- 第二阶段采用并行 PTL16 实验提供的 pad 图路由核心，套入独立 ISEDA 分行及镜像/拉伸；M1 19/0、V1 21/0、M2 20/0，禁止任何 M3+ / V2+。使用两层均可局部转向、preferred direction、金属几何占用和 V1 角距软惩罚；参数 sites=10/12/14/16，x pitch 9/27nm、y pitch18nm，spacing 1/3/6/9/12nm 为搜索代理，真实 DRC 才为验收。
- 160组参数配置（953+1,220 次实际 seed，9 个完整路由 GDS），9个实际独立 LVS 均匹配。最小面积10-site 最好仍9内部DRC；14-site最好5内部DRC；16-site镜像重排候选先降为2内部DRC。
- 最后针对实际 marker（M1同网凹口、V1角距）生成18个局部补丁，验证4个，其中3个独立LVS匹配且内部DRC0，另1个虽然DRC0却LVS错误，明确剔除。其余14个未检验，不算通过。

## 2. 从最小面积到 DRC0

|实际候选 | sites | 面积 µm² | 独立DRC | 内部几何DRC | 独立LVS |
|---|---:|---:|---:|---:|---|
| 紧凑10-site（var62） |10|0.233280|11|9|通过|
| 14-site（old1/s40254） |14|0.326592|7|5|通过|
| 16-site（var17/s60908） |16|0.373248|4|2|通过|
| **16-site local_0_fill** |16|0.373248|**2**|**0**|**通过**|

最终修复：固定16-site FEOL 与器件位置，把 H 线 V1 中心从 (324,180)nm 移至 (333,180)nm，并追加实际 M1/M2 landing；在 BB 的 M1 同网凹口加 (387,18)–(396,63)nm 局部填充。独立DRC剩余两项 ACTIVE.LUP.1；拼接两个公开6T实体tap（右侧每行 tap 宽108nm，镜像上下行；夹具宽972nm，名义面积0.419904µm²）之后实际DRC0、body-aware LVS match。普通独立版图宽864nm，高432nm；未使用高层金属解决DRC。

实际 GDS 分层审计（合并区域计数）：M1=32 polygons，M2=10，V1=32，V0=77；FEOL LIG=15、LISD=22，M3以上及V2以上均无真实 polygon。完整层计数见复现包。

|16-site KLayout 原始截图|同一 GDS 薄金属示意|实际tap夹具 KLayout原图|
|---|---|---|
| <a href="figures/drc0-16site-native.png"><img src="figures/drc0-16site-native.png" width="240"></a> | <a href="figures/drc0-16site-schematic.png"><img src="figures/drc0-16site-schematic.png" width="240"></a> | <a href="figures/drc0-tap-native.png"><img src="figures/drc0-tap-native.png" width="240"></a> |

| 10-site候选原始截图 | 10-site薄金属示意 |
|---|---|
| <a href="figures/compact10-native.png"><img src="figures/compact10-native.png" width="345"></a> | <a href="figures/compact10-schematic.png"><img src="figures/compact10-schematic.png" width="345"></a> |

注：上表图是10-site var5（11项内部 DRC），非数值更优的var62。各候选实际 GDS 及 DRC/LVS 可从包内复现。

| 14-site候选原始截图 | 14-site薄金属示意 |
|---|---|
| <a href="figures/best14-native.png"><img src="figures/best14-native.png" width="345"></a> | <a href="figures/best14-schematic.png"><img src="figures/best14-schematic.png" width="345"></a> |

## 3. PEX 真实后仿

KLayout0.30.14 RC 后仿，TT RVT 0.7V、25°C、输入20ps 10–90% slew、两个输出各1fF、同一真实2Fin双反相驱动；全部56次定向转换、300ps窗口，固定 .control set num_threads=1。经原始 PEX 检查发现14/16-site 分别有一条**数学上精确0Ω**的线电阻。原始 ngspice 将其替换为1e-12Ω，出现数值病态，16-site首次产生负能量和107项失败。保留原PEX及失败结果，使用脚本精确合并0Ω端点（不修改其它电阻、电容或晶体管）重新仿真；所得14/16-site均112稳态样本、64输出弧全部通过。不使用异常的负功耗值，也不把0Ω收缩视为物理改进。

| 方案 | 面积 µm² | 内部DRC | 线C fF / R数（独立） | 总能量 fJ | 最差延时 ps | 最慢沿 ps | 毛刺 |
|---|---:|---:|---|---:|---:|---:|---:|
| EXP012 V3 10-site，原高层金属 |0.233280|7|0.9356 / 102|1.089098|65.652|60.709|10|
| V4 14-site仅M1/M2 |0.326592|5|0.7538 / 113|1.037353|61.981|57.271|10|
| **V4 16-site DRC0，仅M1/M2** |0.373248|**0**|0.8302 / 129|1.051671|63.182|57.900|10|

16-site相对历史10-site电能低3.44%、最差延时低3.76%，**名义面积增60%**，不可直接称综合PPA更优；14-site同样电性略优但物理DRC尚不清。16-site tap fixture extracted 0.8457fF、128R，已独立提取并body-aware LVS，但上表SPICE用独立 Cell RC，fixture后仿尚未开展。

![实际PPA比较](figures/ppa-comparison.png)

![实际RC后仿波形](figures/waveform.png)

[候选DRC及LVS CSV](figures/candidate-drc.csv) · [PPA汇总CSV](figures/comparison.csv) · [实际局部波形CSV](figures/waveform.csv)

## 4. 仍然缺什么

实际 GDS pin label 检查5个信号均位于唯一实际金属连通 polygon。基于真实 polygon 的**几何代理**扫描，A/B/CI/S 在 M2 上具备18×28nm或更大landing（分别18/27/42/18个离散候选），但 CO 位于 M1，仅在现有M1网有连通标签，按保守 M2 landing 清距/V1邻域规则未找到可用 via 点。该代理不代表实际 LEF track-grid / OpenROAD pin access。下一步优先强制 CO 端口进入 M2 的局部路由寻优、真实 LEF pin/OBS、相邻cell拼接和 APR access 验证，然后在此约束下压缩site数，最后进行更多LV/PVT/load组合。

**状态：** DRC0 + LVS 与 RC功能证明完成；pin access未验收，不能作为合格库Cell。低层布线与面积是相互制约的，原论文分行/HPWL代理只能预筛，必须联合真实 DRC、PEX 与 pin access。

[可复现实验包（源码、实际 GDS/CDL、PEX、DRC/LVS、完整56转换指标、日志、波形CSV）](EXP024-M1M2-artifacts.tar.gz)
