# EXP027｜MUX4 与 one-hot AO222 选择电路的低翻转系数实验

> 2026-12-30 · RTL-MUX-AO/V1（自由综合）/V2（显式 AO222） · [专题入口](../../topics/arithmetic-microarchitecture.md)
> 使用公开 ASAP7 预测工艺、独立生成的测试 RTL 与激励；非商业工艺或产品签核。

> **已完成后续物理闭环：** [布局布线、SPEF、SDF 后仿、实际毛刺与功耗对比](pnr/README.md)。以下综合级数据保留为前序阶段，勿与后布线数据混用。

**2026-12-31 边界修正：** 原 RTL 缺 MUX2 后 FF，完整 PPA 不代表用户要求的结构。请优先读取 [EXP027B 修正寄存器边界，五版完整后仿实测](corrected-pipeline/README.md)。旧结果作为不同架构对照保留。

**最新 EXP027C：** [coef_vld 两级 ICG，五版完整后仿及功耗比较](clock-gated/README.md)，系数 FF 已门控；优先用于低翻转系数场景。

**2027-01-01 EXP027D（最新实际 DUT 口径）：** [两层结构及五版 DUT 单独功耗](dut-scope/README.md)。外层 x/y FF 与共同 CTS 单列，MUX4 16.948µW，自由 OAI222 13.266µW（−21.73%）。

## 1. 问题与结论

原电路：4 路 8bit MUX2 → MUX4；新电路：3 路 8bit MUX2 + x 译码为 one-hot/zero-hot → AO222。两路同输入、相同输入和输出寄存器，暂不接加法树；系数低翻转、x 高频变化。原先的零值选择仍可通过 xp=000 实现。保留原会话 ZIP 的四个 RTL/TB 文件。

| sel | x=00 | x=01 | x=10 | x=11 |
|---|---|---|---|---|
| 0 | 0 | C | 2C | 3C |
| 1 | -3C | -2C | -C | 0 |

**功能性翻转完全一致；新方案在本次自由映射的组合功耗略降，但面积和延时增加。强制映射到真正 AO222 Cell 的版本组合功耗下降更明显（约 25.8%），代价是时序和面积。** 这是零延时活动驱动的综合级估算，不能代替带 SDF、真实互连及后仿功耗。

## 2. 真实 HDL 仿真与 GTKWave 截图

- Icarus Verilog 12.0：原始 TB 通过；另增加独立算术 golden（8bit 补码截位），穷举 256 种 C × 8 种 sel/x，2048 拍全部正确。
- 长激励 16,384 拍，500ps 周期（2GHz），每 512 拍刷新 C 和 sel（同组所有 ±倍数由 C 生成，8bit wrap）；x 每拍由固定 seed LFSR 更新。RTL、自由映射 Cell 零延时及显式 AO222 映射零延时均独立验证 16,384/16,384 正确。有效采样之前等候寄存器初始化，尾部冲刷流水。
- 原始共享 syn_top 用于对拍；综合独立执行三个设计，避免 DC/Yosys 合并等价逻辑。

**原生波形工具截图**（GTKWave 3.3.121 打开 Icarus 实际 VCD，并截取窗口，裁去空白。非绘图模型/非重绘。上 MUX4，下 AO222，每组完整端口、输入寄存器、数据分支、选择信号和输出。）数值为 16 进制补码。

| 8192 拍（0〜约4.096µs；约16个系数周期） | 32 拍（248〜264ns；跨系数更新） |
|---|---|
| [![长波形](results/MUX_AO_8192cycles_GTKWave.png)](results/MUX_AO_8192cycles_GTKWave.png) | [![局部波形](results/MUX_AO_32cycles_GTKWave.png)](results/MUX_AO_32cycles_GTKWave.png) |

[VCD 长波形 RTL](results/rtl-activity.vcd.gz) | [自由映射门级 VCD](results/gate-activity.vcd.gz) | [显式 AO222 门级 VCD](results/explicit-activity.vcd.gz) | [GTKWave 信号会话](results/wave-all.gtkw)。下载 gzip 后解压为 VCD，GTKWave 打开 VCD + 会话即可复查全部信号。

实际 VCD 统计（全程含初始稳定和最后冲刷，除以 16,384 激励拍；只统计已知到已知的位跳变）：

| 信号 | 位翻转次数 | 每 bit 每拍 |
|---|---:|---:|
| x | 16,288 | 0.497070 |
| C | 112 | 0.000854 |
| sel | 32 | 0.001953 |
| 原版 d0/d1/d2/d3 | 112/146/110/140 | 约0.00084～0.00111 |
| 新版 d0/d1/d2 | 134/148/160 | 约0.00102～0.00122 |
| xp[2:0] | 20,364 | 0.414307 |
| MUX4 组合输出 | 45,366 | 0.346115 |
| AO222 组合输出 | 45,366 | 0.346115 |
| 两路输出寄存器 | 均45,362 | 均0.346085 |

[全部 RTL toggle CSV](results/rtl-toggle.csv)。组合稳定输出和寄存输出翻转完全相同；个别低频 MUX2 分支的活动不同，不能宣称每个内部节点都必然降低。

## 3. ASAP7 综合、STA、活动功耗

统一 Yosys 0.52/ABC、ASAP7 7.5T RVT TT（0.7V），OpenROAD 26Q4-4893-gc5dfe53e3a/OpenSTA。输入 transition 20ps，输出 3.898fF，时钟 500ps，输入输出 delay 为0，理想时钟，未布线，无导线 RC。使用同批 5 个 Liberty 文件；面积来自实际 mapped JSON 对应 Liberty area。所有门级活动应用 read_vcd，453/561/548 个引脚注释，无未注释引脚；功耗包含单元内部/开关/漏电，不含真实时钟树和互连 RC。

| 指标 | 原版 自由映射 | AO222 自由映射 V1 | 显式 AO222 V2 |
|---|---:|---:|---:|
| 总 Cell 数 | 113 | 153 | 153 |
| DFF | 59 | 59 | 59 |
| Comb Cell 数 | 54 | 94 | 94 |
| 总面积 µm² | 21.84084 | 23.34258 | 23.98410 |
| Comb 面积 µm² | 4.63644 | 6.13818 | 6.77970 |
| WNS ps | +264.91 | +198.28 | +185.39 |
| TNS ps | 0 | 0 | 0 |
| Comb internal µW | 6.8774 | 4.7911 | 5.5545 |
| Comb switching µW | 12.6022 | 12.8096 | 8.9002 |
| Comb total µW | 19.4844 | 17.6055 | 14.4625 |
| Seq total µW | 141.4559 | 141.4598 | 141.7492 |
| Total µW | 160.9403 | 159.0653 | 156.2116 |

自由综合并未映射为真实 MUX4/AO222：ASAP7 该批库无 MUX4，有 AO222x2；ABC 自由映射原版主要 OAI221/OA22，优化版使用 A2O1A1I/NOR3/NOR2 等。V2 显式例化 8 个 AO222x2_ASAP7_75t_R，其他逻辑继续自由映射；8 个目标 cell 在综合网表中实际保留。V2 较原版 Comb 功耗−25.77%、总功耗−2.94%、Comb 面积+46.23%、WNS 减少79.52ps（均满足 500ps）。V1 较原版 Comb 功耗−9.64%、总功耗−1.17%、Comb 面积+32.39%、WNS 减少66.63ps。实际系数慢变、x 快变条件下评估的数据不能直接外推复杂滤波器。

[汇总 CSV](results/summary.csv) | [Cell 类型/数量/面积](results/cell-count.csv)

| 版本 | 综合网表 | 综合 | STA | VCD 功耗 |
|---|---|---|---|---|
| 原版 | [mapped.v](results/mux4_original-mapped.v) | [log](results/mux4_original-synth.log) | [log](results/mux4_original-sta.log) | [log](results/mux4_original-power.log) |
| V1 | [mapped.v](results/ao222_optimized-mapped.v) | [log](results/ao222_optimized-synth.log) | [log](results/ao222_optimized-sta.log) | [log](results/ao222_optimized-power.log) |
| V2 | [mapped.v](results/ao222_explicit-mapped.v) | [log](results/ao222_explicit-synth.log) | [log](results/ao222_explicit-sta.log) | [log](results/ao222_explicit-power.log) |

## 4. 复现

源码：[原版](src/mux4_original.v)、[V1](src/ao222_optimized.v)、[V2](src/ao222_explicit.v)、[共享 top](src/syn_top.v)、[V2 top](src/syn_top_explicit.v)、[原 TB](src/tbtop.v)、[长激励与独立 golden](src/tb_compare.sv)。

```bash
bash env/bootstrap.sh
bash run.sh
```

[环境恢复脚本](env/bootstrap.sh)（固定公开下载地址）和 [SHA256](env/dependencies.sha256)、[全流程脚本](run.sh)，[STA](sta.tcl)、[活动功耗](power.tcl)、[显式 AO222 功耗](power_explicit.tcl)、[VCD/面积/时序统计](analyze.py)。Python 需要 numpy、matplotlib（仅用于数据解析和绘图）；真实仿真/综合工具按脚本下载并校验，不提交工具和库本体。运行后生成原始 VCD、mapped JSON、Verilog、log、CSV、可视化图。原始 VCD 可用 GTKWave 自行查看。报告中的 PNG 是实拍 GTKWave 原生窗口，不是 analyze.py 数据重绘。工具截图采用 [GTKWave 会话](results/wave-all.gtkw) 和 [时间窗 Tcl](results/long.tcl)、[局部窗 Tcl](results/short.tcl)。本次独立云环境初始化、各阶段顺序执行成功，归档脚本在已恢复环境重新执行验证；未在又一全新环境重跑。

## 5. 后续

1. 实际门级 SDF 仿真（包含 Cell 路径延时、真实拓扑和输入 AT skew）比较毛刺。当前 VCD 零延时，不能从它推断真实毛刺。
2. 固定低频系数 MUX2 后的寄存方式（若采用实际滤波器的 MUX2 后打拍，需要在两个结构中对应保持管线），再评估仅高频 datapath 功耗。
3. 使用实际库中的 MUX4 与 AO222，并逐 bit 对应信号和负载，做映射约束或显式例化的公平比较；再 APR、SPEF、SDF 后仿及功耗。


## 2026-12-31 更新：译码毛刺优化 V3–V17

[15 个真实物理版本的完整对比](decoder-optimization/README.md)：V17 将译码移到现有输入寄存器前，无额外流水级，组合功耗 15.09µW、额外 AO bit toggle 80、TT WNS +183.58ps、SS WNS +10.58ps，SS 修正采样后全长对拍 PASS。

## 2027-01-02 更新：复核输入相邻转移的影响

[EXP027D 随机输入转移覆盖补充实验](dut-scope/transition-replay/README.md)：原 trace 仅 8/16 转移，新 trace 正负两组均 16/16；保持原布局布线与系数时钟，SDF 后仿 MUX4 17.254、自由映射 OAI222 12.821 µW（DUT-only −25.69%），16,384 拍零错误。
