# EXP021 | PTL 16T FA 双6T行 M1/M2 限层实验（FA-PTL16/V6）

> **所属论文/技术路线：** [查看论文思路、版本与实验汇总](../../topics/fa-papers/fa-ptl16.md)
>

父版本：[V5 EXP008](../EXP008-fa-drc/README.md)。2026-12-30。ASAP7 公开工艺探索，非商业库签核。

**结论：原双6T、2Fin、10-site（540×432nm、0.23328µm²）面积不变的条件下，真实 M1/M2-only 版图内部几何 DRC=0，实体 tap 拼接 DRC=0，独立 LVS 与拼接 body-aware LVS 均匹配。6组真实RC后仿均112/112稳态通过、64个输出转换弧被测量。** 相对 V5，单元面积保持不变、内部最高金属层 M5→M2；同口径 TT 1fF 总能量+0.819%、最差延时+2.88%。尚需完整库 pin/OBS、pin access、跨Cell拼接及特征化，不等同于可直接投片的标准单元。

## 1. 实验方法

原论文 [Electronics 2023 16T PTL FA](https://doi.org/10.3390/electronics12153209)，正相 S/CO，16个2-Fin晶体管，二行高度 6T×2。保持 EXP008 公开电路及基线扩散/栅排列，删除高层信号布线，新建 M1/M2 双向 Manhattan 图路由。VSS上下电源轨由M2垂直连线物理连通。枚举site、行错位、9/27nm横网格、18/36nm纵网格和1/6/9/12/15/18nm搜索间距；加入 V1 corner软惩罚、同路径 via 冲突及 M1靠电源轨横线惩罚。**搜索间距不是工艺规则**；所有结果都经过未放宽的 ASAP7 开源 DRC/LVS deck。

| 真实 KLayout GDS | 细金属显示（仅示意） | 实体 tap 拼接 |
|---|---|---|
| <a href="figures/native.png"><img src="figures/native.png" width="240"></a> | <a href="figures/thin.png"><img src="figures/thin.png" width="240"></a> | <a href="figures/tap-native.png"><img src="figures/tap-native.png" width="240"></a> |

## 2. 关键候选与收敛过程

| 路线 | Site | 面积 (µm²) | 单独 DRC（含2 tap） | 内部几何 DRC | LVS |
|---|---:|---:|---:|---:|---|
| 第一批 relaxed route (10s6202) |10|0.23328|28|26|match|
| 9nm网格+V1角间距惩罚 (10s301248) |10|0.23328|10|8|match|
| 改进同路径via/rail代价 (10s510185) |10|0.23328|9|7|match|
| 改进另一随机序列 (10s510685) |10|0.23328|6|4|match|
| 局部V1位移与M2 jog (p4_4) |10|0.23328|4|2|match|
| M1角裁剪并下移 V1 (geo1) |10|0.23328|3|1|match|
| 双角修复 (geo3；换出M2 width两项) |10|0.23328|4|2|match|
| 同Net M2 jog填充（geo3_fill311.0） |10|0.23328|2|0|match|
| **横向 M2 边界裁剪（clip）** |10|0.23328|**2**|**0**|match|
| **实体右侧镜像6T tap 夹具** |10+2|0.279936|**0**|**0**|body match|

65个实际已执行独立DRC/LVS的候选均LVS match且GDS无M3+；5个同网填充宽度分支及最终clip均内部DRC0。详见[候选 CSV](candidates.csv)。搜索日志记录9869次种子失败与89次完整布线（未全部执行DRC/LVS），不能把搜索次数当成成功候选数。

最后两项M1 corner通过移去金属多余端部、局部平移V1；新出现M2窄角，填充同网络M2 jog（294–311nm, y77–99nm）清除。填充完成后检查发现信号 M2 左侧超出名义边界5.5nm；裁剪超界693nm²后重新验收，仍内部DRC0。最终M1/M2/V1横向超界面积均为0（[边界审计](boundary-audit.json)），上下电源轨正常跨半轨。最终仅剩独立Cell两项 ACTIVE.LUP.1，使用与EXP008同一真实tap夹具后为0。真实GDS层审计[note: layer counts](candidates.csv)；A/B/CI/S/CO实际标签处于相应金属[pin审计](pin-label-audit.json)：A/B/CI/S为M2，CO为M1。外部合法接入、LEF pin/OBS与邻接标准Cell约束尚未正式验证。

## 3. RC 与 56次有向转换

TT 0.7V、25°C、每输出1fF、20ps输入沿（25ps线性斜坡的10–90%）、实际2级2Fin输入驱动、300ps窗口。每条件112个稳定状态样本严格0.9/0.1VDD，64个输出转换弧。

| 候选 | 内部/夹具 DRC | 独立PEX wire C (fF) | wire R数 | 总能量 fJ | 最差延时 ps | 最慢slew ps | 毛刺 |
|---|---:|---:|---:|---:|---:|---:|---:|
| V5 EXP008 |0/0|见V5|见V5|1.057751|62.4163|57.7393|10|
| V6 7-DRC候选 |7/7|0.7080|89|1.035069|62.3118|57.3462|10|
| V6 4-DRC候选 |4/4|0.8460|88|1.067835|64.2820|58.3439|11|
| V6 2-DRC候选 |2/2|0.8461|88|1.067836|64.2864|58.3461|11|
| **V6 最终** |**0/0**|**0.8412**|**88**|**1.066415**|**64.2144**|**58.3165**|11|
| V6 实体tap后仿 |0/0|0.8568|123|1.066528|64.2161|58.2584|11|

PEX原始网表含1条精确0Ω的 CO–CO.1 支路；直接ngspice处理0值出现数值刚性和明显错误输出。保留原始网表，并以严格电路等价节点合并移除0Ω电阻（不改其它RC，不删除有限1mΩ支路），后仿全部翻转通过；tap PEX无0Ω。旧未经归一化的8-DRC候选原始trap/gear稳态失败，不能列作功耗/时序结果。

| 真实RC性能 | 实际波形首2.4ns |
|---|---|
| <a href="figures/comparison.png"><img src="figures/comparison.png" width="345"></a> | <a href="figures/waveform.png"><img src="figures/waveform.png" width="345"></a> |

### PVT及负载（实际最终GDS PEX）

| 条件 | 总能量 fJ | 最差延时 ps | 最慢slew ps | 毛刺 | 稳态 |
|---|---:|---:|---:|---:|---:|
| TT .5fF |.896812|52.0466|41.2174|15|112/112|
| TT 1fF |1.066415|64.2144|58.3165|11|112/112|
| TT 2fF |1.384225|87.9713|98.6198|7|112/112|
| FF 1fF |1.133317|53.1371|47.5902|11|112/112|
| SS 1fF |1.014756|78.4204|72.0633|11|112/112|
| Tap TT 1fF |1.066528|64.2161|58.2584|11|112/112|

## 4. 证据与复现

- [最终GDS](fa16_12t.gds) · [真实tap GDS](tap_fixed.gds) · [原始PEX](pex.sp) · [真实tap PEX](tap_pex.sp) · [零Ω等价节点合并版PEX](pex-zeroexact.sp)
- [单独DRC](drc.lyrdb) · [Tap DRC](tap_fixed.lyrdb) · [独立及body LVS/PEX日志、脚本和全部结果](EXP021-artifacts.tar.gz)
- [候选数据](candidates.csv) · [性能CSV](performance.csv) · [波形片段原数据](waveform_slice.csv)
- [复现脚本](src/replay_final.sh)（需要从档案根目录运行；依赖原实验公共KLayout/ASAP7/ngspice工具版本，工具二进制不打包）。[路由源代码](src/lowrouter_improved.py)；生成、局部修复、0Ω归一化、绘图和仿真deck均有源码与参数。
- 下一步：同一低层约束下评价 pin/OBS、真实标准cell 邻接/外部布线、低毛刺与驱动优化，进入真实2/8FA级联。V6 单Cell不代表完整算链 PPA 优势。独立解包重建原fill311 GDS的所有几何层XOR=0且重跑LVS/DRC通过；最终clip为确定性边界裁剪。
