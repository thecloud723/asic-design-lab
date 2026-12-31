# EXP027B：修正 MUX2 后寄存器，完整 MUX4 / AO222 比较

2026-12-31 · 取代此前漏打拍的 EXP027 完整电路比较口径；旧结果保留为不同寄存器边界的对照。

**续篇：** [EXP027C 加入 coef_vld 和真实 ICG 的完整后仿](../clock-gated/README.md)，区分有门控与无门控功耗。

## 1. RTL 边界修正

原始设计要求：所有 C/2C/3C/负数倍系数、x、sel 进入输入寄存器；MUX2 后必须打拍；末级 MUX4/AO 之后的输出寄存器仅作为此次合成/仿真的等效后续负载。

实际修正为：

- MUX4：输入 FF → 四个 8-bit MUX2（含零值分支）→ 32 bit 系数 FF + 两位 x 延时 → MUX4 → 8 bit 输出 FF。
- AO：输入 FF → 三个 8-bit MUX2（零值分支去除）→ 24 bit 系数 FF + x[1:0]/sel 延时 → 3-bit one-hot/zero-hot 译码（不打拍）→ 8 bit AND-OR → 输出 FF。

五个版本：原 MUX4；行为级 AO 自由映射；显式 8 个 AO222；显式 NOR2 优化译码 + 8 AO222；显式 XOR 共享译码 + 8 AO222。显式 NOR/XOR 复用旧实验的逻辑拓扑，新的 FF 边界导致附加 3 个极性恢复 INV，物理映射及功耗不同，不能沿用 V4/V10 数值。自由映射版实际为 8 个 OAI222xp33，利用反相 QN 数据输出和反相译码（非 AO222）。

核对真实映射网表：各版本第一级 51 FF，MUX4 第二级 32 数据 +2 控制 FF，AO 第二级 24 数据 +3 控制 FF，末级 8 FF；93 vs 86 FF。按 post-route 实际 DFF 连线追踪各级 fanin，确认前级 MUX 不跨越第二级寄存器融合。第一二级的数据与控制对齐；TB golden 独立计算 c*(x−3*sel) mod 256，检查两拍延迟与输出相等。

## 2. 验证和实验条件

ASAP7 7.5T RVT TT 0.7V/25°C；同一 10×10µm die、core、pin placement、500ps 时钟、20ps 输入 slew、3.898fF 输出负载。五版真实 Yosys/ABC 综合、OpenROAD placement/CTS/DRT/RCX。所有 DRT 报告0（非商用 DRC 签核）。RTL 与 mapped 2048/2048 穷举通过；post-route 零延时及 SDF（实际 IOPATH/COND/INTERCONNECT typ 转 per-instance specify/inertial assigns，1fs）均 2048/2048 穷举、16,384/16,384 连续拍对拍通过。同一 LFSR、系数及 sel 每512拍刷新、x每拍更新。功耗为 OpenSTA VCD/SPEF/Liberty 估算，非 SPICE。

## 3. TT 后布局功耗、时序与面积

| 版本 | FF | cell总数 | 面积µm² | WNS ps | Hold ps | Comb µW | FF µW | CTS µW | Total µW | Total对MUX |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MUX4 |93|211|35.823|199.26|41.53|18.590|218.810|114.663|352.064|基线|
| AO free |86|175|32.484|196.71|42.48|15.139|197.814|104.604|317.557|−9.80%|
| AO222 |86|198|33.680|182.21|42.59|18.948|198.092|99.897|316.936|−9.98%|
| NOR+AO222 |86|201|33.840|184.65|43.25|19.999|196.914|98.427|315.340|−10.43%|
| XOR+AO222 |86|203|34.132|186.84|40.61|20.902|196.672|102.640|320.214|−9.05%|

![功耗与额外翻转实测](results/power-breakdown.png)

### 每级组合逻辑归因（SDF，µW）

|组|MUX4|AO free|AO222|NOR+AO|XOR+AO|
|---|---:|---:|---:|---:|---:|
| MUX2 数据及共享控制 |0.560|0.572|0.586|0.573|0.577|
| 末级共享译码 |3.526|5.438|5.708|7.443|8.948|
| 末级逐 bit 选择逻辑 |7.719|2.558|6.096|5.383|4.871|
| 数据极性恢复 INV |0|0|0.015|0.015|0.016|
| 末级合计 |11.246|7.996|11.819|12.841|13.835|
| 输出 FF 的 QN 反相 INV |6.784|6.571|6.542|6.584|6.490|

原 MUX4 末级共享译码 3 门，8×5 个 bit 选择门（每 bit 3 NOR3xp33 + NOR2xp33 + OR4x1）；AO free 6 译码门、8 OAI222xp33；显式 AO222 6 译码门、8 AO222 加24低活动的 INV；NOR/XOR 9/10 译码门。AO free 的复合门映射是最优组合功耗结果；显式 AO 的位级选择逻辑确实低于 MUX4，但译码支出抵消这一收益。面积和 CTS 随物理实现变化，不应全部归因到某个逻辑门。

### 寄存器功耗（SDF）

|组|MUX4|显式 AO222|
|---|---:|---:|
| 首级系数 FF |101.917|102.038|
| 首级控制 FF |9.220|9.255|
| **MUX2 后数据 FF** |**69.116**|**51.042**|
| MUX2 后控制 FF |12.529|9.943|
| 输出 FF |26.027|25.814|

纯数据 MUX2 组合门仅 0.0679/0.0832 µW（不含用于流水对齐及共享反相的控制逻辑）；系数 FF 数减少及相应的时钟负载下降才是此次完整结构的主要功耗收益。AO222 的 total 降35.13µW，组合+0.36、FF−20.72、CTS−14.77。独立物理 CTS 差异不可直接外推。

## 4. 毛刺结论改变

所有版本零延时末级输出均 45366 bit toggle，注册输出均 45362 bit toggle。以下为真实 SDF 值与零延时相减的额外翻转。

|版本|SDF bit toggle|额外翻转|零延时末级选择µW|SDF末级选择µW|
|---|---:|---:|---:|---:|
|MUX4|67538|22172|9.610|11.246|
|AO free|48934|3568|7.808|7.996|
|AO222|57286|11920|10.550|11.819|
|NOR+AO|50458|5092|12.298|12.841|
|XOR+AO|45426|60|13.828|13.835|

原融合结构仅126次额外翻转；新的真正末级 MUX4 映射出现大量额外翻转，因此旧融合实验的毛刺结论不再适用。以上波形为数字延时模型结果；同一真实上游 FF skew 和 interconnect 随物理变化。下图为真实 VCD 事件，非截图或生成式示意，示例原 MUX4 bit4 在 6975.632ps 起的33.212ps脉冲。

![真实波形逐事件图](results/waveform-actual.png)

## 5. 真实版图与复现资料

| MUX4 | AO free |
|---|---|
|![OpenROAD 实际 ODB](results/pipe_mux4-layout.jpg)|![OpenROAD 实际 ODB](results/pipe_ao_free-layout.jpg)|

图为 OpenROAD 真实 routed ODB 的 GUI 导出，JPEG 缩放供浏览，并非 GDS/tapeout signoff。

- [主数据 CSV](results/summary.csv)，[按逻辑组和 FF 级数](results/groups.csv)，[翻转统计](results/toggles.csv)
- [五套实际物理设计与全部原始逐 cell 报告、短原始 VCD](results/physical-and-evidence.tar.gz)：mapped/routed.v、DEF/ODB/SPEF/SDF、真实 STA/DRT、仿真日志、逐 cell CSV 和 8 份真实 first32 VCD。
- [原版 RTL](src/pipe_mux4.v)、[显式 AO222 RTL](src/pipe_ao_explicit.v)、[TB](src/tb_pipeline.sv)、其余版本和脚本同目录。
- 在 EXP027 根目录运行 `bash corrected-pipeline/scripts/reproduce.sh`。各步骤已实际跑通；整合后脚本未在空环境再次执行。此次仅 TT，未扫 FF/SS 等 PVT，不将其当最终商用功耗签核。
