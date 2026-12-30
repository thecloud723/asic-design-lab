# EXP018｜两级 5:3 与 8FA 压缩网络真实布线及 RC 后仿真

> **逻辑版本：** `TREE-CSA/V2、V3` · V2 2FA、V3 8FA，均完整真实布线和全网RC · [专题版本台账](../../topics/arithmetic-physical.md)
>
> EXP编号与原始报告、实验产物保持不变；逻辑V版本用于追踪设计变化。

**目标**：把 EXP016 的“Cell 提取 RC + 理想单元间连线”推进为完整物理组合电路：实际 GDS 版图、单元间真实金属/Via、顶层独立 DRC/LVS、全网提取 RC 后仿。ASAP7 public predictive PDK；与论文原工艺不同，不是商业签核。已完成 2FA 及 8FA 两种真实布线拓扑，见第4节。

## 1. 电路与物理实现

两级 5:3，A+B+C+D+E=S+2C1+2C2。R16 为两个正相 Ramesh16T（EXP009，双 6T、2-fin，独立 tap fixture）；I24 采用公开原生 75t 3-fin 24T FAx1 两个，首级产生 SN/CON，D、E 反相后馈给第二级，第二级天然输出反相因而恢复正相 S/C2，CON 单独用 INV 恢复 C1。只需三个 INV。两套逻辑全部 32 个输入组合独立校验。

| R16：实际 KLayout GDS 截图 | I24：实际 KLayout GDS 截图 |
|---|---|
| <a href="R16-native.png"><img src="R16-native.png" alt="R16 native" width="345"></a> | <a href="I24-native.png"><img src="I24-native.png" alt="I24 native" width="345"></a> |
| <a href="R16-thin.png"><img src="R16-thin.png" alt="R16 geometry thin metal" width="345"></a> | <a href="I24-thin.png"><img src="I24-thin.png" alt="I24 geometry thin metal" width="345"></a> |

上行是实际版图原生图层配色；下行按真实 GDS 多边形渲染，展示时金属线变细、外轮廓保留，不是重新绘制的布局，也不是 DRC 输入。

| 物理量 | R16 | I24 |
|---|---:|---:|
| FA/额外 INV | 2/0 | 2/3 |
| 名义单元面积 (µm²，不含 tap 与布线) | 0.46656 | 0.53946 |
| 含 tap 的放置范围 (µm) | 1.512×0.432 | 2.538×0.270 |
| **含布线的实际 GDS bbox (µm²)** | **1.010016** | **1.875582** |
| 实际新增信号连接 | 1 (M3/M4/M5) | 4 (M1/M2/M3/M4) |
| 顶层 DRC（含真实 tap fixture） | 0 | 0 |
| 独立 body-aware LVS | match | match |
| 顶层 RC 提取总线电容 (fF) | 1.830 | 1.466 |
| 顶层 wire R 数量 | 198 | 2578 |

两套版图都采用明确坐标的固定式放置和布线；不是自动 OpenROAD APR。面积包络包含刻意宽松留出的上/下走线通道，尚未面积寻优；不能把 bbox 的差值宣传为最终面积优势。I24 的较大 R 数包含电源轨分段且不少为 0.001Ω，不等同高信号串联电阻。参考 CDL 独立由已验证的单元 CDL 建立；原生24T 的 A/B 在公开库允许对称互换，按 GDS 实现互换参考端口后 body-LVS 通过。

### 实际新增信号网 RC

从额外复制的 GDS 中仅添加内部网标签，重新提取并通过 LVS，原始测量 GDS/RC 不改变。表中的 C 是该网连接的全部提取电容（含耦合）；R 是该网所有线段电阻的总和，不等于端到端等效电阻。

| 网 | 路径长度 (nm) | C (fF) | 对电源/基底 C (fF) | R 段数 | R 段和 (Ω) |
|---|---:|---:|---:|---:|---:|
| R16 S1 | 2014 | 0.30890 | 0.17665 | 14 | 438.81 |
| I24 SN | 1877 | 0.26614 | 0.15906 | 8 | 216.86 |
| I24 CON | 1405 | 0.20288 | 0.12575 | 6 | 178.98 |
| I24 DN | 1524 | 0.21273 | 0.11544 | 8 | 201.89 |
| I24 EN | 1550 | 0.19119 | 0.11227 | 8 | 199.98 |

## 2. 同激励全顶层 PEX 后仿

TT 0.7V 25°C、输出各1fF、输入20ps 10–90%、400ps 向量间隔，2级相同真实 6T INV PEX 输入驱动，16 个向量/15 次转换；稳定输出 48/48、30 条输出转换弧、无毛刺。与 EXP016 保持刺激及统计一致，能量包括输入驱动及核心供电电流。外部驱动的供电、输入金属/输出外部负载是仿真边界，不包括在顶层 GDS 范围内。

| 指标 | R16 真实 RC | I24 真实 RC | R16/I24 |
|---|---:|---:|---:|
| 平均能量 fJ/transition | 1.52017 | 2.18850 | −30.54% |
| 400ps 周期等效功耗 µW | 3.80043 | 5.47125 | −30.54% |
| 核心/驱动能量 fJ | 0.12922 / 1.39095 | 1.47765 / 0.71084 | 仅联合能量用于公平评价 |
| 最差 50% 延时 ps | 104.6457 | 79.2290 | +32.08% |
| 最差 slew ps | 101.4966 | 38.8712 | +161.1% |
| EXP016 理想连线能量 fJ | 1.50275 | 2.13776 | — |
| EXP016 理想连线延时 ps | 101.9275 | 76.4970 | — |

| 同版图/理想连线对比 | 同一转换输出波形 |
|---|---|
| <a href="comparison.png"><img src="comparison.png" alt="comparison" width="345"></a> | <a href="waveform.png"><img src="waveform.png" alt="waveform" width="345"></a> |

**结论**：实际布线以后，16T 在这个具体网络仍有全系统能量优势，但最差延时和输出 slew 代价明显。现数据不表示大规模树最终能节省30%；24T 3-fin 与 16T 2-fin、不同 row height 与走线几何都是影响因素。第4节已扩展 8FA；下一步应做密集真实布线、相同驱动能力与目标时序条件、多种放置优化、负载/PVT/布线 RC 重测。暂未做 28T 单体版图对照（真实公开库无同极性单体）；不可把此处 I24 称为单体 28T。

## 3. 证据及复现

- [原始 GDS、CDL、顶层 DRC/LVS 数据库、独立 PEX、RC 探针、副本、测量 CSV 和脚本](EXP018-artifacts.tar.gz)。
- [R16 GDS](R16_TREE.gds)、[I24 GDS](I24_TREE.gds)，均可 KLayout 打开；原始 layer properties 随档案。
- KLayout 0.30.14，公开 ASAP7 deck（IIC ASAP7 commit 50f397eb4819278ac4127fbc5d689ad659401dbd；laurentc2 extraction commit ef77f080381cab3993428492a3dcb41044c3f518），ORFS ASAP7 GDS commit ab3f839e9229a2276ae3d50084233c7431d7bd2b；ngspice + ASAP7 BSIM-CMG 模型与 EXP009 同源。
- 在已有 EXP009 模型/工具环境上执行 build.py（源路径变量 EXP018_INPUTS 指向归档 inputs，目录内有源布局/CDL/driver PEX）。用相应公开修补 DRC/LVS deck 执行：
  - klayout -b -r asap7.lydrc -rd input=<GDS> -rd topcell=<TOP> -rd report=<DRC_DB> -rd threads=1
  - klayout -b -r asap7.lvs -rd input=<GDS> -rd topcell=<TOP> -rd schematic=<CDL> -rd report=<LVS_DB> -rd blackbox_cells=none -rd body=true -rd pex=<PEX> -rd pex_res=true -rd threads=1
  - EXP009_POST 指向已有 EXP009 post 环境，运行 sim.py R16 / sim.py I24（实际命令见源文件尾部）。运行脚本与实测记录齐备；不附带工具可执行二进制。


## 4. 扩展：4 个 4bit 操作数的两级 8FA 压缩网络

进一步完成 EXP016 中较大的 8FA 网络（3→2 压缩求出两行，再融合第四个操作数），输入 A/B/C/D 四个 4bit 无符号数，输出正相 U[4:0] 与 V[4:1]；U+V=A+B+C+D。R16 用 8 颗正相 16T；I24 用 8 颗原生 24T 反相单元，4 颗 INV 反相 D，1 颗 INV 恢复最末直通 carry，保持同功能。第一层反相 carry/sum 直接给第二层，无需给每颗 FA 强行补两个 INV。边界 K0 实际布线连接到 VSS（I24反相边界连接 VDD）。

| R16：8FA 原生版图截图 | I24：8FA 原生版图截图 |
|---|---|
| <a href="R168-native.png"><img src="R168-native.png" alt="R168 native" width="345"></a> | <a href="I248-native.png"><img src="I248-native.png" alt="I248 native" width="345"></a> |
| <a href="R168-thin.png"><img src="R168-thin.png" alt="R168 thin" width="345"></a> | <a href="I248-thin.png"><img src="I248-thin.png" alt="I248 thin" width="345"></a> |

| 实际物理指标 | R16 | I24 |
|---|---:|---:|
| FA/额外 INV | 8/0 | 8/5 |
| 名义单元面积 µm² | 1.86624 | 1.85166 |
| 包含所有布线的实际 bbox | 6.696×1.791 µm² | 8.262×1.399 µm² |
| 实际 bbox 面积 µm² | 11.992536 | 11.558538 |
| 顶层 DRC（包含真实 tap） | 0 | 0 |
| 全顶层 body-aware LVS | match | match |
| 顶层 wire 电容 fF | 9.541 | 8.148 |
| 顶层 wire 电阻段数 | 828 | 32214 |

这里的真实 GDS 采用固定间距和较宽的走线通道，非自动 APR，未寻优面积；R16 的 bbox 已不占优势。I24 大量微小电阻段与其电源网划分有关，不直接代表信号总串联电阻。

与 EXP016 使用相同 16 个固定向量及 400ps 周期。源文件中原始向量 0x0000, 0xffff, 0x0000, 0xaaaa, 0x5555, 0xff00, 0x00ff, 0x2222, 0x4444, 0x8888, 0x8889, 0x8881, 0x8081, 0x0081, 0xabcd, 0x1357，以四个操作数位顺序重排输入字后的 seq8.json 留档。全 65,536 数学输入通过；实际 144/144 稳定输出校验通过，0 错误。全顶层真实 RC，外部驱动仍是同一个实际 6T PEX 双 INV，不含外部布线。

| 指标 | R16 真实 RC | I24 真实 RC | R16/I24 |
|---|---:|---:|---:|
| 全能量 fJ/transition | **4.974434** | **8.159669** | **−39.04%** |
| 核心/驱动能量 fJ | 0.119509 / 4.854926 | 5.199416 / 2.960253 | — |
| 周期等效功耗 µW | 12.43609 | 20.39917 | −39.04% |
| 最差 delay ps | **115.27159** | **97.45919** | **+18.28%** |
| 最差 slew ps | 100.81261 | 67.94994 | +48.36% |
| 静态/动态毛刺 | 5/2 | 8/3 | — |
| EXP016 理想连线能量 fJ | 4.527278 | 7.432000 | — |
| EXP016 理想连线 delay ps | 99.769 | 77.165 | — |
| 相对理想连线能量增量 | +9.88% | +9.79% | — |
| 相对理想连线 delay 增量 | +15.54% | +26.30% | — |

| 真实布线与理想连线的实测比较 | 相同激励末级输出波形 |
|---|---|
| <a href="comparison8.png"><img src="comparison8.png" alt="comparison" width="345"></a> | <a href="waveform8.png"><img src="waveform8.png" alt="wave" width="345"></a> |

**工程结论**：固定布线的真实两级 8FA 网络也验证相对能耗优势（约39%）延续，但延时仍较原生 24T 慢约18%，且几何占用没有改善。输入驱动承担了 16T 大部分供能；不能只看 16T 电源脚功耗。跨单元 RC 对两种结构的时序都有明显影响，尤其 I24 较多走线。所有数字只针对本固定通道拓扑、这一条件和刺激，不外推到量产大规模树、不能声称商业 signoff。21T 真实级联留待其 GDS DRC 修复后独立验证。

[8FA 完整证据/脚本/PEX/后仿数据](EXP018-tree8-artifacts.tar.gz) · [R16 8FA GDS](R16_TREE8.gds) · [I24 8FA GDS](I24_TREE8.gds)。解压到 EXP018 基础包同级目录后，运行 tree8.py、i24tree8.py，按第3节命令以 R16_TREE8/I24_TREE8 顶层执行 DRC/LVS/PEX。仿真命令：EXP009_POST=<已恢复EXP009 post目录> python sim8.py R16 tt 1 .5；I24 同理。


## 5. 公开复现包与可修改源码

- [2FA 源码目录](src/2fa/)；[8FA 源码目录](src/8fa/)。两者为对应归档中的可浏览脚本副本，请在完整归档数据及模型环境中执行。
- 从 [EXP009](../EXP009-Ramesh16T-DRC0/README.md) 恢复公开模型/仿真工具，并令 `EXP009_POST` 指向 post 环境。若需重新验证 DRC/LVS/PEX，从第3节列出的固定公开 commit 恢复验证 deck；无需使用商业工艺库。
- 公开归档仅替换生成报告及 SPICE deck 里的本机路径为相对路径或 `<EXP009_POST>` 占位，真实 GDS/测量数据原样保留；使用脚本重新生成 deck。未对公开归档执行全新环境端到端重跑。

| 归档 | SHA256 |
|---|---|
| [EXP018-artifacts.tar.gz](EXP018-artifacts.tar.gz) | `8e429c992e629feee3ad8bd0b485960a8d6b0318f1ae448f0efdde80b7cc414d` |
| [EXP018-tree8-artifacts.tar.gz](EXP018-tree8-artifacts.tar.gz) | `03afda6fc735128ec3a539696fcf950062caf87092ea6676de92238ac51b53b9` |
