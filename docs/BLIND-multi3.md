# 盲测：只给读数，工具自己找故障

每个题都是随机挑真实工程、随机注入故障；被测工具拿不到答案，只拿得到：
两块板的连接器针表、设计网络表、以及一套按物理现象造出来的万用表读数。

读数由**独立的物理模型**生成（电压跌落、对地电阻、单侧上电、断地），不调用被测逻辑。

> 这是引擎级盲测：验证「给对读数能不能推对」，不替代实物验证。

- 题目：**20**，每题 **3** 处故障（seed=21，`python tools/blind.py --trials=20 --seed=21 --faults=3`）
- 全部答对：**20/20（100.0%）**
- 多报的故障总数：**0**（0 表示没有冤枉别的板/针）

## 按故障类型

| 类型 | 注入次数 | 定位正确 |
|---|---:|---:|
| BRIDGE | 22 | **22** |
| GROUND_OPEN | 12 | **12** |
| NO_OUTPUT | 2 | **2** |
| SHORT | 11 | **11** |
| SHORT_GND | 13 | **13** |

## 修复流程是否包含真正的坏件

- 有明确坏件的注入：**12**（分布在 11 题）
- 坏件出现在候选列表里（候选上限 8 个）：**10/12**
- 拆到第几个才找到（中位数）：**3**；最好 1，最差 8

## 明细

| # | 工程 | 注入（板·针·类型） | 工具结论 | 全对 | 多报 | 坏件在候选里 |
|---:|---|---|---|---:|---:|---|
| 1 | `usb-to-hid-touchscreen` | left·主板·8·GROUND_OPEN；left·主板·4/5·BRIDGE；left·主板·1/3·SHORT_GND | 主板·8·GROUND_OPEN；主板·4/5·BRIDGE；主板·1/3·SHORT_GND | ✅ | 0 | — |
| 2 | `project_srfofqpu` | left·主板·B4A9·SHORT；left·主板·A7/A6·BRIDGE；left·主板·B6/GND·SHORT_GND | 主板·A4B9·SHORT；主板·A6/A7·BRIDGE；主板·B6/GND·SHORT_GND | ✅ | 0 | 1/1 |
| 3 | `project_ebmcznxd` | left·主板·6/GND·SHORT_GND；left·主板·1/3·BRIDGE；right·对板·5/7·BRIDGE | 主板·6/GND·SHORT_GND；主板·1/3·BRIDGE；对板·5/7·BRIDGE | ✅ | 0 | — |
| 4 | `project_nkxlwrgx` | left·主板·A4B9·SHORT；left·主板·B6/A1B12·SHORT_GND；right·对板·B1A12·GROUND_OPEN | 主板·A4B9·SHORT；对板·B1A12·GROUND_OPEN；主板·A1B12/B6·SHORT_GND | ✅ | 0 | 1/1 |
| 5 | `project_dphkgvpf` | left·主板·1/8·SHORT_GND；right·对板·7·SHORT；left·主板·6/5·BRIDGE | 对板·7·SHORT；主板·1/8·SHORT_GND；主板·5/6·BRIDGE | ✅ | 0 | 0/1 |
| 6 | `project_oemtvudl` | right·对板·11/16·BRIDGE；right·对板·5/10·BRIDGE；left·主板·7/12·BRIDGE | 对板·11/16·BRIDGE；对板·10/5·BRIDGE；主板·12/7·BRIDGE | ✅ | 0 | — |
| 7 | `drink-alarm` | right·对板·12·GROUND_OPEN；left·主板·11·SHORT；right·对板·6/1·SHORT_GND | 主板·2·SHORT；对板·12·GROUND_OPEN；对板·1/6·SHORT_GND | ✅ | 0 | 1/1 |
| 8 | `flip_cover_phone_mr_rk3562_new` | left·主板·13·GROUND_OPEN；left·主板·8/2·BRIDGE；right·对板·4·SHORT | 对板·4·SHORT；主板·13·GROUND_OPEN；主板·2/8·BRIDGE | ✅ | 0 | 1/1 |
| 9 | `project_jdhyneri` | right·对板·8·SHORT；left·主板·4/GND·SHORT_GND；left·主板·11·SHORT | 对板·8·SHORT；主板·10·SHORT；主板·4/GND·SHORT_GND | ✅ | 0 | 1/1 |
| 10 | `project_qkowzfrl` | left·主板·5·SHORT；left·主板·4/1·SHORT_GND；left·主板·2·GROUND_OPEN | 主板·2·GROUND_OPEN；主板·5·SHORT；主板·1/4·SHORT_GND | ✅ | 0 | 1/1 |
| 11 | `k08-xiao-zhi-_board_v2_lcd2-0` | left·主板·12·GROUND_OPEN；right·对板·1/4·BRIDGE；right·对板·7·SHORT | 对板·7·SHORT；主板·12·GROUND_OPEN；对板·1/4·BRIDGE | ✅ | 0 | 0/1 |
| 12 | `project_lorblnaq` | right·对板·2/3·SHORT_GND；left·主板·6·GROUND_OPEN；left·主板·1/7·BRIDGE | 主板·6·GROUND_OPEN；对板·2/3·SHORT_GND；主板·1/7·BRIDGE | ✅ | 0 | — |
| 13 | `project_rklpjvki` | right·对板·6/3·BRIDGE；left·主板·8·GROUND_OPEN；left·主板·5/4·BRIDGE | 主板·8·GROUND_OPEN；对板·3/6·BRIDGE；主板·4/5·BRIDGE | ✅ | 0 | — |
| 14 | `hd-smart-motion-camera` | left·主板·20/9·SHORT_GND；right·对板·25·GROUND_OPEN；left·主板·7/27·BRIDGE | 对板·25·GROUND_OPEN；主板·20/9·SHORT_GND；主板·27/7·BRIDGE | ✅ | 0 | — |
| 15 | `project_gzzvrwqn` | left·主板·4·SHORT；left·主板·1·NO_OUTPUT；left·主板·20·GROUND_OPEN | 主板·1·NO_OUTPUT；主板·2·SHORT；主板·20·GROUND_OPEN | ✅ | 0 | 2/2 |
| 16 | `project_cmlrrthc` | right·对板·16/13·BRIDGE；right·对板·10/4·BRIDGE；right·对板·5/15·BRIDGE | 对板·13/16·BRIDGE；对板·10/4·BRIDGE；对板·15/5·BRIDGE | ✅ | 0 | — |
| 17 | `project_ndbmsoip` | right·对板·28·GROUND_OPEN；right·对板·B2/25·SHORT_GND；left·主板·A11/A2·BRIDGE | 对板·28·GROUND_OPEN；对板·25/B2·SHORT_GND；主板·A11/A2·BRIDGE | ✅ | 0 | — |
| 18 | `project_nwqxhitp` | left·主板·A5/GND·SHORT_GND；right·对板·A7/B6·BRIDGE；right·对板·B5/A6·BRIDGE | 主板·A5/GND·SHORT_GND；对板·A7/B6·BRIDGE；对板·A6/B5·BRIDGE | ✅ | 0 | — |
| 19 | `project_yinidgxb` | left·主板·8/GND·SHORT_GND；right·对板·5/7·BRIDGE；left·主板·1·NO_OUTPUT | 主板·1·NO_OUTPUT；主板·8/GND·SHORT_GND；对板·5/7·BRIDGE | ✅ | 0 | 1/1 |
| 20 | `project_tdidpuvw` | left·主板·A1B12·GROUND_OPEN；right·对板·A4B9·SHORT；left·主板·B7/B6·BRIDGE | 主板·A1B12·GROUND_OPEN；对板·A4B9·SHORT；主板·B6/B7·BRIDGE | ✅ | 0 | 1/1 |

## 错误分析

没有定位错误。

## 口径

- 全对：每一处注入的故障都被单独找到，板、类型一致，电源类按网络比对、其它按针号比对。
- 多报：除了正确结论之外多出来的故障条数。
- 坏件：注入时选定的那颗器件；只检查它有没有出现在修复流程的候选里。