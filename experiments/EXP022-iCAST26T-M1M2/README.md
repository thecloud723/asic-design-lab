# EXP022｜FA-ICAST26/V3：9T/7.5T 单元内部禁止 M3+ 的实际版图

> **所属论文/技术路线：** [查看论文思路、版本与实验汇总](../../topics/fa-papers/fa-icast26.md)
>
> 2026-12-30 · 父版本 [FA-ICAST26/V2a：EXP010 9T 18-site](../EXP010-iCAST26T/README.md) · [FA 总台账](../../topics/standard-cell-fa.md)

**结论：找到两个 9T、30-site、2Fin 的 M1/M2-only 实际 GDS，均仅剩单独 Cell 的 tap 上下文标记；其中主候选 seed57065 完成实体 tap 拼接，开源 DRC=0、独立及 body-aware LVS 匹配，真实 RC 后仿与六组 PVT/负载检查全部通过。** 主候选面积 0.524880 µm²，比原 9T 18-site 大 66.7%；同口径能量、延时略升。这是 26T 低层金属限制的可实现性证明，不是面积/PPA 优胜或商业库签核。9T 是本独立 ASAP7 试验的自定义高度，不声称可直接插入原生 7.5T/6T 库的 SITE 行。

原始拓扑来源：[iCAST 2025 26T FA](https://doi.org/10.1109/ICAST68191.2025.11300211)；[同作者学位论文全文](https://ir.lib.cyut.edu.tw/bitstream/310901800/45592/1/114CYUT0652005-002.pdf) Fig.4.2/4.3/5.3。本文复用 EXP010 的 RVT、2Fin、32个物理晶体管实例的 26T 拓扑（并行输出驱动及短接器件计数见前报告）。没有修改电路逻辑，没有复制原作者工艺版图。

## 1. 布局策略与实际探索

V2a 用连续 P/N active 和共栅 16 列，M2 横向、M3–M5 转层。仅将路由上限改成 M2 会消失原跨越中间 gate-contact 的自由度，M1 垂直走线又遇到相邻端口金属间距。V3 分三步：

1. 用原来的固定 18-site 连续 OD 基准，限制 M1 垂直/M2 横向、禁止 M3+，试 300 个种子，未找到路径；不等于理论无解。
2. 在原 Euler 共栅顺序中的供电节点与其他边界插入实际扩散断点及无 active 的布线列，每断点 2 sites。允许 M1 垂直过中间接触区，但所有跨越仅通过 V1。主候选保留原晶体管顺序，在列 1、5、8、10、12、14 后各插 2 sites，总 30 sites；与原 CDL 独立 LVS 比较。
3. 路由器分别约束 M1 相邻轨占用与 V1 间距（同轴≥18 nm，其他近邻 corner≥23 nm 的工程筛选），A* 路径内和已接受路径均检查过孔对。最终以真实 KLayout ASAP7 deck 判断，而不是代理度量。另枚举 P/N 共同 Euler 顺序、保留原 CDL。

| 搜索批次 | 实际尝试 | 结果 |
|---|---:|---|
| 原 18-site 9T 固定布局 | 300 | 无路由 |
| 9T 插入空列、硬 V1 初版 | 1,920 | 4 个实际 GDS，最好仅 1 个内部 V1.S.1 |
| 9T 改变共同 Euler 顺序 | 2,000 | 1 个实际 26-site GDS，2 个内部 V1.S.1，未独立 LVS/PEX |
| 9T 强化 M1/V1 硬约束（独立扫描） | 941 | 1 个实际 30-site GDS，内部0 |
| 7.5T 同拓扑 18–30 sites | 960 | 在试验的轨道/断点及路由器下无路由 |
| 另有预选及扩大通道的定点批搜 | 独立记录 | 6 个初选、其他真实候选；主候选 seed57065 来自定点批搜 |

没有将“没路由”解释为布线数学无解。尝试删除 seed42008 唯一违例的任一相邻 V1，两次均可使内部几何 DRC=0，却独立 LVS 不匹配，因此都拒绝。**DRC 清零绝不能替代 LVS。** 详细逐候选 CSV、实际 GDS、DRC 数据库及失败日志在归档中。

## 2. 真实版图

| KLayout 原始 GDS 显示 | 同 GDS 细金属示意 | 实体 tap 拼接原始显示 |
|---|---|---|
| <a href="figures/9T-30site-native.png"><img src="figures/9T-30site-native.png" width="240"></a> | <a href="figures/9T-30site-schematic.png"><img src="figures/9T-30site-schematic.png" width="240"></a> | <a href="figures/9T-30site-tap-native.png"><img src="figures/9T-30site-tap-native.png" width="240"></a> |
| 1620×324 nm，30-site | 真实图形，细金属仅为显示 | 1728×324 nm，共32 sites |

| 实体候选 | 尺寸 (nm) | 面积 µm² | DRC 单独 | tap 夹具 DRC | LVS / RC |
|---|---|---:|---|---|---|
| V2a 18site，历史允许高层 |972×324|.314928|2 tap|0|匹配、已测|
| V3 26site seed20464 |1404×324|.454896|8（6 V1+2 tap）|未做|独立匹配、已测|
| V3 26site Euler seed61291 |1404×324|.454896|4（2 V1+2 tap）|未做|未验证，不算成功|
| V3 30site seed42008 |1620×324|.524880|3（1 V1+2tap）|未做|删除 V1 后 LVS 失败，不算成功|
| **V3 30site seed57065** |1620×324|.524880|**2 tap / 0 geometry**|**0**（含实体tap总面积 .559872）|**独立+body-aware 匹配，均真实RC**|
| V3 30site seed81500 |1620×324|.524880|2 tap / 0 geometry|未做|尚未独立 LVS/PEX，不算完整验收|

实际层审计（主 Cell）：M1 52 merged polygons / 116748 nm²，M2 21 / 121770 nm²，V0 102，V1 56，LIG 18，LISD 46；**V2/M3/M4 及以上的层几何为0**，带 tap 也为0。生成器本身只有 M=[20,19]、VIA=[21]，但最终以 GDS 读回的 [层几何审计 JSON](audit.json) 为准。[主 GDS](gds/9T-30site.gds) · [tap GDS](gds/9T-30site-tap.gds) · [26site provisional GDS](gds/9T-26site-6DRC.gds) · [备用几何0 GDS](gds/9T-30site-alt.gds)。

### Pin access / LEF

5个信号 pin 均位于 M2，检查真实标注所在的连通 M2 polygon 是否容纳 18×18nm 的过孔及两侧 5nm enclosure；在 x 36nm 网格两种偏移下的访问候选数：

| Pin | x offset 0nm | x offset 18nm |
|---|---:|---:|
| A |16|17|
| B |10|11|
| CI |20|19|
| S |3|2|
| CO |3|2|

[几何 LEF draft](YANG26_V3_30.lef) 含 M1/M2 pin/OBS，仅供物理接入后续实验；未运行 OpenROAD detailed pin access，custom 9T row 没有 native SITE 认证，未验证完整标准行阵列/相邻 Cell 的所有方向拼接。真实 tap 夹具用的是 2-site 实体供电/衬底接触，不是忽略 tap 规则。重放主 Cell 几何对 tap fixture 内 child 的所有几何层 XOR=0：[日志](geometry_replay.txt)。

## 3. 同口径真实 RC 后仿

KLayout 0.30.14/开放 ASAP7 DRC/LVS/PEX，ngspice 44.2 BSIM-CMG，RVT 0.7V，25°C，各 1fF，Euler 全 56 个有向输入转换 / 57 稳定时间样本，150ps 间隔，输入源 25ps 全摆幅 ramp 即名义 20ps 10–90%，相同 2Fin 二级输入驱动。下面均为 57/57 稳态满足严格 90/10% 摆幅（两个输出均检查）、64条输出转换，能量包含 Cell 与输入/驱动供能。不可直接与 EXP009 的另一测序混比。

| 候选 | wire C fF / wire R数 | 总能量 fJ | 最差延时 ps | 最慢输出沿 ps | 毛刺数 |
|---|---|---:|---:|---:|---:|
| V2a 18site 原9T | .8169 / 334 |1.186995|59.667|12.642|3|
| V3 26site，未清 DRC | .8589 / 461 |1.206389|60.704|12.941|4|
| **V3 30site** | .9742 / 521 |**1.219798**|**61.565**|13.000|3|
| **V3 30site + 实体tap** | .9846 / 936 |**1.219038**|**61.548**|13.064|3|

主候选相对 V2a 同口径独立 Cell 能量 +2.76%、最差时延 +3.18%、名义面积 +66.67%。wire R 数是提取元件数，不是总串联电阻；完整拓扑在 PEX 文件中。输出沿仍较快，但不能宣称低能量优胜。

![同口径真实 RC 数据比较](figures/RC-comparison.png)

![同输入波形、实际 RC 后仿](figures/RC-waveforms.png)

### 负载/工艺角

| 条件 | 最差延时 ps | 总能量 fJ | 最慢输出沿 ps | 毛刺数 | 稳态 |
|---|---:|---:|---:|---:|---|
| TT 0.5fF |59.338|1.065459|9.595|4|57/57|
| TT 1fF |61.565|1.219798|13.000|3|57/57|
| TT 2fF |65.051|1.522071|19.297|2|57/57|
| FF 1fF |54.156|1.326188|10.972|4|57/57|
| SS 1fF |71.915|1.139077|15.536|3|57/57|
| TT 1fF 实体tap |61.548|1.219038|13.064|3|57/57|

![负载与角点后仿](figures/RC-corners-load.png)

[统一测量 CSV](measurements.csv) · [全部已完成 PVT/Load CSV](pvt_load.csv)。

## 4. 复现与结论

- [完整证据包](EXP022-artifacts-public.tar.gz)，SHA256 `28671c0e94eedb130dd6c7cd7e9e742400254d59c29f2d2c85751876bb23b6f0`。包括 GDS、CDL、真实 DRC/LVS/PEX 数据库、SPICE、56-transition JSON 与波形 CSV、逐种子搜索 CSV、失败尝试、脚本。公开预测 PDK 和 ngspice/OSDI 工具依赖不重复打包。
- 可编辑代码：[src](src/)，主入口 [replay_v3.sh](src/replay_v3.sh)；依赖同 EXP010 （使用实际验证的 KLayout 0.30.14 CLI 和同版本 Python，设置 VALIDATOR_DIR 与 SIMENV_DIR；工具安装参考 [EXP009 的公开依赖](../EXP009-Ramesh16T-DRC0/README.md)） 及可用的 ASAP7 KLayout Python 0.30.14、CLI、SPICE 环境。各关键步骤分别实际执行，主 seed 已重生成并验证所有几何层 XOR0；未执行全新环境端到端 bootstrap。
- `gen_low324_early.py` 是早期 9T V1 检查实现；后续 `gen_low324.py` 增加路径内 V1 历史。固定 26-site 的早期搜索结果按早期版本解释；30-site 主候选按后续版本重放。
- 工程结论：26T 的较强驱动需要保留，但强行去除高层布线导致面积大幅增大。现阶段 V3 仅证明两层金属可行。若继续优化，以实际 diffusion-sharing/Euler 重排、跨越中间 gate 接触的 M1 通道、合法 7.5T/6T 或双行、最小 site、相同 PVT/负载下的真实 PPA 为目标。不要再通过放开 M3+ 取得低 DRC。

[返回 FA 专题汇总](../../topics/standard-cell-fa.md) · [一级总览](../../README.md)
