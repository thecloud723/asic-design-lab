# EXP027C：coef_vld 控制两级低翻转系数寄存器的真实 ICG 实验

2026-12-31 · [上一级正确打拍实验 EXP027B](../corrected-pipeline/README.md)

## 1. 本次修正

添加 coef_vld 端口。每512拍只有1拍有效，C/2C/3C/-C/-2C/-3C 与 sel 只在有效时更新；第一、二级系数寄存器分别用真实 ASAP7 ICG，第二级使能由根时钟 FF 延迟一拍 coef_vld_r。x[1:0] 两级 FF 与输出 FF 每拍运行，不使用 valid，译码仍是组合逻辑。MUX4/AO 之后的输出 FF 是本实验的等效后续负载。

RTL 初始每版两颗 ICGx4（SE=0），库中 statetable 为低电平 latch：CLK=0 时 IQ=ENA|SE，CLK=1 时保持，GCLK=CLK&IQ。CTS 按 sink cluster 实际复制/改驱动：MUX4 共4颗 ICG（第一级2个x3，第二级2个x2），AO 版本各3颗（第一级2个x3，第二级1个x3）。不是把时钟和使能直接组合 AND。各版多1个始终运行的 valid FF，实际 FF 为94 / 87。每个物理 ICG 与所有系数 FF CLK 在长激励下真实 VCD 均32个上升沿，根时钟16387（含初始化及两拍 flush），x、输出、valid FF CLK 为16387。

![实际门控波形](results/gating-actual-waveforms.png)

此图为长 VCD 中实际脉冲事件及第二次更新的逐事件短窗口，非截图/生成示意。

## 2. 条件与验证

沿用 ASAP7 TT RVT 7.5T，0.7V/25°C，500ps，10×10µm die、相同 pin 位置、同一 PNR/CTS 参数和激励种子；真实 Yosys/ABC、OpenROAD APR、RCX，全部 DRT 报告0（非 foundry DRC）。RTL、映射、后布线零延时和 SDF 均2048组穷举通过；额外 GAPS 测试2048拍、298次随机有效，invalid 周期故意改变输入系数，确认门控保持功能；长激励16384拍，32次有效更新，全部通过独立黄金模型，输出拍对齐。SDF 使用真实 typ，ICG 条件下降沿空缺的上升值按 SDF 默认同 arc 边沿保留；ICG 功能模型按 Liberty statetable；常量 TIELO 无 cell delay。STA 独立检查，所有 ICG ENA setup/hold 为正，最差约253.42ps/77.13ps；数据 setup/hold 见下表。仅 TT。

## 3. 结果（SDF，µW）

|版本|FF数|实际 ICG|面积 µm²|WNS ps|Hold ps|组合|FF|时钟+ICG|总功耗|相对有门控MUX|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|MUX4|94|4|36.508|199.97|41.92|18.740|47.971|44.695|111.406|基线|
|AO自由映射|87|3|32.688|173.31|37.32|15.772|43.350|34.510|**93.632**|−15.95%|
|显式 AO222|87|3|34.001|176.43|37.50|18.951|43.255|34.115|96.320|−13.54%|
|NOR+AO222|87|3|34.205|178.74|35.07|19.858|42.222|33.682|95.761|−14.04%|
|XOR+AO222|87|3|34.394|174.18|38.18|21.058|42.075|34.277|97.410|−12.56%|

相比无门控 EXP027B，总功耗 MUX4 352.064→111.406（−68.36%），自由 AO 317.557→93.632（−70.51%），显式 AO 316.936→96.320（−69.61%）。实际全设计中 AO 的 clock 系统差异包括 ICG 复制和布局后负载变化，不能直接按 8-bit 放大到整个 FFE。

![功耗、组合分布和额外翻转](results/power-breakdown.png)

### 系数 FF 功耗：确认原低翻转高功耗来自时钟

|分组|MUX4无门控|MUX4门控|AO222无门控|AO222门控|
|---|---:|---:|---:|---:|
|首级48数据FF|101.917|0.357|102.038|0.358|
|第二级32/24数据FF|69.116|0.264|51.042|0.215|

门控后8个数据FF的直接功耗差异仅约0.049µW（原18.074µW）。低翻转的系数寄存器功耗已基本消除。MUX4实际4个ICG共2.896µW，自由AO三个ICG共2.171µW，不含根时钟buffer。MUX4相对自由AO的总差17.77µW，其中组合差约2.97、FF差4.62、时钟+ICG差10.19。后端时钟树的物理负载影响很大，不可把它当作纯逻辑收益。

### 只看末级高翻转选择逻辑（µW）

|组|MUX4|AO自由映射|AO222|NOR+AO|XOR+AO|
|---|---:|---:|---:|---:|---:|
|MUX2+流水对齐控制|0.567|0.586|0.581|0.596|0.583|
|末级共享译码|3.321|5.578|5.553|7.377|8.991|
|末级逐bit逻辑|7.960|2.898|5.999|5.153|4.641|
|数据极性恢复INV|0|0|0.014|0.014|0.014|
|末级合计|11.281|**8.477**|11.567|12.545|13.647|

自由映射为8个 OAI222xp33，利用反相 QN 输出。自由映射末级相对MUX降24.86%，显式AO222加译码反而略高，说明强制单元未必合适。原始高翻转末级 MUX4 仍有较多毛刺。

|版本|SDF末级输出bit toggle|对零延时额外flip|
|---|---:|---:|
|MUX4|67470|22106|
|AO free|55600|10236|
|显式AO222|57272|11908|
|NOR+AO|49424|4060|
|XOR+AO|45484|120|

全部零延时45364，寄存器输出45360。XOR方案毛刺最少，但组合总功耗最高。同源激励的最后flush改为保持系数，最后两个 bit toggle 与 EXP027B 有2次区别，不是功能不一致。

## 4. 数据、源码和复现

- [全部功耗/时序/面积](results/summary.csv)，[逻辑级与FF分组](results/groups.csv)，[翻转数据](results/toggles.csv)，[每个 DFF/ICG 的实际时钟脉冲](results/clock-pulses.csv)
- [五版真实物理文件及全部工具功耗、逐cell CSV、SDF仿真、ICG STA、原始 first520 VCD](results/physical-and-evidence.tar.gz)（ODB、DEF、SPEF、SDF、routed.v、mapped.v）
- [MUX4 RTL](src/gated_mux4.v)，[AO RTL](src/gated_ao_explicit.v)，[testbench](src/tb_icg.sv)，[ICG functional model](src/icg_model.v)。
- 复现：从 EXP027 根目录运行 bash clock-gated/scripts/reproduce.sh。各步骤已实际运行，整合脚本未在空环境重新跑一遍。功耗为 OpenSTA VCD/Liberty/SPEF 静态估算，不是商业签核或晶体管瞬态积分。


## 2027-01-01 更新：DUT 功耗边界

[EXP027D 两层 RTL](../dut-scope/README.md) 已重新综合、APR 和 SDF 后仿。顶层仅保留 x 对齐与 y FF 作为测试边界，实际 DUT 功耗独立统计，公共 CTS 单列。请以新报告作为单乘积 DUT 的对比口径。
