# EXP027 V3–V17：AO222 译码优化与跨已有输入寄存器重定时

2026-12-31 · [上一级原始实验](../README.md)

**补充：** [逐 cell 功耗分布：NOR2 与 XOR 的差异归因](power-audit/README.md)。

**边界纠正及新实验：** 原 RTL 漏写 MUX2 后 FF；[独立 MUX4 / AO222 选择逻辑实测](mux-only/README.md) 区分已有融合网表与真正独立末级。

## 1. 根因

原 V2 在 x=11→10、sel=0、C=9 时，xp=100→000→010。数据 27→18 的 bit4 本应保持 1。实际 SDF 中共同节点 _193_（AOI21xp33）分两路：_194_ NOR2xp33 的 B→Y 上升 86.7621ps、_195_ OA21x2 的 B→Y 下降 34.4915ps（对应条件）。52.27ps 延时失配使 xp=000 持续 52.266ps，AO bit4 低脉冲 60.88ps。逻辑等价与 STA 正裕量不保证无瞬态毛刺。

![实际 SDF VCD 边沿比较](results/target-waveform.png)

图为真实 VCD 逐事件绘图，非工具截图或生成式示意。

## 2. 优化思路

**V3–V16（14 个版本）** 为同一寄存器边界下的实验：四种 NOR2 驱动；两种对称 NAND3→NAND2 最小项结构；四种 XOR+AND2；四种 XNOR+NOR2。固定数据路径、8 个 AO222、输出寄存器及所有非译码映射，重新布局布线、CTS、SPEF、SDF 和功耗。

共享项定义（逻辑正相）：p = x[0] XOR sel，t = x[1] XOR sel；xp[0] = ~x[1] & p，xp[1] = t & ~p，xp[2] = x[1] & p。

**V17 / dec_preff（推荐）**：将译码前移至原有输入寄存器之前，原 x 的两个 FF 改为三位 xp 的 FF。sel、系数及输出寄存器保持不变，FF 59→60，外部流水延迟不增加。AO222 直接接收 xp 的寄存器输出，避免寄存器后长译码路径竞争。仍需核对上一拍源数据到达时间及 FF 时钟偏斜，不能宣称所有 PVT 永无毛刺。

## 3. TT 数据

ASAP7 7.5T RVT TT 0.7V 25°C；500ps、10×10µm die、同一 pin 位置和 CTS/路线、16,384 拍同激励每512拍刷新系数，另2048穷举。15 个新版本前级及后布线零延时/SDF 全部通过，DRT 0、setup/hold 正。V2 真实旧物理归档重跑，复现原数据。各版本零延时 AO 输出 45366 bit toggle，延时下寄存器输出 45362 bit toggle。

| 版本 | 方案 | 面积 µm² | WNS ps | SDF Comb µW | SDF Total µW | 额外 AO bit toggle |
|---|---|---:|---:|---:|---:|---:|
| V0 | 原版 MUX | 23.357 | 184.12 | 23.941 | 252.229 | 126 |
| V2 | 原显式 AO222 | 25.588 | 109.30 | 18.480 | 253.738 | 12026 |
| V3 | NOR2xp67 | 25.617 | 105.81 | 18.096 | 253.539 | 5190 |
| V4 | NOR2x1 | 25.617 | 115.57 | 18.016 | 253.542 | 6542 |
| V5 | NOR2x1p5 | 25.646 | 108.61 | 18.674 | 254.061 | 8744 |
| V6 | NOR2x2 | 25.515 | 111.58 | 19.048 | 247.825 | 7494 |
| V7 | NAND3x1 + NAND2x1 | 26.434 | 120.17 | 20.023 | 256.601 | 200 |
| V8 | NAND3x2 + NAND2x2 | 27.308 | 69.93 | 25.865 | 257.851 | 14600 |
| V9 | XOR2xp5 + AND2x2 | 25.690 | 152.91 | 18.892 | 253.842 | 202 |
| V10 | XOR2x1 + AND2x2 | 25.559 | 166.07 | 19.166 | 241.432 | 194 |
| V11 | XOR2x2 + AND2x2 | 25.646 | 174.43 | 19.816 | 247.735 | 204 |
| V12 | XOR2x1 + AND2x4 | 25.952 | 166.87 | 21.246 | 255.052 | 192 |
| V13 | XNOR2x1 + NOR2xp67 | 25.602 | 137.45 | 18.541 | 242.968 | 230 |
| V14 | XNOR2x1 + NOR2x1 | 25.646 | 155.29 | 18.881 | 247.912 | 198 |
| V15 | XNOR2x1 + NOR2x1p5 | 25.865 | 154.16 | 19.568 | 254.039 | 196 |
| V16 | XNOR2x1 + NOR2x2 | 25.982 | 146.64 | 20.418 | 255.690 | 210 |
| V17 | 预译码+原输入FF | 25.923 | 183.58 | 15.090 | 249.814 | 80 |

![版本寻优结果](results/design-space.png)

- 单纯 NOR 驱动可消除此处 60.88ps 脉冲，但全激励额外翻转仍多。V4 固定边界组合功耗最低 18.016µW；V10 将额外 bit toggle 降至194次，WNS +166.07ps；V13 兼顾230次额外翻转与18.541µW。总功耗含 CTS 差异，不能全部归因到译码器。
- V17 组合功耗15.0898µW（相对 V2 −18.35%、相对 V0 −36.97%），额外翻转80次（−99.33%），WNS +183.58ps。总功耗249.814µW，相对 V0 −0.96%；面积较V2 +1.31%，59→60 FF。组合、时序、时钟分别为15.0898、143.7361、90.9881µW。新增 FF 的时序功耗和独立 CTS 必须计入。
- x=3→2 单次：V10 xp=000 约7.425ps，AO bit4 不再翻转；V17 仅0.187ps双有效窗口，AO bit4 无毛刺。全激励 V17 非零选择之间的短暂 zero-hot 最长5.263ps、overlap最长0.187ps（相邻有效非零状态且间隔≤200ps 的事件口径），并非严格无毛刺。

[完整 TT 原始数据：零延时与 SDF](results/tt_summary.csv) · [特定过渡 VCD事件](results/target_transition.json)

## 4. FF / SS 角验证

同一 TT routed ODB / SPEF，FF 0.77V/0°C、SS 0.63V/100°C 的公开 RVT Liberty 生成各角 SDF。仍用 TT RC，未独立扫描 RC corners，非商业签核。

| 版本 | TT WNS ps | FF WNS ps | SS WNS ps | FF长激励 | SS STA |
|---|---:|---:|---:|---|---|
| V2 | 109.30 | 215.05 | −108.36 | PASS | FAIL |
| V4 |115.57|229.32|−100.10|PASS|FAIL|
| V7 |120.17|233.77|−85.82|PASS|FAIL|
| V10 |166.07|261.61|−19.90|PASS|FAIL|
| V11 |174.43|252.39|−5.75|PASS|FAIL|
| V13 |137.45|239.13|−53.95|PASS|FAIL|
| V17 |183.58|242.41|**+10.58**|PASS|PASS|

SS 初始 TB posedge+200ps 采样过早（原 MUX 也未稳定）；V17 修正采样到 posedge+249ps，保持500ps 时钟、下降沿输入与相同激励，再次真实运行 Icarus：**2048/2048 穷举及16384/16384 长激励全部对拍通过**。此前截断的波形在最后一拍未覆盖晚采样，离线显示一个假残差；实际延长仿真后通过。其它 SS STA 负裕量方案不标为通过。FF V17 额外翻转80次、SS 初始截断波形统计76次；需 FS/SF、RC及 slew/skew 更广覆盖。

[各角统计](results/corner_summary.csv) · [SS 晚采样长激励 PASS](results/ss-preff-late-activity.log) · [穷举 PASS](results/ss-preff-late-exhaustive.log) · [各角真实 SDF/STA](results/preff-corner-evidence.tar.gz)。

## 5. 工件与复现

- [各版本实际映射网表、DRT/STA/SDF覆盖/仿真/功耗日志](results/all-variant-evidence.tar.gz)。
- [V10物理归档](results/dec_xor1-physical.tar.gz)、[V13物理归档](results/dec_xnor067-physical.tar.gz)、[V17物理归档](results/dec_preff-physical.tar.gz)：真实 ODB/DEF/SPEF/SDF/routed.v。
- 原始未重采样 VCD [V2](results/ao222_explicit-first32.vcd.gz)、[V10](results/dec_xor1-first32.vcd.gz)、[V13](results/dec_xnor067-first32.vcd.gz)、[V17 TT](results/dec_preff-first32.vcd.gz)、[V17 FF](results/FF-dec_preff-first32.vcd.gz)、[V17 SS](results/SS-dec_preff-first32.vcd.gz)，GTKWave 可读。
- 由 EXP027 根目录运行 bash decoder-optimization/scripts/reproduce_tt.sh，再运行 bash decoder-optimization/scripts/reproduce_corners.sh。[生成译码映射](scripts/decoder_variants.py)、[V17生成](scripts/preff_variant.py)、[角 Liberty 哈希](results/corner-liberty.sha256)。各步骤均实际执行；整理后的整包脚本未在新实例从头重复。
- 延时方式沿用 EXP027：真实 IOPATH/COND/INTERCONNECT typ，Icarus specify+逐接收端 inertial delay，1fs；setup/hold 独立 STA。功耗为 TT OpenSTA VCD/Liberty/SPEF估算，非晶体管级瞬态积分。

