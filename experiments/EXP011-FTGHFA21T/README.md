# EXP011｜2025 FTGHFA 21T：传输门 FA：交替极性前仿、ASAP7 双行布局与真实 RC 后仿

> **所属论文/技术路线：** [查看论文思路、版本与实验汇总](../../topics/fa-papers/fa-ftghfa21.md)
>
> **逻辑版本：** `FA-FTGHFA21/V1` · 真实布局和单Cell RC；仍有几何DRC · [专题版本台账](../../topics/standard-cell-fa.md)。历史候选尚未按“Cell内部禁止M3及以上”新硬约束完成验收。
>
> EXP编号与原始报告、实验产物保持不变；逻辑V版本用于追踪设计变化。

2026-12-29，独立 ASAP7 实验。

**目标**：比较21T FA的驱动/速度，并通过交替极性减少多级连接中的反相恢复。

**原始资料**：[2025 FTGHFA 正文](https://journals.nirmauni.ac.in/index.php/technology/article/view/205)，[PDF](https://journals.nirmauni.ac.in/index.php/technology/article/download/205/93/1267)。[2026 TGDI 五种FA](https://doi.org/10.1016/j.vlsi.2025.102594)全文未获得，本实验不是其五种电路的复现。

## 设计、仿真与结果

采用真实公开图，三个极性变体逐管网表。统一ASAP7 RVT TT 0.7V、2Fin、20ps、每输出1fF、相同真实输入驱动、Euler 56转换150ps间隔/ramp UIC，57/57稳定通过。这里是**前仿**不是RC后仿：

| 指标 | 16T | 21T | 正相28T |
|---|---:|---:|---:|
| 最差延时ps |52.408|39.398|41.062|
| 总fJ |.850873|.941958|.939107|
| 最慢输出沿ps |51.869|36.867|16.639|
| 毛刺 |9|2|0|

21T相对16T快24.8%，但多耗10.7%；比28T快4.1%、能量近似，输出沿慢且有2次毛刺。16位实际SPICE关键进位传播（全位A=0 B=1、CI跳变，非随机PVT）普通同极性21T：379.165ps/9.374fJ；交替极性：312.085ps/7.414fJ，分别−17.7%/−20.9%。逻辑级10004向量通过。当时尚无实际ASAP7版图/PEX，以下为续做的真实版图实验。原2026五变体仍缺全文。[复现核心包](tgdi-companion-core.tar.gz)


[作者原始 Fig.1 电路及极性变体（论文PDF）](https://journals.nirmauni.ac.in/index.php/technology/article/download/205/93/1267)

![同条件 SPICE 前仿数据](figures/FTGHFA21-pre-SPICE.png)

以下续做布局、DRC/LVS、PEX 与 SPICE（不是把前仿结果当后仿）。

## 2026-12-29 续实验：实际标准单元布局与 RC 后仿

### 1. 设计目标、布局策略及真实 DRC/LVS

按2025公开原理图 Fig.1 的 **11 PMOS +10 NMOS、21T** 逐管网表，实现正常正相 S/CO 变体（00）；另两个极性变体（01/10）的前仿仍见上文。原文采用18nm LVT；本轮选择 ASAP7 RVT 2Fin 以匹配参考测试条件，非原工艺的复制。原论文 [p.8 Fig.13 原始18nm版图](https://journals.nirmauni.ac.in/index.php/technology/article/download/205/93/1267#page=8)。

- 固定 ASAP7 6T 行高216nm、CPP/site=54nm；采用2×6T镜像双行、共享中间 VDD、外侧 VSS。11P/10N 的共同 Gate 配对；按 Gate 归组随机匹配、分成两行，使用子集动态规划寻找最小扩散断点及 D/S 翻转顺序。700次分组中保留前90个候选，再按约束进行分层网格布线及精确 DRC/LVS。
- 39个初始真实 GDS，另进行60个固定 FEOL 的局部重布线真实 GDS，归档时33个候选有独立实际 KLayout DRC/LVS 记录且33/33 LVS 匹配。这里不是数学最优证明，亦不是所有候选都做了后仿。最小成功实现13 sites，702×432nm，面积 **0.303264µm²**。
- 初始后仿候选 v13s221022：7项 DRC（2项tap，4项V2角间距标记，1项V3间距），KLayout0.30.14 PEX 匹配，RC：1.306fF 线电容/134个 wire R。
- 局部重布线 v13s700007：固定晶体管位置及面积，6项DRC（2项tap、2项V2.S.2、2项V3.S.1），LVS匹配，RC：1.345fF/135R。加入与EXP009一致的真实双6T tap 拼接后，开源 DRC 降为4，tap规则已消去，但仍非DRC-clean。此候选仅完成RC提取，不冒充已完成对应SPICE。

**以下为实际后仿的7-DRC候选（KLayout原始配色和真实金属宽度）：**

| 实际GDS原始截图 | 同一GDS细金属示意 |
| :---: | :---: |
| <a href="figures/FTGHFA21-native.png"><img src="figures/FTGHFA21-native.png" alt="实际GDS原始截图" width="345"></a> | <a href="figures/FTGHFA21-thin.png"><img src="figures/FTGHFA21-thin.png" alt="同一GDS细金属示意" width="345"></a> |


**进一步局部重布线的6-DRC候选（尚未完成SPICE）：**

| 局部修正原始截图 | 同一GDS细金属示意 |
| :---: | :---: |
| <a href="figures/FTGHFA21-6DRC-native.png"><img src="figures/FTGHFA21-6DRC-native.png" alt="局部修正原始截图" width="345"></a> | <a href="figures/FTGHFA21-6DRC-thin.png"><img src="figures/FTGHFA21-6DRC-thin.png" alt="同一GDS细金属示意" width="345"></a> |


### 2. 单Cell真实 RC 后仿，对照24T及16T（与EXP009同口径）

KLayout 0.30.14 真实RC PEX；ngspice44.2、ASAP7 RVT TT 0.7V 25°C、每输出1fF、20ps输入10–90%沿、56个有向转换、300ps转换窗口、0.5ps步长。实际两级2Fin物理 GDS 提取的前级 INV 链相同；总能量包含 FA VDD、输入及驱动器能量。参照 EXP009 的实际同测试序列 RC 实测记录（归档JSON与RC网表）；三参考重跑未等到结束，不冒称重复运行完成。7-DRC的21T新跑112/112稳定样本和64个输出转换通过。

| 方案 | 输出极性 | Fin | 名义面积 µm² | Cell VDD fJ | 前级及输入 fJ | 总能量 fJ | 最差延时 ps | 最慢输出沿 ps | 不变输出越0.5VDD毛刺 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 原库7.5T单24T | 反相 | 3 | .20412 | .53518 | .63349 | 1.16867 |50.99|36.29|6|
| 原库7.5T 24T+2INV | 正相 | 3 | .29160 | .66576 | .63342 | 1.29918 |45.66|13.28|0|
| Ramesh修复16T | 正相 | 2 | .23328 | .05518 | .92150 | .97668 |58.30|54.39|3|
| **FTGHFA21 13-site 7DRC** | 正相 | 2 | **.303264** | .28359 | .98015 | **1.26374** | **50.33** | **44.37** |5|

![实际 RC 同条件四种单元的能量/延时/面积/输出沿](figures/postRC_1fF.png)

- 21T较修复16T最差延时减少约13.7%，但能量增加29.4%，面积增加30.0%，毛刺更多；输出沿由54.39ps改善至44.37ps。
- 相对裸24T，能量增加约8.1%，面积增加48.6%，最差延时相近（快约1.3%），且极性与Fin不一致；不能将它作为同功能同驱动的严格替代。
- 相对三个Cell的24T+2INV，能量少约2.7%，但延时多约10.2%，名义面积多4%，输出沿也较慢。**因此21T当前实现没有显示明确的低功耗面积优势**。增加的线电容/电阻与单元布局、输入取能有关，而不是管数越少一定越好。暂将该方案作为速度/交替极性结构备选。
- 不变输出出现5次越半电压毛刺。例如000→010，CO本应始终为0，实际出现明显脉冲；真实波形如下。

![真实后仿 000→010 的 CO 毛刺波形](figures/FTGHFA21-glitch.png)

[四种单元实测数据CSV](figures/postRC_1fF.csv) · [全部可复现实验：GDS、CDL、分行及路由程序、路线图、LVS/DRC、真实PEX、输出测量JSON、原始testbench、测量波形样本CSV](FTGHFA21-postRC-artifacts.tar.gz)（SHA256：`1e26e73057f81b6ac64754e7f3af225bb6c041345319182521b0f533d899ae91`）。

## 后续
清除余下4项实际via间距DRC，测完整负载/PVT和可拼接/pin access；完成两种反相变体的真实布局及RC，然后按等功能多级压缩树比较正常与交替极性。整树功耗/时序未完成，商业签核未完成。

[返回实验室总览](../../README.md) · [论文复现及横向数据汇总](../../topics/standard-cell-fa.md)


## 公开复现与可修改源码

- [refinement 阶段源码目录](src/refinement/)
- [initial 阶段源码目录](src/initial/)

按相应归档的运行说明在已安装依赖的独立目录解包，源码目录是同一批脚本的便于浏览副本，不是独立于归档的一键流程。公开版本移除了本地绝对路径；按实际解包位置配置 `FA_SPICE_ENV`、`EXP009_POST`、`ASAP7_VALIDATOR`、`ASAP7_LAYER_PROPS`、`ASAP7_TAP_GDS` 中脚本实际所需的变量。存档是已执行实验的测量与中间件；公开移植后的整套流程尚未在全新机器端到端重跑。作者原始图通过上方来源链接查看。

| 公开归档 | SHA256 |
|---|---|
| [FTGHFA21-postRC-artifacts.tar.gz](FTGHFA21-postRC-artifacts.tar.gz) | `1e26e73057f81b6ac64754e7f3af225bb6c041345319182521b0f533d899ae91` |
| [tgdi-companion-core.tar.gz](tgdi-companion-core.tar.gz) | `cdd5e77713b121f414deef82aec71b8a8034a39aec33cc97e90a1786c55494c0` |

