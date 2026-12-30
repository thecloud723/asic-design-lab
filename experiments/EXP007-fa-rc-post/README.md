# EXP007 — 16T FA 的真实 Cell RC 后仿

> **所属论文/技术路线：** [查看论文思路、版本与实验汇总](../../topics/fa-papers/fa-ptl16.md)
>
> **逻辑版本：** `FA-PTL16/V4（RC实测证据）` · 多种16T布局及标准参考的后仿 · [专题版本台账](../../topics/standard-cell-fa.md)。历史候选尚未按“Cell内部禁止M3及以上”新硬约束完成验收。
>
> EXP编号与原始报告、实验产物保持不变；逻辑V版本用于追踪设计变化。

公开 ASAP7、KLayout提取与 ngspice。统一实际前级驱动与负载，比较16T不同布局与原库24T+两颗独立INV构成的正相输出。**三Cell组合不等于单独28T标准单元。** 后续单24T对照及完整数据见[EXP009](../EXP009-Ramesh16T-DRC0/README.md)。

![真实RC：能量分解、负载、延时和波形](figures/RC-comparison.png)

深色是 Cell VDD，浅色是输入源；实际驱动总能量包含输入端取能。旧16T A TT1fF为1.063713fJ、62.903ps，三Cell正相参考1.299178fJ、45.661ps；不同Fin、输出沿与面积，不能仅凭低管数判定系统级收益。

[全部结果CSV](EXP007_results.csv) · [真实RC归档](EXP007-fa-rc-artifacts.tar.gz) · [编辑源码](src/)

归档包含多个候选GDS、PEX、SPICE deck、准确统计与波形片段。解包后参照其中 reproduce.md；公开工具链恢复可参考[EXP009](../EXP009-Ramesh16T-DRC0/README.md)及[EXP006](../EXP006-fa16-double-height/README.md)。原存档路径已改为占位符，仿真脚本重生成deck；不改变RC与数据。[归档校验](../../ARTIFACTS.sha256)
