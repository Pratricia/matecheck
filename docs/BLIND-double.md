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
| BRIDGE | 11 | **11** |
| GROUND_OPEN | 5 | **5** |
| SHORT | 8 | **8** |
| SHORT_GND | 16 | **16** |

## 修复流程是否包含真正的坏件

- 有明确坏件的题：**6**
- 坏件出现在候选列表里（候选上限 8 个）：**6/6**
- 拆到第几个才找到（中位数）：**3**；最好 1，最差 8

## 明细

| # | 工程 | 注入（板·针·类型） | 工具结论 | 全对 | 多报 | 坏件在候选里 |
|---:|---|---|---|---:|---:|---|
| 1 | `usb-to-hid-touchscreen` | left·主板·8/1·BRIDGE；right·对板·2/3·SHORT_GND | 主板·1/8·BRIDGE；对板·2/3·SHORT_GND | ✅ | 0 | — |
| 2 | `k08-xiao-zhi-_board_v2` | right·对板·7/1·SHORT_GND；right·对板·11·SHORT | 对板·2·SHORT；对板·1/7·SHORT_GND | ✅ | 0 | 是 |
| 3 | `nas-ji-xiang-ji-hua` | right·对板·A5/1·SHORT_GND；right·对板·2·GROUND_OPEN | 对板·2·GROUND_OPEN；对板·1/A5·SHORT_GND | ✅ | 0 | — |
| 4 | `project_xbtjveum` | left·主板·2/GND·SHORT_GND；left·主板·4·SHORT | 主板·4·SHORT；主板·2/GND·SHORT_GND | ✅ | 0 | 是 |
| 5 | `project_tqlhuqzt` | right·对板·2·SHORT；right·对板·3·GROUND_OPEN | 对板·2·SHORT；对板·3·GROUND_OPEN | ✅ | 0 | — |
| 6 | `project_ezuqhitc` | right·对板·4·GROUND_OPEN；left·主板·A9·SHORT | 对板·4·GROUND_OPEN；主板·A9·SHORT | ✅ | 0 | — |
| 7 | `project_ebmcznxd` | left·主板·3/GND·SHORT_GND；right·对板·7/6·BRIDGE | 主板·3/GND·SHORT_GND；对板·6/7·BRIDGE | ✅ | 0 | — |
| 8 | `hd-smart-motion-camera` | right·对板·27/9·SHORT_GND；right·对板·31·SHORT | 对板·30·SHORT；对板·27/9·SHORT_GND | ✅ | 0 | 是 |
| 9 | `project_qkowzfrl` | left·主板·2/4·SHORT_GND；right·对板·1·SHORT | 对板·1·SHORT；主板·2/4·SHORT_GND | ✅ | 0 | 是 |
| 10 | `project_uuorximp` | right·对板·6/1·BRIDGE；right·对板·2/GND·SHORT_GND | 对板·1/6·BRIDGE；对板·2/GND·SHORT_GND | ✅ | 0 | — |
| 11 | `project_cplibxoc` | left·主板·3/GND·SHORT_GND；left·主板·1/2·BRIDGE | 主板·3/GND·SHORT_GND；主板·1/2·BRIDGE | ✅ | 0 | — |
| 12 | `project_lorblnaq` | left·主板·B4·SHORT；right·对板·A6/A1·SHORT_GND | 主板·A4·SHORT；对板·A1/A6·SHORT_GND | ✅ | 0 | 是 |
| 13 | `project_srfofqpu` | right·对板·2/5·SHORT_GND；right·对板·4/1·BRIDGE | 对板·2/5·SHORT_GND；对板·1/4·BRIDGE | ✅ | 0 | — |
| 14 | `project_ogqdarwe` | left·主板·5/8·SHORT_GND；left·主板·10·GROUND_OPEN | 主板·10·GROUND_OPEN；主板·5/8·SHORT_GND | ✅ | 0 | — |
| 15 | `project_jdhyneri` | right·对板·1/3·BRIDGE；right·对板·10/11·SHORT_GND | 对板·1/3·BRIDGE；对板·10/11·SHORT_GND | ✅ | 0 | — |
| 16 | `project_pbuzmulz` | left·主板·3/2·BRIDGE；left·主板·1·SHORT | 主板·1·SHORT；主板·2/3·BRIDGE | ✅ | 0 | 是 |
| 17 | `project_fhuxgzbc` | left·主板·2·GROUND_OPEN；right·对板·6/4·BRIDGE | 主板·2·GROUND_OPEN；对板·4/6·BRIDGE | ✅ | 0 | — |
| 18 | `project_cwhzlmyn` | right·对板·5/GND·SHORT_GND；left·主板·3/7·BRIDGE | 对板·5/GND·SHORT_GND；主板·3/7·BRIDGE | ✅ | 0 | — |
| 19 | `project_qjdeovfd` | right·对板·3/2·BRIDGE；left·主板·4/GND·SHORT_GND | 对板·2/3·BRIDGE；主板·4/GND·SHORT_GND | ✅ | 0 | — |
| 20 | `project_gwlfoeko` | right·对板·4/6·BRIDGE；right·对板·1/GND·SHORT_GND | 对板·4/6·BRIDGE；对板·1/GND·SHORT_GND | ✅ | 0 | — |

## 错误分析

没有定位错误。

## 口径

- 全对：每一处注入的故障都被单独找到，板、类型一致，电源类按网络比对、其它按针号比对。
- 多报：除了正确结论之外多出来的故障条数。
- 坏件：注入时选定的那颗器件；只检查它有没有出现在修复流程的候选里。