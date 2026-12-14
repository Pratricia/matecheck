# 盲测：只给读数，工具自己找故障

每个题都是随机挑真实工程、随机注入故障；被测工具拿不到答案，只拿得到：
两块板的连接器针表、设计网络表、以及一套按物理现象造出来的万用表读数。

读数由**独立的物理模型**生成（电压跌落、对地电阻、单侧上电、断地），不调用被测逻辑。

> 这是引擎级盲测：验证「给对读数能不能推对」，不替代实物验证。

- 题目：**15**，每题 **4** 处故障（seed=22，`python tools/blind.py --trials=15 --seed=22 --faults=4`）
- 全部答对：**15/15（100.0%）**
- 多报的故障总数：**0**（0 表示没有冤枉别的板/针）

## 按故障类型

| 类型 | 注入次数 | 定位正确 |
|---|---:|---:|
| BRIDGE | 33 | **33** |
| GROUND_OPEN | 6 | **6** |
| SHORT | 7 | **7** |
| SHORT_GND | 14 | **14** |

## 修复流程是否包含真正的坏件

- 有明确坏件的注入：**5**（分布在 5 题）
- 坏件出现在候选列表里（候选上限 8 个）：**5/5**
- 拆到第几个才找到（中位数）：**4**；最好 1，最差 8

## 明细

| # | 工程 | 注入（板·针·类型） | 工具结论 | 全对 | 多报 | 坏件在候选里 |
|---:|---|---|---|---:|---:|---|
| 1 | `project_nbrdteen` | left·主板·2/3·BRIDGE；right·对板·11·SHORT；left·主板·6/1·BRIDGE；right·对板·17·GROUND_OPEN | 对板·7·SHORT；对板·17·GROUND_OPEN；主板·2/3·BRIDGE；主板·1/6·BRIDGE | ✅ | 0 | 1/1 |
| 2 | `project_vpmlitpb` | left·主板·9/6·BRIDGE；right·对板·13/4·BRIDGE；right·对板·8/1·SHORT_GND；right·对板·2/10·BRIDGE | 主板·6/9·BRIDGE；对板·13/4·BRIDGE；对板·1/8·SHORT_GND；对板·10/2·BRIDGE | ✅ | 0 | — |
| 3 | `project_xbtjveum` | right·对板·A10/A7·BRIDGE；right·对板·A3/GND·SHORT_GND；right·对板·A4·SHORT；right·对板·B6/B5·BRIDGE | 对板·A4·SHORT；对板·B5/B6·BRIDGE；对板·A10/A7·BRIDGE；对板·A3/GND·SHORT_GND | ✅ | 0 | 1/1 |
| 4 | `project_tdidpuvw` | left·主板·B7/13·SHORT_GND；right·对板·B1A12·GROUND_OPEN；left·主板·B4A9·SHORT；right·对板·A6/A7·BRIDGE | 主板·A4B9·SHORT；对板·B1A12·GROUND_OPEN；主板·13/B7·SHORT_GND；对板·A6/A7·BRIDGE | ✅ | 0 | 1/1 |
| 5 | `project_cwhzlmyn` | left·主板·4/GND·SHORT_GND；left·主板·5/8·BRIDGE；left·主板·7/11·BRIDGE；right·对板·10/13·BRIDGE | 主板·4/GND·SHORT_GND；主板·5/8·BRIDGE；主板·11/7·BRIDGE；对板·10/13·BRIDGE | ✅ | 0 | — |
| 6 | `project_fczgfsko` | right·对板·9/GND·SHORT_GND；left·主板·7/13·BRIDGE；left·主板·16/12·BRIDGE；left·主板·6/19·BRIDGE | 对板·9/GND·SHORT_GND；主板·13/7·BRIDGE；主板·12/16·BRIDGE；主板·19/6·BRIDGE | ✅ | 0 | — |
| 7 | `project_yrslhery` | left·主板·A6/GND·SHORT_GND；right·对板·B7/B6·BRIDGE；right·对板·B4·SHORT；right·对板·B5/A7·BRIDGE | 对板·A4·SHORT；主板·A6/GND·SHORT_GND；对板·B6/B7·BRIDGE；对板·A7/B5·BRIDGE | ✅ | 0 | 1/1 |
| 8 | `project_ogqdarwe` | right·对板·9·GROUND_OPEN；left·主板·8/4·BRIDGE；left·主板·3/2·BRIDGE；right·对板·5/7·SHORT_GND | 对板·9·GROUND_OPEN；主板·4/8·BRIDGE；主板·2/3·BRIDGE；对板·5/7·SHORT_GND | ✅ | 0 | — |
| 9 | `project_pljwmxch` | left·主板·10/GND·SHORT_GND；right·对板·13/26·BRIDGE；left·主板·5/16·BRIDGE；right·对板·6/7·BRIDGE | 主板·10/GND·SHORT_GND；对板·13/26·BRIDGE；主板·16/5·BRIDGE；对板·6/7·BRIDGE | ✅ | 0 | — |
| 10 | `project_ezuqhitc` | right·对板·3·GROUND_OPEN；right·对板·A7/1·SHORT_GND；right·对板·A4B9·SHORT；right·对板·B6/B7·BRIDGE | 对板·3·GROUND_OPEN；对板·A4B9·SHORT；对板·1/A7·SHORT_GND；对板·B6/B7·BRIDGE | ✅ | 0 | — |
| 11 | `project_xbtehjcx` | left·主板·5/4·BRIDGE；left·主板·6/1·SHORT_GND；left·主板·2/9·BRIDGE；left·主板·8·GROUND_OPEN | 主板·8·GROUND_OPEN；主板·4/5·BRIDGE；主板·1/6·SHORT_GND；主板·2/9·BRIDGE | ✅ | 0 | — |
| 12 | `project_cmlrrthc` | right·对板·4/GND·SHORT_GND；left·主板·9/15·BRIDGE；left·主板·13/6·BRIDGE；right·对板·11/10·BRIDGE | 对板·4/GND·SHORT_GND；主板·15/9·BRIDGE；主板·13/6·BRIDGE；对板·10/11·BRIDGE | ✅ | 0 | — |
| 13 | `flip_cover_phone_mr_rk3562_new` | left·主板·67/GND·SHORT_GND；left·主板·47/34·BRIDGE；left·主板·77/13·BRIDGE；right·对板·23/48·BRIDGE | 主板·67/GND·SHORT_GND；主板·34/47·BRIDGE；主板·13/77·BRIDGE；对板·23/48·BRIDGE | ✅ | 0 | — |
| 14 | `project_jdhyneri` | right·对板·6/GND·SHORT_GND；right·对板·10·SHORT；right·对板·8·SHORT；right·对板·5/7·BRIDGE | 对板·8·SHORT；对板·10·SHORT；对板·6/GND·SHORT_GND；对板·5/7·BRIDGE | ✅ | 0 | 1/1 |
| 15 | `tai-shan-pai-1f-jin-shou-zhi-h` | right·对板·96/37·BRIDGE；right·对板·162/36·SHORT_GND；right·对板·52/109·BRIDGE；right·对板·221·GROUND_OPEN | 对板·221·GROUND_OPEN；对板·37/96·BRIDGE；对板·162/36·SHORT_GND；对板·109/52·BRIDGE | ✅ | 0 | — |

## 错误分析

没有定位错误。

## 口径

- 全对：每一处注入的故障都被单独找到，板、类型一致，电源类按网络比对、其它按针号比对。
- 多报：除了正确结论之外多出来的故障条数。
- 坏件：注入时选定的那颗器件；只检查它有没有出现在修复流程的候选里。