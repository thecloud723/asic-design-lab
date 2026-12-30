# ASIC Design Lab | ASIC 电路设计实验室

使用公开 PDK 和开源 EDA，开展可独立复现的 ASIC 运算电路、标准单元、物理布局与 PPA 探索。目标是研究逻辑拓扑与真实物理实现的联合优化，而非只测逻辑门数或单元面积。

## Research roadmap / 研究路线

- 算链拓扑与物理布局：生成门级网表、固定相对位置、真实布线、寄生提取、等功能 PPA 对比。
- 低功耗运算单元：FA、压缩器等公开电路拓扑，比较面积、全摆幅、驱动、RC、功耗。
- 算链生成与设计空间探索：部分积、压缩树、常系数运算、近似计算、物理反馈。
- 辅助模拟版图方法与可复现实验基础设施。

## Topic ledgers / 二级专题台账

- [算链拓扑与物理实现](topics/arithmetic-physical.md)
- [FA：论文与标准单元数据汇总](topics/standard-cell-fa.md)

## Published experiments / 已发布实验

| 实验 | 内容 | 已验证结果 |
|---|---|---|
| [EXP001 — 8×8 unsigned multiplier](experiments/EXP001-mul8/README.md) | Yosys/ABC → OpenROAD → SPEF/STA → GDS | 281 mapped cells；65536组功能对拍通过；详细布线0违例，实际提取后WNS +1408.56ps（宽松2ns约束） |
| [EXP006 — 双行16T](experiments/EXP006-fa16-double-height/README.md) | 晶体管排列及过孔布线 | 10-site、线电容−6.47%，仍有DRC |
| [EXP007 — Cell RC 后仿](experiments/EXP007-fa-rc-post/README.md) | 真实驱动、负载 sweep、RC比较 | 旧16T 1.064fJ、62.90ps |
| [EXP008 — 旧16T DRC修复](experiments/EXP008-fa-drc/README.md) | 固定面积局部布线 | 实体tap DRC0，1.058fJ、62.42ps |
| [EXP009 — 新16T DRC/PEX](experiments/EXP009-Ramesh16T-DRC0/README.md) | 真正版图和三路公平RC对比 | 实体tap DRC0；.977fJ、58.30ps |
| [EXP010 — iCAST 26T](experiments/EXP010-iCAST26T/README.md) | 连续扩散、驱动恢复、DRC与PEX | 9T实体Tap DRC0，1.186fJ、59.66ps；7.5T仍有DRC |
| [EXP011 — FTGHFA 21T](experiments/EXP011-FTGHFA21T/README.md) | 交替极性、双行真布局、PEX | 1.264fJ、50.33ps；仍有几何DRC |
| [EXP012 — ISEDA多行布局](experiments/EXP012-ISEDA25-multirow/README.md) | 独立分行/路由搜索与局部修正 | 10-site，真实RC 1.089fJ、65.65ps；仍有DRC |
| [EXP013 — ISSCC 12T](experiments/EXP013-ISSCC12T/README.md) | pass-gate、实体Tap DRC0、真实PEX | 0.890fJ、153.90ps，但59/112未过严格摆幅，不能等价替换 |
| [EXP017 — 14T Sum 恢复](experiments/EXP017-fa14-restored/README.md) | 真实GDS，实体Tap DRC0，真实RC | 112/112全摆幅；1.002fJ、138.28ps，混合极性；仍不优于新16T |
| [EXP016 — 2/8FA级联](experiments/EXP016-fa-cascade/README.md) | 真实Cell PEX等功能对照 | 8FA新16T能量降低39.08%，延时增加29.29%；非全树RC |
| [EXP018 — 2/8FA完整物理布线](experiments/EXP018-fa-tree-physical/README.md) | 固定放置与真实布线、顶层DRC/LVS/PEX | 两网络DRC0/LVS match；8FA能量−39.04%，延时+18.28%，布局面积无优势 |

更多单元和算链实验在完成发布审查后追加。各实验保存完整运行入口、依赖版本、实际图件和测量数据；明确前仿、Cell PEX、全树 P&R/PEX 及签核的区别。ASAP7 是公开预测工艺，非可制造性或商业 signoff 认证。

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

