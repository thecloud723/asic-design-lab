# ASIC Design Lab | ASIC 电路设计实验室

使用公开 PDK 和开源 EDA，开展可独立复现的 ASIC 运算电路、标准单元、物理布局与 PPA 探索。目标是研究逻辑拓扑与真实物理实现的联合优化，而非只测逻辑门数或单元面积。

## 1. 研究方向

当前公开18个独立实验报告。三个主研究方向：**低功耗FA标准单元**、**压缩树/乘加网络相对布局**、**算术电路结构与映射优化**；数字后端底座和模拟版图是辅助方向。FA文献总数8，其中5篇电路已做实际GDS/RC、1篇布局方法独立验证、2篇待全文。每篇技术路线内部独立使用V1/V2等编号；EXP编号/原路径保持不变，计划版本清楚标为待做。

```text
ASIC 算链物理优化
├─ 1. 低功耗FA标准单元设计（8篇论文/路线）
├─ 2. 压缩树/乘加网络相对布局
├─ 3. 开源数字后端实验底座
├─ 4. 模拟版图辅助探索
└─ 5. 算术电路结构与映射优化
```

## 2. 专题台账与实验报告

| 方向 | 专题入口 | 当前重点 |
|---|---|---|
| 1. FA标准单元设计 | [论文、V版本与实测数据](topics/standard-cell-fa.md) | 本轮4个公开低层金属候选完成带tap DRC0/LVS与RC，Ramesh16T V4a 9-site 毛刺减少、TT1fF能量−11.95%；正式pin access待验 |
| 2. 相对布局与PPA | [位置/布线版本与数据](topics/arithmetic-physical.md) | 2/8FA全网RC已完成，8FA省能39.04%、延时+18.28%；下一阶段搜索位置/朝向/间距并满足相同目标时序 |
| 3. 开源数字流程底座 | [FLOW-MUL8/V1](experiments/EXP001-mul8/README.md) | 8×8组合乘法器实际P&R、SPEF、GDS及完整脚本 |
| 4. 模拟版图辅助 | 独立实验暂未公开 | 模拟版图与后仿相关方法（辅助，不占主线） |
| 5. 算术电路结构与映射 | [RTL 拓扑、翻转及 PPA](topics/arithmetic-microarchitecture.md) | MUX4 与 one-hot AO222；三版 P&R/RC/SDF、16,384 拍；显式 AO222 后仿组合功耗−22.8%、全设计+0.60% |

每个专题下设独立论文/技术路线页面，再按V版本连接对应EXP证据。一级总览只显示方向、总体进展及优先级；二级专题看论文清单、复现数量和横向数据；三级论文页看原理、版本演进与实验；四级EXP保存原始数据、图件和脚本。后续算术生成、近似计算、常系数复用、Agent/Harness等研究真正产出独立实验时再增加专题，避免空目录。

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

