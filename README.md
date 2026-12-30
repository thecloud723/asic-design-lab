# ASIC Design Lab | ASIC 电路设计实验室

使用公开 PDK 和开源 EDA，开展可独立复现的 ASIC 运算电路、标准单元、物理布局与 PPA 探索。目标是研究逻辑拓扑与真实物理实现的联合优化，而非只测逻辑门数或单元面积。

## 1. 研究方向与版本树

当前公开16个独立实验报告。 两个主研究方向：**低功耗FA标准单元**、**压缩树/乘加网络相对布局**；数字后端底座和模拟版图是辅助方向。FA文献总数8，其中5篇电路已做实际GDS/RC、1篇布局方法独立验证、2篇待全文。每篇技术路线内部独立使用V1/V2等编号；EXP编号/原路径保持不变，计划版本清楚标为待做。

```text
ASIC 算链物理优化
├─ 1. 低功耗 FA 标准单元设计（8篇核心论文）
│  ├─ FA-PTL16：2023 16T
│  │  ├─ V1/V2/V3：晶体管级、单行、双行 （历史版本保留，暂未公开）
│  │  ├─ V4：双行布线寻优、RC       EXP006/007
│  │  ├─ V5：DRC清零＋RC            EXP008
│  │  └─ V6：仅M1/M2，10-site DRC0＋RC  EXP021
│  ├─ FA-RAMESH16：2026 16T
│  │  ├─ V1：初始双行
│  │  ├─ V2：DRC清零＋RC            EXP009
│  │  ├─ V3：仅M1/M2，9-site DRC0＋RC   EXP020
│  │  └─ V4：低层金属单/双行比较    待做
│  ├─ FA-ICAST26：V1/V2 26T         EXP010
│  │  └─ V3：9T 30-site DRC0＋RC     EXP022
│  ├─ FA-FTGHFA21：V1 21T           EXP011
│  │  ├─ V2：局部DRC修复            未验收，暂未发布
│  │  └─ V3：M1/M2探索，未验收，暂未发布
│  ├─ LAY-ISEDA25：多行布局方法     EXP012
│  │  └─ V4：16-site DRC0＋RC        EXP024
│  ├─ FA-DIMC：V1 12T / V2 14T     EXP013/017
│  │  └─ V3：低层金属探索，未验收，暂未发布
│  └─ FA-GDI26 / FA-TGDI26：V0      缺原理图
├─ 2. 压缩树/乘加电路相对布局（TREE-CSA）
│  ├─ V1：2/8FA Cell PEX，理想线    EXP016
│  ├─ V2：2FA实际位置与全网RC       EXP018
│  ├─ V3：8FA实际位置与全网RC       EXP018
│  ├─ V4：Cell位置、朝向、间距寻优  待做
│  └─ V5：同面积/时序约束PPA寻优    待做
├─ 3. 开源数字后端实验底座
│  └─ FLOW-MUL8/V1：8×8 P&R/SPEF    EXP001
└─ 4. 模拟版图辅助探索
   └─ AN-CTLE/V1：CTLE版图＋AC前仿  （暂未公开独立报告）
```

## 2. 专题台账与实验报告

| 方向 | 专题入口 | 当前重点 |
|---|---|---|
| 1. FA标准单元设计 | [论文、V版本与实测数据](topics/standard-cell-fa.md) | 本轮4个公开低层金属候选完成带tap DRC0/LVS与RC，新16T 9-site 面积−10%、能量−1.38%、延时−2.01%；正式pin access待验 |
| 2. 相对布局与PPA | [位置/布线版本与数据](topics/arithmetic-physical.md) | 2/8FA全网RC已完成，8FA省能39.04%、延时+18.28%；下一阶段搜索位置/朝向/间距并满足相同目标时序 |
| 3. 开源数字流程底座 | [FLOW-MUL8/V1](experiments/EXP001-mul8/README.md) | 8×8组合乘法器实际P&R、SPEF、GDS及完整脚本 |
| 4. 模拟版图辅助 | 独立实验暂未公开 | 模拟版图与后仿相关方法（辅助，不占主线） |

每个专题按“论文方案→逻辑V版本→对应EXP证据”呈现，实验报告维护实际图片、脚本和数据；一级不重复大表。后续算术生成、近似计算、常系数复用、Agent/Harness等研究真正产出独立实验时再增加专题，避免空目录。

## Run the first experiment

Debian 13 x86-64；需要 Python、pip、curl、tar、dpkg-deb 和网络下载公共依赖。参见[安装脚本](setup/bootstrap.sh)与[依赖SHA256](setup/dependencies.sha256)。

```bash
git clone https://github.com/thecloud723/asic-design-lab.git
cd asic-design-lab
bash setup/bootstrap.sh
bash experiments/EXP001-mul8/run.sh
```

[EXP001的真实版图、数据与复现说明](experiments/EXP001-mul8/README.md)。初始实验的完整运行已实测；重建脚本记录已执行的流程，尚未在全新机器独立二次回归。

## Cell PEX / 单元及级联仿真

```bash
# 安装NumPy、Matplotlib到当前Python环境
python -m pip install numpy matplotlib
bash experiments/EXP009-Ramesh16T-DRC0/run.sh simulate
bash experiments/EXP016-fa-cascade/run.sh micro
bash experiments/EXP016-fa-cascade/run.sh csa
```
运行脚本恢复公开模型和仿真工具，可在每项实验 `src/` 直接查看、修改源码。历史归档有 GDS、RC、日志、数据及图，见 [ARTIFACTS.sha256](ARTIFACTS.sha256)。已复跑新16T 1fF及2FA R16，数值与历史一致；新机器完整下载恢复尚未二次验证。第三方许可见 [ASAP7 BSD-3-Clause](setup/ASAP7-LICENSE.txt)。

## Contribution / 协作

欢迎通过 Issue 交流实验思路、结果与复现问题。改进建议应附输入、约束、工具与模型版本、运行命令、功能/DRC/LVS/RC检查、对比数据和已知限制。贡献须有权公开，不接受受限工艺库、商业授权文件或非公开设计数据。第三方工具与PDK按原许可证使用；本仓库独立代码的整体许可证待明确。

