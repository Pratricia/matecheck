# 盲测：只给读数，工具自己找故障

每个题都是随机挑真实工程、随机注入故障；被测工具拿不到答案，只拿得到：
两块板的连接器针表、设计网络表、以及一套按物理现象造出来的万用表读数。

读数由**独立的物理模型**生成（电压跌落、对地电阻、单侧上电、断地），不调用被测逻辑。

> 这是引擎级盲测：验证「给对读数能不能推对」，不替代实物验证。

- 题目：**20**，每题 **2** 处故障（seed=2，`python tools/blind.py --trials=20 --seed=2 --faults=2`）
- 全部答对：**20/20（100.0%）**
- 多报的故障总数：**0**（0 表示没有冤枉别的板/针）

## 按故障类型

| 类型 | 注入次数 | 定位正确 |
|---|---:|---:|
| BRIDGE | 22 | **22** |
| GROUND_OPEN | 2 | **2** |
| NO_OUTPUT | 1 | **1** |
| SHORT | 6 | **6** |
| SHORT_GND | 9 | **9** |

## 修复流程是否包含真正的坏件

- 有明确坏件的注入：**7**（分布在 7 题）
- 坏件出现在候选列表里（候选上限 8 个）：**6/7**
- 拆到第几个才找到（中位数）：**3**；最好 1，最差 3

## 明细

| # | 工程 | 注入（板·针·类型） | 工具结论 | 全对 | 多报 | 坏件在候选里 |
|---:|---|---|---|---:|---:|---|
| 1 | `usb-to-hid-touchscreen` | left·主板·7/8·BRIDGE；left·主板·1/3·SHORT_GND | 主板·7/8·BRIDGE；主板·1/3·SHORT_GND | ✅ | 0 | — |
| 2 | `k08-xiao-zhi-_board_v2` | right·对板·2/5·SHORT_GND；left·主板·7·SHORT | 主板·7·SHORT；对板·2/5·SHORT_GND | ✅ | 0 | 1/1 |
| 3 | `nas-ji-xiang-ji-hua` | right·对板·A6/1·SHORT_GND；right·对板·A4B9/B5·BRIDGE | 对板·1/A6·SHORT_GND；对板·A4B9/B5·BRIDGE | ✅ | 0 | — |
| 4 | `project_tqlhuqzt` | right·对板·1/6·BRIDGE；right·对板·4/3·SHORT_GND | 对板·1/6·BRIDGE；对板·3/4·SHORT_GND | ✅ | 0 | — |
| 5 | `project_ezuqhitc` | left·主板·2/11·BRIDGE；left·主板·1/6·BRIDGE | 主板·11/2·BRIDGE；主板·1/6·BRIDGE | ✅ | 0 | — |
| 6 | `project_ebmcznxd` | left·主板·1/4·BRIDGE；right·对板·5/6·BRIDGE | 主板·1/4·BRIDGE；对板·5/6·BRIDGE | ✅ | 0 | — |
| 7 | `hd-smart-motion-camera` | left·主板·2/3·BRIDGE；left·主板·5·SHORT | 主板·5·SHORT；主板·2/3·BRIDGE | ✅ | 0 | 0/1 |
| 8 | `project_qkowzfrl` | right·对板·3/4·BRIDGE；right·对板·5·SHORT | 对板·5·SHORT；对板·3/4·BRIDGE | ✅ | 0 | 1/1 |
| 9 | `project_uuorximp` | right·对板·4/5·BRIDGE；right·对板·3·SHORT | 对板·3·SHORT；对板·4/5·BRIDGE | ✅ | 0 | 1/1 |
| 10 | `project_lorblnaq` | right·对板·1/3·SHORT_GND；right·对板·6·GROUND_OPEN | 对板·6·GROUND_OPEN；对板·1/3·SHORT_GND | ✅ | 0 | — |
| 11 | `project_srfofqpu` | right·对板·A4B9·SHORT；right·对板·A6/A7·BRIDGE | 对板·A4B9·SHORT；对板·A6/A7·BRIDGE | ✅ | 0 | 1/1 |
| 12 | `project_jdhyneri` | left·主板·1/9·BRIDGE；left·主板·12·GROUND_OPEN | 主板·12·GROUND_OPEN；主板·1/9·BRIDGE | ✅ | 0 | — |
| 13 | `project_pbuzmulz` | right·对板·2/4·SHORT_GND；right·对板·1·SHORT | 对板·1·SHORT；对板·2/4·SHORT_GND | ✅ | 0 | 1/1 |
| 14 | `project_oemtvudl` | right·对板·1/16·BRIDGE；right·对板·4/9·BRIDGE | 对板·1/16·BRIDGE；对板·4/9·BRIDGE | ✅ | 0 | — |
| 15 | `project_fhuxgzbc` | left·主板·3/2·SHORT_GND；right·对板·5/6·BRIDGE | 主板·2/3·SHORT_GND；对板·5/6·BRIDGE | ✅ | 0 | — |
| 16 | `project_pljwmxch` | right·对板·6/7·BRIDGE；right·对板·3/8·BRIDGE | 对板·6/7·BRIDGE；对板·3/8·BRIDGE | ✅ | 0 | — |
| 17 | `project_eosflgat` | right·对板·2/1·SHORT_GND；left·主板·4·NO_OUTPUT | 主板·4·NO_OUTPUT；对板·1/2·SHORT_GND | ✅ | 0 | 1/1 |
| 18 | `project_qjdeovfd` | left·主板·B5/B7·BRIDGE；left·主板·A5/A7·BRIDGE | 主板·B5/B7·BRIDGE；主板·A5/A7·BRIDGE | ✅ | 0 | — |
| 19 | `project_gwlfoeko` | left·主板·5/17·BRIDGE；left·主板·11/1·SHORT_GND | 主板·17/5·BRIDGE；主板·1/11·SHORT_GND | ✅ | 0 | — |
| 20 | `project_cgwwdszh` | right·对板·5/7·BRIDGE；right·对板·4/8·BRIDGE | 对板·5/7·BRIDGE；对板·4/8·BRIDGE | ✅ | 0 | — |

## 错误分析

没有定位错误。

## 口径

- 全对：每一处注入的故障都被单独找到，板、类型一致，电源类按网络比对、其它按针号比对。
- 多报：除了正确结论之外多出来的故障条数。
- 坏件：注入时选定的那颗器件；只检查它有没有出现在修复流程的候选里。