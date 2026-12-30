# EXP006 — 16T FA 双6T行，晶体管排列与过孔感知布线

> **所属论文/技术路线：** [查看论文思路、版本与实验汇总](../../topics/fa-papers/fa-ptl16.md)
>
> **逻辑版本：** `FA-PTL16/V4` · 双行排列、路由与过孔寻优 · [专题版本台账](../../topics/standard-cell-fa.md)。历史候选尚未按“Cell内部禁止M3及以上”新硬约束完成验收。
>
> EXP编号与原始报告、实验产物保持不变；逻辑V版本用于追踪设计变化。

公开 ASAP7 预测工艺的早期研究。使用 2×6T 行高432nm、每管2Fin；基于公开16T FA，枚举扩散共享、行排列与局部路由。实际生成941个GDS候选，108个独立DRC/LVS检查均LVS匹配。

| 候选 | 面积 µm² | DRC（几何+tap） | 线电容 fF |
|---|---:|---:|---:|
| 原10-site | .23328 | 54+2 | .9086 |
| A 10-site | .23328 | 7+2 | .8498 |
| B 12-site | .279936 | 5+2 | .9385 |

A维持面积，线电容减少6.47%，仍有DRC，不是全RC/功耗比较。后续固定面积清零内部几何DRC见[EXP008](../EXP008-fa-drc/README.md)。

| 单/双行实际版图对比 | 实际晶体管标注 |
| :---: | :---: |
| <a href="figures/single-double-row-comparison.png"><img src="figures/single-double-row-comparison.png" alt="单/双行实际版图对比" width="345"></a> | <a href="figures/10site-native-annotated.png"><img src="figures/10site-native-annotated.png" alt="实际晶体管标注" width="345"></a> |
| [原图](figures/single-double-row-comparison.png) | [原图](figures/10site-native-annotated.png) |

[复现归档](exp006-artifacts.tar.gz) 包含真实GDS、CDL、PEX、源码、日志、候选布局。可编辑[源码](src/)；解包至独立目录，在其中运行 `bash bootstrap_validator.sh` 下载固定版本公开deck，`PYTHONPATH=$PWD/py python reproduce.py` 再生成候选，`bash check.sh <候选目录>` 和 `bash pex_cap.sh <候选目录>` 做检验。新环境尚未完整二次验证；已保存最佳候选的真实结果。[归档校验](../../ARTIFACTS.sha256)
