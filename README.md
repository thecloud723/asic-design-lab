# ASIC Design Lab | ASIC 电路设计实验室

使用公开 PDK 和开源 EDA，开展可独立复现的 ASIC 运算电路、标准单元、物理布局与 PPA 探索。目标是研究逻辑拓扑与真实物理实现的联合优化，而非只测逻辑门数或单元面积。

## Research roadmap / 研究路线

- 算链拓扑与物理布局：生成门级网表、固定相对位置、真实布线、寄生提取、等功能 PPA 对比。
- 低功耗运算单元：FA、压缩器等公开电路拓扑，比较面积、全摆幅、驱动、RC、功耗。
- 算链生成与设计空间探索：部分积、压缩树、常系数运算、近似计算、物理反馈。
- 辅助模拟版图方法与可复现实验基础设施。

## Published experiments / 已发布实验

| 实验 | 内容 | 已验证结果 |
|---|---|---|
| [EXP001 — 8×8 unsigned multiplier](experiments/EXP001-mul8/README.md) | Yosys/ABC → OpenROAD → SPEF/STA → GDS | 281 mapped cells；65536组功能对拍通过；详细布线0违例，实际提取后WNS +1408.56ps（宽松2ns约束） |

更多单元级及算链实验在完成发布审查后追加。各实验保存完整运行入口、依赖版本、实际图件和测量数据；明确前仿、Cell PEX、全树 P&R/PEX 及签核的区别。ASAP7 是公开预测工艺，非可制造性或商业 signoff 认证。

## Run the first experiment

Debian 13 x86-64；需要 Python、pip、curl、tar、dpkg-deb 和网络下载公共依赖。参见[安装脚本](setup/bootstrap.sh)与[依赖SHA256](setup/dependencies.sha256)。

```bash
git clone https://github.com/thecloud723/asic-design-lab.git
cd asic-design-lab
bash setup/bootstrap.sh
bash experiments/EXP001-mul8/run.sh
```

[EXP001的真实版图、数据与复现说明](experiments/EXP001-mul8/README.md)。初始实验的完整运行已实测；重建脚本记录已执行的流程，尚未在全新机器独立二次回归。

## Contribution / 协作

欢迎通过 Issue 交流实验思路、结果与复现问题。改进建议应附输入、约束、工具与模型版本、运行命令、功能/DRC/LVS/RC检查、对比数据和已知限制。贡献须有权公开，不接受受限工艺库、商业授权文件或非公开设计数据。第三方工具与PDK按原许可证使用；本仓库独立代码的整体许可证待明确。

