# EXP001 — ASAP7 8×8 无符号组合乘法器

> **逻辑版本：** `FLOW-MUL8/V1` · 开源数字后端实验底座；不属于单Cell版图 · [专题版本台账](../../README.md)
>
> EXP编号与原始报告、实验产物保持不变；逻辑V版本用于追踪设计变化。

**2026-12-27，首次完整流程已通过。** 目标是搭建可重现的开源物理设计底座，暂不在时序、面积或功耗上寻优。实验完全使用公开 ASAP7 预测工艺和独立生成的 8×8 无符号乘法器 RTL。

<a href="results/mul8-layout.png"><img src="results/mul8-layout.png" alt="真实 GDS 版图（KLayout 渲染）" width="520"></a>

[查看原尺寸版图](results/mul8-layout.png)

*图片由实际 OpenROAD routed DEF 与标准库 GDS 合并，KLayout 渲染。不是生成式示意图。die 12×12 µm，布局余量有意放宽，外围/上方大量空白与电源网格符合本次宽松约束。*

## 1. 结果

| 指标 | 实测值与解释 |
|---|---|
| 设计 | 纯组合 8×8 无符号乘法，16-bit 输出；没有 FF、没有物理时钟树 |
| 工艺库 | ASAP7 7.5-track，RVT，TT（0.7V），ORFS 公开版本 |
| 初步通用逻辑 / 映射后 | Yosys 通用门 347 个；ABC 真实库映射 281 个 Cell（29 类型） |
| 功能 | 独立 Python 依据 Liberty Boolean function 逐门传播，穷举 65,536 个输入组合、每个 16-bit 输出，全部等于 a×b |
| Die | 12×12 µm，144 µm² |
| Core | (0.756,0.810)–(11.232,11.070) µm，107.484 µm² |
| 标准单元面积 | 25.675 µm²，约 23.9% core utilization |
| 约束 | 虚拟时钟 2000 ps，输入输出延时为 0；输入 transition 20 ps，输出负载 3.898 fF |
| 全局/详细布线 | M2–M7 信号层；实际详细布线线长 658.30 µm（M2 280.08 / M3 303.90 / M4 48.82 / M5 25.50） |
| 详细布线 DRC | 最后一轮 OpenROAD detailed-router 违例 **0**，drc.rpt 为空；这不是独立全芯片 signoff DRC |
| 详细布线运行时间 | DRT 日志报告 6.90s（仅该阶段，不包含下载、初始化、综合和其他环节） |
| 提取 | OpenRCX 297 个 nets，SPEF 已生成 |
| 提取后 STA | 最坏路径 b[0]→p[15]，data arrival 591.44 ps；worst slack +1408.56 ps，TNS=0 |
| GDS | 合并标准单元实际 GDS 和布线 DEF；顶层 mul8，39 个层次 Cell，bbox 12×12 µm。无匹配缺失、无孤立 Cell |

**证据边界**：本次测得的是公开库＋宽松输入输出条件的组合电路，尚未优化。Boolean 检查是零延时逻辑，不是后仿真。OpenROAD 内部 detailed-router DRC 不等同商业 signoff DRC；未执行独立 GDS DRC/LVS、填充单元/完整 tapeout 流程、IR-drop、多 PVT 或基于活动的功耗评估；未把理论工艺结果外推到实际项目。

## 2. 可复现环境和执行步骤

- Linux Debian 13 x86_64，用户空间工具安装，无 Docker、无 sudo。
- OpenROAD `26Q4-4893-gc5dfe53e3a`，官方预编译 tar.gz，SHA256SUMS 验证通过。
- Yosys 0.52（fee39a3284c90249e1d9684cf6944ffbbcbb8f90），通过 Debian 官方包独立解包 yosys 与 yosys-abc。
- ASAP7 OpenROAD-flow-scripts 固定 commit `ab3f839e9229a2276ae3d50084233c7431d7bd2b`，仅下载必要 RVT/TT Liberty、LEF、GDS、RCX、供电网与 routing track 配置；不复制整套库到本仓库。
- KLayout Python 0.30.14（GDS 合并、渲染），NumPy 2.3.5（功能检查）。
- 观察到云端重连可能出现工作目录变化/消失，故固定依赖哈希、工具版本，保存脚本与成果。不依赖先前云电脑状态。全量 ORFS clone 因不必要的下载量中止，实际使用固定提交的必需平台文件与自建最小 Tcl 脚本。

在本仓库根目录运行（Debian13 环境）：

```bash
bash setup/bootstrap.sh
bash experiments/EXP001-mul8/run.sh
```

[bootstrap.sh](../../setup/bootstrap.sh) | [依赖 SHA256 清单](../../setup/dependencies.sha256) | [ASAP7 BSD-3-Clause 许可](../../setup/ASAP7-LICENSE.txt)。新机器完整重建命令尚未二次执行验证；本次工具、库和各阶段脚本实际执行成功，恢复脚本是将该过程固化。

| 阶段 | 实现 | 主要输出 |
|---|---|---|
| RTL | [mul8.v](mul8.v) | 原始设计 |
| SYN | [run_synth.sh](run_synth.sh)，Yosys synth / ABC | mapped mul8.v、mul8.json、synth.log |
| 功能对拍 | [check_function.py](check_function.py)，实际 Liberty 逻辑 | 65536 对输入全部通过 |
| Floorplan/placement | [run_pnr.tcl](run_pnr.tcl)，OpenROAD，fixed die / density 0.40 | placed.def |
| PDN / GRT / DRT | 实际采用 ASAP7 供电网、实际信号布线层 | global_route.def、routed.def、drc.rpt（0 违例） |
| 提取 / STA | OpenRCX，实际路由，读回 SPEF 再执行 STA | routed.spef、pnr.log |
| Stream / 图像 | [render_gds.py](render_gds.py)，KLayout DEF/LEF + 原库 GDS 合并 | mul8.gds、[真实 GDS 截图](results/mul8-layout.png) |

[完整实验产物压缩包](results/exp001-artifacts.tar.gz)：包含综合网表 JSON/Verilog、placed/global/routed DEF、SPEF、GDS、route guide、功能检查、DRC、综合/布局布线/输出 GDS 日志。日志仅将云端绝对工作目录替换为 `$LAB_ROOT`，指标不改。原始输出的 SHA256 校验见 [artifact-hashes.sha256](results/artifact-hashes.sha256)（其中日志为脱敏工作目录的版本）。

## 3. 关键问题与经验

1. 环境没有 Docker、Yosys、OpenROAD、KLayout。采用预编译可执行软件与 Python 包，避免编译大规模项目。用户空间运行足够完成当前实验。
2. ASAP7 个别压缩 Liberty 网络下载中断，重试并做 gzip 校验。实际 SYN 和 STA 使用 RVT TT 同一批库。
3. PDK 的 LEF 1000 DBU/µm 读入时 OpenROAD 有 36 个非整网格转换舍入警告；KLayout DEF 读入显示输入 DEF 与 GDS reader DBU（0.00025 µm）不一致的提示，已按物理坐标转换。后续高精度优化应专门复核该问题。
4. 详细布线首轮 21 处违例，迭代到 0。将 DRT 结果与真正 signoff 分开，不能把“GDS 已生成”理解成可流片。
5. **下一轮**：固定此次映射的 281 个门级单元与网表，在同一 die/约束下分别执行自由布局、按拓扑/bit 权重人工固定相对坐标、基于实际 RC 与时序寻找更优布局。加入活动数据后再比较功耗；不以单次宽松例程的成功替代目标工艺上的工程验证。

## 4. 来源

[OpenROAD 官方源码](https://github.com/The-OpenROAD-Project/OpenROAD)；[ORFS ASAP7 平台](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/tree/ab3f839e9229a2276ae3d50084233c7431d7bd2b/flow/platforms/asap7)；[ASAP7 PDK](https://github.com/The-OpenROAD-Project/asap7)；[Yosys](https://github.com/YosysHQ/yosys)；[KLayout](https://www.klayout.de/)。ASAP7 属于预测研究工艺，不可据此声明可制造性。
