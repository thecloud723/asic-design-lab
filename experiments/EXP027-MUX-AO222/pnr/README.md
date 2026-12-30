# EXP027 后端闭环｜同激励、真实布线 RC、零延时 vs SDF

2026-12-30 · [返回 RTL/综合实验](../README.md)

## 1. 结论

三个电路完成 ASAP7 RVT TT 布局、CTS、详细布线、OpenRCX SPEF 与 STA、SDF。**所有零延时及 SDF 延时仿真都通过 2048 拍独立穷举、16,384 拍长激励对拍，系数每512拍更新。** 最终注册输出功能性位翻转完全相同。原版与显式 AO222 的主要差别，是 AO 的译码信号竞争会在中间插入 zero-hot —— 产生确凿毛刺，即使实际最终数值的对应位不应变化。

### 物理实现（相同 die 10×10µm、core、引脚位置、500ps 时钟）

| 指标 | 原版 | V1 自由映射 AO | V2 显式 AO222 |
|---|---:|---:|---:|
| 实际 Cell 数（含 CTS/负载 Cell） | 129 | 169 | 169 |
| Cell 面积 µm²（由原 Liberty area 相加） | 23.35716 | 24.91722 | 25.58790 |
| 后布线 setup WNS ps | +184.12 | +110.80 | +109.30 |
| hold WNS ps | +69.12 | +67.60 | +85.28 |
| TNS ps | 0 | 0 | 0 |
| 详细布线 DRC（OpenROAD DRT） | 0 | 0 | 0 |
| RC segments | 914 | 1115 | 1007 |

输入采用对齐 TB 的 falling-edge launch（输入变化在下降沿，输入 max/min delay 0），输出 posedge capture；与上一轮综合级使用的理想 posedge input 约束区别明确。相同 floorplan、引脚固定、CTS buffer 集合，信号 M2–M7、时钟 M3–M7，实际布局自动完成。DRT 0 是布线检查不是完整 signoff DRC/LVS。

| 原版 MUX4 | V1 AO 自由映射 | V2 显式 AO222 |
|---|---|---|
| [![原版](mux4_original/openroad-layout.png)](mux4_original/openroad-layout.png) | [![V1](ao222_optimized/openroad-layout.png)](ao222_optimized/openroad-layout.png) | [![V2](ao222_explicit/openroad-layout.png)](ao222_explicit/openroad-layout.png) |

真实 OpenROAD 原生 ODB 界面导出图；显示实际标准单元与布线、PDN。没有以不完整的 GDS 代替 ODB：另行尝试 KLayout streamout 时出现 LEF via 名称识别告警，未将该 GDS 作为签核产物或图件提交，ODB、DEF、SPEF、SDF 为本轮正式证据。

## 2. 功耗：同一个后布线设计，两种 VCD

OpenSTA：载入实际 routed ODB 和 SPEF，propagated clock，read_vcd。2GHz，20ps 输入转换时间，输出负载3.898fF。两种模式都是**后布线网表（包含 CTS）**，只有仿真延时不同，不把综合网表 VCD 错用于 CTS 后网表。自由映射与显式映射分别和同一个原版对拍；原版重复两次功耗数据一致。

单位 µW。

| 版本 | 零延时 Comb | SDF Comb | Comb 增量 | 零延时 Total | SDF Total |
|---|---:|---:|---:|---:|---:|
| 原版 | 23.9213 | 23.9406 | +0.0193 | 252.2206 | 252.2291 |
| V1 自由映射 AO | 21.7004 | 23.4663 | +1.7658 | 255.6643 | 257.8924 |
| V2 显式 AO222 | 17.1262 | 18.4803 | +1.3541 | 252.0910 | 253.7379 |

- 零延时 V1 组合相比原版 −9.28%，SDF 后仅 −1.98%；V2 零延时 −28.41%，SDF 后仍 −22.81%。
- SDF 组合功耗因不同延时活动而变化：V1 +8.14%、V2 +7.91%、原版 +0.08%。
- **完整设计 Total 并没有降低**：V1 SDF 相对原版 +2.25%、V2 +0.60%。在这个小测试块里，59 个 FF 和独立 CTS 占大部分功耗，且不同布线负载造成时钟功耗差异（原版90.92、V1 96.64、V2 97.20 µW）。不能直接用组合收益等同全设计功耗收益。
- 引脚活动报告：原版485、V1 593、V2 580 个 VCD 注释引脚，各有2个未注释计数；工具的 report_unannotated 没有列出对应 pin 名称，保留原日志，不声明完整 100% 注释。功耗为 Liberty 的静态活动估计，包含实际 RC 负载，并非晶体管级时域能量积分。

[详细功耗 CSV](power_summary.csv)；[详细位翻转 CSV](toggle_summary.csv)。

## 3. 为什么稳态输出相同，毛刺却不同？

| 版本 | 零延时 pre-FF bus bit toggle | SDF pre-FF bus bit toggle | 额外 bit toggle | SDF 输出寄存器 bit toggle |
|---|---:|---:|---:|---:|
| 原版 | 45,366 | 45,492 | 126 (+0.28%) | 45,362 |
| V1 | 45,366 | 63,408 | 18,042 (+39.77%) | 45,362 |
| V2 | 45,366 | 57,392 | 12,026 (+26.51%) | 45,362 |

例如 C=9、sel=0，x 从3变成2，功能输出应该由 27（0x1B）变为18（0x12），两个数 bit4 均为1。

- 原版对应 bit4 在本次实际过渡中维持1。
- V2 显式 AO222，xp 的切换为100→000→010，在 6.430186ns 至6.482452ns 保持000约52.266ps。AO 输出 bit4 由1→0→1（6.469718ns 至6.530598ns），毛刺宽60.880ps。自由映射版本同一次变换出现17.825ps的 bit4 低脉冲。注册后最终值仍正确。
- 因此原先“输出功能值完全相同”的判断成立，**但不能推广成带延时的全部跳变次数相同**；选择编码的 bit 到达时间不等时，短暂 zero-hot 造成额外翻转。

| V1 自由映射真实 SDF 延时波形 | V2 显式 AO222 真实 SDF 延时波形 |
|---|---|
| [![V1](sim/free-SDF-GTKWave.png)](sim/free-SDF-GTKWave.png) | [![V2](sim/explicit-SDF-GTKWave.png)](sim/explicit-SDF-GTKWave.png) |

上图均为 GTKWave 实际仿真 VCD 截图（裁空白），非重绘。标记点为 bit4 毛刺开始。截图信号：公共 clk/sel/x/C、原版 mux_out 和 bit4、优化版 ao_out 和 bit4/对应输出 FF D，两个注册结果；V2 保留 xp 与三路数据，可直接观察 zero-hot。原始计算证据 [glitch_examples.json](glitch_examples.json)。

## 4. SDF 处理的真实边界

OpenSTA 输出后布线 SDF（1ps）包含
- MUX4：237 条无条件 IOPATH、432 条 COND IOPATH、304 条 INTERCONNECT；
- V1：305、145、372；
- V2：292、503、359；
每版另有 354 条 timingcheck（SETUP/HOLD/WIDTH）。

Icarus 12 原生 SDF INTERCONNECT 注释不支持，不能声称把完整 SDF 直接用传统 commercial simulator 的 `$sdf_annotate` 跑完。本次采用可审计的 **SDF→延时模型编译**（见 [sdf_compile.py](../sdf_compile.py)）：读取每个真实 SDF 的 typ 列，为每个物理实例生成完整无条件/条件 specify path，条件存在时无条件 arc 用 ifnone 表示回退；逐条校验 SDF driver/sink 与 routed netlist 的实际 net 对应，生成 point-to-point 连线延时，输出端口连线也纳入；1fs 仿真精度。所有 IOPATH/COND/INTERCONNECT 均转换，未使用任意经验延时。Icarus -gspecify 实际执行延时模型，单元逻辑使用实际 Liberty Boolean/FF 模型。Timingcheck 由 OpenSTA 独立完成，Icarus 不模拟 timing violation notifier/X；连线采用连续赋值 inertial 延时，极短脉冲过滤与商业仿真器的 transport/pulse rejection 口径可能不同。本结果真实地检验延时竞争方向，不是商业 SDF 签核。

## 5. 文件和复现

三版完整 [原版物理归档](mux4_original-physical.tar.gz)、[V1物理归档](ao222_optimized-physical.tar.gz)、[V2物理归档](ao222_explicit-physical.tar.gz)：placed/routed DEF、ODB、SPEF、原始 SDF、routed.v、SDF 转换后模型、DRC/STA/log 和覆盖日志。原始 SDF 亦直接链接：[原版](mux4_original/routed.sdf)、[V1](ao222_optimized/routed.sdf)、[V2](ao222_explicit/routed.sdf)。

- [自由映射零延时完整 VCD](sim/free-zero-activity.vcd.gz)；[显式 AO 零延时完整 VCD](sim/explicit-zero-activity.vcd.gz)。
- 后仿 32 拍原始窗口：[V1 VCD](sim/free-sdf-first32.vcd.gz)、[V2 VCD](sim/explicit-sdf-first32.vcd.gz)（保留完整 header 与前32拍，不重采样；[V1 GTKWave 会话](sim/free-sdf.gtkw)、[V2会话](sim/explicit-sdf.gtkw)）。
- 完整 SDF 16,384 拍波形体积较大（gzip 约35MB/31MB），公开仓库保留前32拍原始、未重采样 VCD 和全长功耗、toggle、仿真结果；运行 `bash run_pnr_all.sh` 可重新生成全长延时 VCD。公开产物按 [SHA256SUMS](SHA256SUMS) 校验。
- [原版 P&R log](mux4_original.log)｜[V1 P&R log](ao222_optimized.log)｜[V2 P&R log](ao222_explicit.log)；[SDF 转换覆盖](sdf_coverage.log)；[完整功耗和仿真日志](sim/)。

执行：
```bash
bash env/bootstrap.sh
bash run.sh
bash run_pnr_all.sh
```

脚本：[pnr.tcl](../pnr.tcl)、[run_pnr_all.sh](../run_pnr_all.sh)、[run_postroute.sh](../run_postroute.sh)、[SDF 编译](../sdf_compile.py)、[postroute TB](../src/tb_postroute.sv)、[功耗](../pnr_power.tcl)、[数据统计](../pnr_analyze.py)、[波形窗口](../wave_postroute.py)。所有阶段实际运行成功；环境恢复以及全包脚本未在另一个全新实例重跑。当前工作目录名在日志中脱敏处理。
