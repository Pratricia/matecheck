# 盲测：只给读数，工具自己找故障

每个题都是随机挑真实工程、随机注入故障；被测工具拿不到答案，只拿得到：
两块板的连接器针表、设计网络表、以及一套按物理现象造出来的万用表读数。

读数由**独立的物理模型**生成（电压跌落、对地电阻、单侧上电、断地），不调用被测逻辑。

> 这是引擎级盲测：验证「给对读数能不能推对」，不替代实物验证。

- 题目：**3**，每题 **6** 处故障（seed=24，`python tools/blind.py --trials=3 --seed=24 --faults=6`）
- 全部答对：**3/3（100.0%）**
- 多报的故障总数：**0**（0 表示没有冤枉别的板/针）

## 按故障类型

| 类型 | 注入次数 | 定位正确 |
|---|---:|---:|
| BRIDGE | 13 | **13** |
| GROUND_OPEN | 2 | **2** |
| NO_OUTPUT | 1 | **1** |
| SHORT_GND | 2 | **2** |

## 修复流程是否包含真正的坏件

- 有明确坏件的注入：**1**（分布在 1 题）
- 坏件出现在候选列表里（候选上限 8 个）：**1/1**
- 拆到第几个才找到（中位数）：**7**；最好 7，最差 7

## 明细

| # | 工程 | 注入（板·针·类型） | 工具结论 | 全对 | 多报 | 坏件在候选里 |
|---:|---|---|---|---:|---:|---|
| 1 | `tai-shan-pai-1f-jin-shou-zhi-h` | left·主板·256·NO_OUTPUT；right·对板·125/135·BRIDGE；right·对板·31/153·BRIDGE；left·主板·114/157·BRIDGE；left·主板·151/36·SHORT_GND；left·主板·184·GROUND_OPEN | 主板·184·GROUND_OPEN；主板·256·NO_OUTPUT；对板·125/135·BRIDGE；对板·153/31·BRIDGE；主板·114/157·BRIDGE；主板·151/36·SHORT_GND | ✅ | 0 | 1/1 |
| 2 | `project_gzzvrwqn` | right·对板·2/1·SHORT_GND；left·主板·3/12·BRIDGE；right·对板·5/8·BRIDGE；right·对板·25·GROUND_OPEN；left·主板·14/17·BRIDGE；left·主板·9/15·BRIDGE | 对板·25·GROUND_OPEN；对板·1/2·SHORT_GND；主板·12/3·BRIDGE；对板·5/8·BRIDGE；主板·14/17·BRIDGE；主板·15/9·BRIDGE | ✅ | 0 | — |
| 3 | `flip_cover_phone_mr_rk3562_new` | left·主板·20/28·BRIDGE；right·对板·74/90·BRIDGE；left·主板·29/45·BRIDGE；left·主板·48/99·BRIDGE；left·主板·23/52·BRIDGE；right·对板·39/87·BRIDGE | 主板·20/28·BRIDGE；对板·74/90·BRIDGE；主板·29/45·BRIDGE；主板·48/99·BRIDGE；主板·23/52·BRIDGE；对板·39/87·BRIDGE | ✅ | 0 | — |

## 错误分析

没有定位错误。

## 口径

- 全对：每一处注入的故障都被单独找到，板、类型一致，电源类按网络比对、其它按针号比对。
- 多报：除了正确结论之外多出来的故障条数。
- 坏件：注入时选定的那颗器件；只检查它有没有出现在修复流程的候选里。