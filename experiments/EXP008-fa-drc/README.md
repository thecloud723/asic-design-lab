# EXP008 — 旧 16T FA 固定面积消除内部几何 DRC

> **所属论文/技术路线：** [查看论文思路、版本与实验汇总](../../topics/fa-papers/fa-ptl16.md)
>
> **逻辑版本：** `FA-PTL16/V5` · 固定底层修复；已知单元内部使用M2–M5，不满足新低层金属约束 · [专题版本台账](../../topics/standard-cell-fa.md)
>
> EXP编号与原始报告、实验产物保持不变；逻辑V版本用于追踪设计变化。

题目：基于公开16T pass-transistor FA（[Electronics 2023](https://doi.org/10.3390/electronics12153209)，原论文拓扑/作者版图请看原文），在公开 ASAP7 预测工艺进行独立版图实现。非原论文工艺复制或商业签核。

**真实版图（修复后）**

| 修复后真实 GDS | 同一 GDS 细金属示意 | 带实体 tap 的真实版图 |
| :---: | :---: | :---: |
| <a href="figures/Old16T-after-native.png"><img src="figures/Old16T-after-native.png" alt="修复后真实 GDS" width="240"></a> | <a href="figures/Old16T-after-layout.png"><img src="figures/Old16T-after-layout.png" alt="同一 GDS 细金属示意" width="240"></a> | <a href="figures/Old16T-tap-fixture-native.png"><img src="figures/Old16T-tap-fixture-native.png" alt="带实体 tap 的真实版图" width="240"></a> |
| [原图](figures/Old16T-after-native.png) | [原图](figures/Old16T-after-layout.png) | [原图](figures/Old16T-tap-fixture-native.png) |

| 指标 | 原始 A | 修复 |
|---|---:|---:|
| 行高/site/Fin | 双6T/10/2 | 双6T/10/2 |
| 名义面积 µm² | .23328 | .23328 |
| 内部几何DRC | 7 | 0 |
| 真实RC总能量 fJ（TT1fF） |1.063713|1.057751|
| 最大延时 ps |62.9025|62.4163|
| 不变输出毛刺 |10|10|

独立Cell仅剩2项tap检查，与实际两镜像6T tap拼接后开源DRC=0、body-aware LVS通过。未修改晶体管、FEOL/M1/V1；仅M2–M5局部重布线，逐层区域XOR确认底层一致。56有向转换、112稳态、64 arcs；实际相同两级2Fin驱动，TT0.7V1fF；另外0.5/2fF及FF/SS通过。

![真实RC测量对比](figures/Old16T-RC-comparison.png)

![负载曲线](figures/Old16T-load-sweep.png)

- [实测数据](figures/Old16T-RC-results.csv)
- [早期搜索归档](EXP008-drc-artifacts.tar.gz) · [最终DRC0与RC归档](EXP008-old16T-DRC0-supplement.tar.gz)
- [可编辑脚本（早期）](src/initial/) · [可编辑脚本（修复）](src/repair/)

复现：在独立工作目录解包最终修复归档；使用 [EXP006 公开验证环境](../EXP006-fa16-double-height/README.md)、[EXP009 工具链](../EXP009-Ramesh16T-DRC0/README.md)、`restore_experiment.sh` 和 `check314.sh` 按归档实际目录执行。解包得到原始及最终GDS/CDL、实际RC、数据、脚本和日志。公开归档已去除原本地路径，输出路径由脚本重新生成。真实后仿在原实验完成，新机器整套回归待验证。[公开归档校验](../../ARTIFACTS.sha256)
