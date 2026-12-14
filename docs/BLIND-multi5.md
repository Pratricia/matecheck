# 盲测：只给读数，工具自己找故障

每个题都是随机挑真实工程、随机注入故障；被测工具拿不到答案，只拿得到：
两块板的连接器针表、设计网络表、以及一套按物理现象造出来的万用表读数。

读数由**独立的物理模型**生成（电压跌落、对地电阻、单侧上电、断地），不调用被测逻辑。

> 这是引擎级盲测：验证「给对读数能不能推对」，不替代实物验证。

- 题目：**5**，每题 **5** 处故障（seed=23，`python tools/blind.py --trials=5 --seed=23 --faults=5`）
- 全部答对：**5/5（100.0%）**
- 多报的故障总数：**0**（0 表示没有冤枉别的板/针）

## 按故障类型

| 类型 | 注入次数 | 定位正确 |
|---|---:|---:|
| BRIDGE | 16 | **16** |
| GROUND_OPEN | 3 | **3** |
| SHORT | 2 | **2** |
| SHORT_GND | 4 | **4** |

## 修复流程是否包含真正的坏件

- 有明确坏件的注入：**2**（分布在 2 题）
- 坏件出现在候选列表里（候选上限 8 个）：**1/2**
- 拆到第几个才找到（中位数）：**3**；最好 3，最差 3

## 明细

| # | 工程 | 注入（板·针·类型） | 工具结论 | 全对 | 多报 | 坏件在候选里 |
|---:|---|---|---|---:|---:|---|
| 1 | `project_gzzvrwqn` | left·主板·8/1·SHORT_GND；right·对板·15/21·BRIDGE；left·主板·2/14·BRIDGE；right·对板·18·GROUND_OPEN；right·对板·24·SHORT | 对板·18·GROUND_OPEN；对板·24·SHORT；主板·1/8·SHORT_GND；对板·15/21·BRIDGE；主板·14/2·BRIDGE | ✅ | 0 | 1/1 |
| 2 | `flip_cover_phone_mr_rk3562_new` | right·对板·67/91·BRIDGE；left·主板·31/99·BRIDGE；left·主板·1/100·BRIDGE；left·主板·66/97·BRIDGE；left·主板·88/96·BRIDGE | 对板·67/91·BRIDGE；主板·31/99·BRIDGE；主板·1/100·BRIDGE；主板·66/97·BRIDGE；主板·88/96·BRIDGE | ✅ | 0 | — |
| 3 | `project_ndbmsoip` | right·对板·21·SHORT；left·主板·30·GROUND_OPEN；right·对板·4/2·SHORT_GND；right·对板·7/9·BRIDGE；right·对板·6/40·BRIDGE | 对板·18·SHORT；主板·30·GROUND_OPEN；对板·2/4·SHORT_GND；对板·7/9·BRIDGE；对板·40/6·BRIDGE | ✅ | 0 | 0/1 |
| 4 | `project_dxxgzktm` | right·对板·3/19·SHORT_GND；left·主板·5/16·BRIDGE；right·对板·8/15·BRIDGE；left·主板·1/6·BRIDGE；right·对板·11/14·BRIDGE | 对板·19/3·SHORT_GND；主板·16/5·BRIDGE；对板·15/8·BRIDGE；主板·1/6·BRIDGE；对板·11/14·BRIDGE | ✅ | 0 | — |
| 5 | `tai-shan-pai-1f-jin-shou-zhi-h` | left·主板·195/36·SHORT_GND；left·主板·117/230·BRIDGE；right·对板·64·GROUND_OPEN；left·主板·76/161·BRIDGE；right·对板·94/104·BRIDGE | 对板·64·GROUND_OPEN；主板·195/36·SHORT_GND；主板·117/230·BRIDGE；主板·161/76·BRIDGE；对板·104/94·BRIDGE | ✅ | 0 | — |

## 错误分析

没有定位错误。

## 口径

- 全对：每一处注入的故障都被单独找到，板、类型一致，电源类按网络比对、其它按针号比对。
- 多报：除了正确结论之外多出来的故障条数。
- 坏件：注入时选定的那颗器件；只检查它有没有出现在修复流程的候选里。