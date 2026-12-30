# 2025 ISEDA｜多行标准单元布局方法

[返回FA专题总览](../standard-cell-fa.md) · [返回实验室总览](../../README.md)

路线ID：`LAY-ISEDA25` · 实验报告数：2个公开（V1–V4） · 更新：2026-12-30

## 1. 论文的研究对象与技术思路

不是新FA电路，而是多行自动布局算法：连接聚类→Z3行宽/跨行span求解→Euler扩散路径与DDB→模拟退火共栅及HPWL→A*布线与进化式重布。我们在公开旧16T拓扑上独立实现，并非复跑作者工业工具。

[Multi-Row Standard Cell Layout Synthesis with Enhanced Scalability（作者PDF）](https://yibolin.com/publications/papers/CELL_ISEDA2025_Guo.pdf)。工业库和作者专用代码未获得。

## 2. 我们做了什么、目前结果

V1枚举28,322种行划分、5,176种合法排列；HPWL代理最优下降11.27%，但9-site实际线C上升，DRC未过。V3局部修复至9项DRC。V4仅M1/M2的16-site双6T、面积0.373248µm²，真实tap DRC0/body-LVS和RC 1.051671fJ/63.182ps，面积较旧10-site高60%。

实验基于公开ASAP7预测工艺的独立实现，真实GDS/RC不等于原论文工艺复现或商业签核。

## 3. 版本演进与对应实验

| 版本 | 布局/设计变化 | 内部布线约束 | 状态/结果（不是同口径PPA总排名） | EXP证据 |
|---|---|---|---|---|
| `V1` | 行划分、Euler/共栅及HPWL代理枚举 | 未按M1/M2约束验收 | 独立方法实现，非原工业软件/库复跑 | [EXP012](../../experiments/EXP012-ISEDA25-multirow/README.md) |
| `V2a/V2b` | 9-site/10-site实际多行GDS候选 | 未按M1/M2约束验收 | 面积优先9-site仍21 DRC；10-site初始15 DRC | [EXP012](../../experiments/EXP012-ISEDA25-multirow/README.md) |
| `V3` | 10-site固定底层局部重布 | 未按M1/M2约束验收 | DRC15→9，RC 1.08910fJ/65.65ps；不及新16T | [EXP012](../../experiments/EXP012-ISEDA25-multirow/README.md) |
| `V4` | 在低层金属硬约束下验证分行、排列与布局方法 | 禁止M3及以上 | 双6T 16-site tap DRC0/body-LVS，1.05167fJ/63.18ps；面积+60%、CO pin access几何预筛待解决 | [EXP024](../../experiments/EXP024-ISEDA25-M1M2/README.md) |

V编号在本论文/路线内独立，EXP是永久证据包编号。多个V可共用一个EXP；版本和实验数不能相加。失败/未验收与待做明确区分。

## 4. 实验报告入口（2个公开）

- [EXP012-ISEDA25-multirow](../../experiments/EXP012-ISEDA25-multirow/README.md): 详细流程、实际图件及数据见该报告。
- [EXP024-ISEDA25-M1M2](../../experiments/EXP024-ISEDA25-M1M2/README.md): 详细流程、实际图件及数据见该报告。

## 5. 当前判断与下一步

说明HPWL及面积代理不能替代真实DRC/RC；CO端pin access预筛失败，继续寻优须同时约束真实路由，不宜单追面积。
