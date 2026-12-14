# 盲测：只给读数，工具自己找故障

每个题都是随机挑真实工程、随机注入故障；被测工具拿不到答案，只拿得到：
两块板的连接器针表、设计网络表、以及一套按物理现象造出来的万用表读数。

读数由**独立的物理模型**生成（电压跌落、对地电阻、单侧上电、断地），不调用被测逻辑。

> 这是引擎级盲测：验证「给对读数能不能推对」，不替代实物验证。

- 题目：**12**，每题 **1** 处故障（seed=9，`python tools/blind.py --trials=12 --seed=9 --faults=1`）
- 全部答对：**12/12（100.0%）**
- 多报的故障总数：**0**（0 表示没有冤枉别的板/针）

## 按故障类型

| 类型 | 注入次数 | 定位正确 |
|---|---:|---:|
| BRIDGE | 3 | **3** |
| GROUND_OPEN | 1 | **1** |
| SHORT | 5 | **5** |
| SHORT_GND | 3 | **3** |

## 修复流程是否包含真正的坏件

- 有明确坏件的题：**5**
- 坏件出现在候选列表里：**4/5**
- 拆到第几个才找到（中位数）：**2**；最好 1，最差 2

## 明细

| # | 工程 | 注入（板·针·类型） | 工具结论 | 全对 | 多报 | 坏件在候选里 |
|---:|---|---|---|---:|---:|---|
| 1 | `project_rklpjvki` | right·对板·8/4·BRIDGE | 对板·4/8·BRIDGE | ✅ | 0 | — |
| 2 | `project_jdhyneri` | left·主板·6/GND·SHORT_GND | 主板·6/GND·SHORT_GND | ✅ | 0 | — |
| 3 | `project_fhuxgzbc` | left·主板·1/2·BRIDGE | 主板·1/2·BRIDGE | ✅ | 0 | — |
| 4 | `project_dphkgvpf` | left·主板·1/4·BRIDGE | 主板·1/4·BRIDGE | ✅ | 0 | — |
| 5 | `project_uqrsykfg` | right·对板·A4B9·SHORT | 对板·A4B9·SHORT | ✅ | 0 | 是 |
| 6 | `drink-alarm` | left·主板·1·SHORT | 主板·1·SHORT | ✅ | 0 | 是 |
| 7 | `project_hbzjjqug` | left·主板·3/GND·SHORT_GND | 主板·3/GND·SHORT_GND | ✅ | 0 | — |
| 8 | `project_oemtvudl` | right·对板·11/GND·SHORT_GND | 对板·11/GND·SHORT_GND | ✅ | 0 | — |
| 9 | `wu-shua-dian-ji-kai-fa-ping-ta` | right·对板·2·SHORT | 对板·2·SHORT | ✅ | 0 | **否** |
| 10 | `nas-ji-xiang-ji-hua` | right·对板·1·GROUND_OPEN | 对板·1·GROUND_OPEN | ✅ | 0 | — |
| 11 | `project_gzzvrwqn` | left·主板·28·SHORT | 主板·28·SHORT | ✅ | 0 | 是 |
| 12 | `project_piufwkon` | left·主板·1·SHORT | 主板·1·SHORT | ✅ | 0 | 是 |

## 错误分析

没有定位错误。

## 口径

- 全对：每一处注入的故障都被单独找到，板、类型一致，电源类按网络比对、其它按针号比对。
- 多报：除了正确结论之外多出来的故障条数。
- 坏件：注入时选定的那颗器件；只检查它有没有出现在修复流程的候选里。