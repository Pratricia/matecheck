# 盲测：只给读数，工具自己找故障

每个题都是随机挑真实工程、随机注入故障；被测工具拿不到答案，只拿得到：
两块板的连接器针表、设计网络表、以及一套按物理现象造出来的万用表读数。

读数由**独立的物理模型**生成（电压跌落、对地电阻、单侧上电、断地），不调用被测逻辑。

> 这是引擎级盲测：验证「给对读数能不能推对」，不替代实物验证。

- 题目：**40**，每题 **1** 处故障（seed=1，`python tools/blind.py --trials=40 --seed=1 --faults=1`）
- 全部答对：**40/40（100.0%）**
- 多报的故障总数：**7**（0 表示没有冤枉别的板/针）

## 按故障类型

| 类型 | 注入次数 | 定位正确 |
|---|---:|---:|
| BRIDGE | 11 | **11** |
| GROUND_OPEN | 5 | **5** |
| SHORT | 7 | **7** |
| SHORT_GND | 17 | **17** |

## 修复流程是否包含真正的坏件

- 有明确坏件的题：**6**
- 坏件出现在候选列表里：**3/6**
- 拆到第几个才找到（中位数）：**2**；最好 1，最差 4

## 明细

| # | 工程 | 注入（板·针·类型） | 工具结论 | 全对 | 多报 | 坏件在候选里 |
|---:|---|---|---|---:|---:|---|
| 1 | `project_cgwwdszh` | right·对板·3·SHORT | 对板·1·SHORT | ✅ | 0 | 是 |
| 2 | `project_yuzgzmsi` | left·主板·13/GND·SHORT_GND | 主板·13/GND·SHORT_GND | ✅ | 0 | — |
| 3 | `project_xzjfqtuy` | right·对板·B7/GND·SHORT_GND | 对板·B7/GND·SHORT_GND | ✅ | 0 | — |
| 4 | `k08-xiao-zhi-_board_v2_lcd2-0` | left·主板·7/2·SHORT_GND | 主板·2/7·SHORT_GND | ✅ | 0 | — |
| 5 | `project_ezuqhitc` | left·主板·12·GROUND_OPEN | 主板·12·GROUND_OPEN | ✅ | 0 | — |
| 6 | `project_biwxtbck` | left·主板·2/3·BRIDGE | 主板·2/3·BRIDGE | ✅ | 0 | — |
| 7 | `project_odswqsci` | right·对板·2/GND·SHORT_GND | 对板·2/GND·SHORT_GND | ✅ | 0 | — |
| 8 | `tai-shan-pai-1f-jin-shou-zhi-h` | right·对板·260·SHORT | 对板·256·SHORT | ✅ | 0 | **否** |
| 9 | `project_nbrdteen` | left·主板·14·GROUND_OPEN | 主板·14·GROUND_OPEN | ✅ | 0 | — |
| 10 | `project_nkxlwrgx` | right·对板·A7/B6·BRIDGE | 对板·A7/B6·BRIDGE | ✅ | 0 | — |
| 11 | `project_tdidpuvw` | right·对板·B6/13·SHORT_GND | 对板·13/B6·SHORT_GND | ✅ | 0 | — |
| 12 | `project_dxxgzktm` | right·对板·1/GND·SHORT_GND | 对板·1/GND·SHORT_GND | ✅ | 0 | — |
| 13 | `project_nwqxhitp` | left·主板·3/GND·SHORT_GND | 主板·3/GND·SHORT_GND | ✅ | 0 | — |
| 14 | `guang-zhou-da-xue-jin-chang-da` | left·主板·1/6·BRIDGE | 主板·1/6·BRIDGE | ✅ | 0 | — |
| 15 | `project_lorblnaq` | left·主板·A7/A6·BRIDGE | 主板·A6/A7·BRIDGE | ✅ | 0 | — |
| 16 | `drink-alarm` | right·对板·2/4·SHORT_GND | 主板·4/GND·SHORT_GND；对板·2/4·SHORT_GND | ✅ | 1 | — |
| 17 | `project_fhuxgzbc` | right·对板·2/7·BRIDGE | 对板·2/7·BRIDGE | ✅ | 0 | — |
| 18 | `project_edizmsvq` | right·对板·2/3·BRIDGE | 对板·2/3·BRIDGE | ✅ | 0 | — |
| 19 | `project_xbtehjcx` | left·主板·3/1·SHORT_GND | 主板·1/3·SHORT_GND | ✅ | 0 | — |
| 20 | `project_tagazvvm` | left·主板·4·GROUND_OPEN | 主板·4·GROUND_OPEN | ✅ | 0 | — |
| 21 | `project_pbuzmulz` | right·对板·3/4·SHORT_GND | 主板·4/GND·SHORT_GND；对板·3/4·SHORT_GND | ✅ | 1 | — |
| 22 | `flip_cover_phone_mr_rk3562_new` | left·主板·63/GND·SHORT_GND | 主板·63/GND·SHORT_GND | ✅ | 0 | — |
| 23 | `project_ebmcznxd` | right·对板·6/GND·SHORT_GND | 对板·6/GND·SHORT_GND | ✅ | 0 | — |
| 24 | `project_sjyllxgq` | right·对板·13·GROUND_OPEN | 对板·13·GROUND_OPEN | ✅ | 0 | — |
| 25 | `project_ebmdbmwy` | right·对板·2/4·SHORT_GND | 主板·4/GND·SHORT_GND；对板·2/4·SHORT_GND | ✅ | 1 | — |
| 26 | `project_msawjkiu` | right·对板·1·SHORT | 对板·1·SHORT；主板·2/GND·SHORT_GND | ✅ | 1 | **否** |
| 27 | `tai-shan-pai-1f-jin-shou-zhi-q` | right·对板·1·SHORT | 对板·1·SHORT；主板·4/GND·SHORT_GND | ✅ | 1 | 是 |
| 28 | `project_uqrsykfg` | left·主板·A9·SHORT | 主板·A4B9·SHORT | ✅ | 0 | 是 |
| 29 | `usb-to-hid-touchscreen` | left·主板·B4A9·SHORT | 主板·A4B9·SHORT | ✅ | 0 | — |
| 30 | `project_ndbmsoip` | left·主板·11·SHORT | 主板·10·SHORT | ✅ | 0 | **否** |
| 31 | `project_gfioqljv` | right·对板·A6/B7·BRIDGE | 对板·A6/B7·BRIDGE | ✅ | 0 | — |
| 32 | `project_srfofqpu` | right·对板·1/4·BRIDGE | 对板·1/4·BRIDGE | ✅ | 0 | — |
| 33 | `project_kuozfnpx` | left·主板·3/1·BRIDGE | 主板·1/3·BRIDGE | ✅ | 0 | — |
| 34 | `project_ogqdarwe` | left·主板·2/GND·SHORT_GND | 主板·2/GND·SHORT_GND | ✅ | 0 | — |
| 35 | `project_fnnvunik` | left·主板·4/3·BRIDGE | 主板·2/GND·SHORT_GND；主板·3/4·BRIDGE | ✅ | 1 | — |
| 36 | `project_gwlfoeko` | left·主板·17/1·SHORT_GND | 主板·1/GND/17·SHORT_GND | ✅ | 0 | — |
| 37 | `jiang-xie-tong-kuan-ping-heng-` | right·对板·3/GND·SHORT_GND | 对板·3/GND·SHORT_GND | ✅ | 0 | — |
| 38 | `project_yinidgxb` | right·对板·4·GROUND_OPEN | 对板·4·GROUND_OPEN | ✅ | 0 | — |
| 39 | `k08-xiao-zhi-_board_v2` | right·对板·4/3·BRIDGE | 主板·2/GND·SHORT_GND；对板·3/4·BRIDGE | ✅ | 1 | — |
| 40 | `project_jdhyneri` | right·对板·2/GND·SHORT_GND | 对板·2/GND·SHORT_GND | ✅ | 0 | — |

## 错误分析

没有定位错误。

## 口径

- 全对：每一处注入的故障都被单独找到，板、类型一致，电源类按网络比对、其它按针号比对。
- 多报：除了正确结论之外多出来的故障条数。
- 坏件：注入时选定的那颗器件；只检查它有没有出现在修复流程的候选里。