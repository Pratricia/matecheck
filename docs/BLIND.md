# 盲测：只给读数，工具自己找故障

每个题都是随机挑真实工程、随机注入故障；被测工具拿不到答案，只拿得到：
两块板的连接器针表、设计网络表、以及一套按物理现象造出来的万用表读数。

读数由**独立的物理模型**生成（电压跌落、对地电阻、单侧上电、断地），不调用被测逻辑。

> 这是引擎级盲测：验证「给对读数能不能推对」，不替代实物验证。

- 题目：**60**，每题 **1** 处故障（seed=1，`python tools/blind.py --trials=60 --seed=1 --faults=1`）
- 全部答对：**60/60（100.0%）**
- 多报的故障总数：**0**（0 表示没有冤枉别的板/针）

## 按故障类型

| 类型 | 注入次数 | 定位正确 |
|---|---:|---:|
| BRIDGE | 21 | **21** |
| GROUND_OPEN | 10 | **10** |
| NO_OUTPUT | 1 | **1** |
| SHORT | 11 | **11** |
| SHORT_GND | 17 | **17** |

## 修复流程是否包含真正的坏件

- 有明确坏件的题：**11**
- 坏件出现在候选列表里（候选上限 8 个）：**8/11**
- 拆到第几个才找到（中位数）：**3**；最好 1，最差 8

## 明细

| # | 工程 | 注入（板·针·类型） | 工具结论 | 全对 | 多报 | 坏件在候选里 |
|---:|---|---|---|---:|---:|---|
| 1 | `project_cgwwdszh` | right·对板·5·SHORT | 对板·1·SHORT | ✅ | 0 | 是 |
| 2 | `project_yuzgzmsi` | left·主板·10·SHORT | 主板·10·SHORT | ✅ | 0 | 是 |
| 3 | `project_xzjfqtuy` | right·对板·2/GND·SHORT_GND | 对板·2/GND·SHORT_GND | ✅ | 0 | — |
| 4 | `k08-xiao-zhi-_board_v2_lcd2-0` | right·对板·12·GROUND_OPEN | 对板·12·GROUND_OPEN | ✅ | 0 | — |
| 5 | `project_ezuqhitc` | right·对板·A9·SHORT | 对板·A9·SHORT | ✅ | 0 | — |
| 6 | `project_biwxtbck` | right·对板·2/GND·SHORT_GND | 对板·2/GND·SHORT_GND | ✅ | 0 | — |
| 7 | `project_odswqsci` | right·对板·5/GND·SHORT_GND | 对板·5/GND·SHORT_GND | ✅ | 0 | — |
| 8 | `tai-shan-pai-1f-jin-shou-zhi-h` | left·主板·258·NO_OUTPUT | 主板·256·NO_OUTPUT | ✅ | 0 | 是 |
| 9 | `project_nbrdteen` | right·对板·2/1·BRIDGE | 对板·1/2·BRIDGE | ✅ | 0 | — |
| 10 | `project_nkxlwrgx` | right·对板·B4A9·SHORT | 对板·A4B9·SHORT | ✅ | 0 | 是 |
| 11 | `project_tdidpuvw` | left·主板·3/1·BRIDGE | 主板·1/3·BRIDGE | ✅ | 0 | — |
| 12 | `project_dxxgzktm` | right·对板·3·SHORT | 对板·3·SHORT | ✅ | 0 | 是 |
| 13 | `project_nwqxhitp` | left·主板·3/2·BRIDGE | 主板·2/3·BRIDGE | ✅ | 0 | — |
| 14 | `guang-zhou-da-xue-jin-chang-da` | left·主板·1/6·BRIDGE | 主板·1/6·BRIDGE | ✅ | 0 | — |
| 15 | `project_lorblnaq` | right·对板·1/7·BRIDGE | 对板·1/7·BRIDGE | ✅ | 0 | — |
| 16 | `drink-alarm` | right·对板·1·SHORT | 对板·1·SHORT | ✅ | 0 | **否** |
| 17 | `project_fhuxgzbc` | right·对板·6/5·BRIDGE | 对板·5/6·BRIDGE | ✅ | 0 | — |
| 18 | `project_edizmsvq` | left·主板·2/3·BRIDGE | 主板·2/3·BRIDGE | ✅ | 0 | — |
| 19 | `project_xbtehjcx` | right·对板·10·GROUND_OPEN | 对板·10·GROUND_OPEN | ✅ | 0 | — |
| 20 | `project_tagazvvm` | left·主板·2·GROUND_OPEN | 主板·2·GROUND_OPEN | ✅ | 0 | — |
| 21 | `project_pbuzmulz` | right·对板·1·SHORT | 对板·1·SHORT | ✅ | 0 | 是 |
| 22 | `flip_cover_phone_mr_rk3562_new` | left·主板·4·GROUND_OPEN | 主板·4·GROUND_OPEN | ✅ | 0 | — |
| 23 | `project_ebmcznxd` | left·主板·2/4·BRIDGE | 主板·2/4·BRIDGE | ✅ | 0 | — |
| 24 | `project_sjyllxgq` | right·对板·13·GROUND_OPEN | 对板·13·GROUND_OPEN | ✅ | 0 | — |
| 25 | `project_ebmdbmwy` | right·对板·1·SHORT | 对板·1·SHORT | ✅ | 0 | **否** |
| 26 | `project_msawjkiu` | left·主板·1/GND·SHORT_GND | 主板·1/GND·SHORT_GND | ✅ | 0 | — |
| 27 | `tai-shan-pai-1f-jin-shou-zhi-q` | left·主板·1·SHORT | 主板·1·SHORT | ✅ | 0 | **否** |
| 28 | `project_uqrsykfg` | right·对板·A1B12·GROUND_OPEN | 对板·A1B12·GROUND_OPEN | ✅ | 0 | — |
| 29 | `usb-to-hid-touchscreen` | right·对板·1/4·BRIDGE | 对板·1/4·BRIDGE | ✅ | 0 | — |
| 30 | `project_ndbmsoip` | right·对板·8/2·BRIDGE | 对板·2/8·BRIDGE | ✅ | 0 | — |
| 31 | `project_gfioqljv` | left·主板·A7/GND·SHORT_GND | 主板·A7/GND·SHORT_GND | ✅ | 0 | — |
| 32 | `project_srfofqpu` | right·对板·A6/GND·SHORT_GND | 对板·A6/GND·SHORT_GND | ✅ | 0 | — |
| 33 | `project_kuozfnpx` | left·主板·1/3·BRIDGE | 主板·1/3·BRIDGE | ✅ | 0 | — |
| 34 | `project_ogqdarwe` | right·对板·3/GND·SHORT_GND | 对板·3/GND·SHORT_GND | ✅ | 0 | — |
| 35 | `project_fnnvunik` | left·主板·8/1·SHORT_GND | 主板·1/8·SHORT_GND | ✅ | 0 | — |
| 36 | `project_gwlfoeko` | left·主板·3/6·BRIDGE | 主板·3/6·BRIDGE | ✅ | 0 | — |
| 37 | `jiang-xie-tong-kuan-ping-heng-` | right·对板·3/GND·SHORT_GND | 对板·3/GND·SHORT_GND | ✅ | 0 | — |
| 38 | `project_yinidgxb` | right·对板·4·GROUND_OPEN | 对板·4·GROUND_OPEN | ✅ | 0 | — |
| 39 | `k08-xiao-zhi-_board_v2` | right·对板·3/4·BRIDGE | 对板·3/4·BRIDGE | ✅ | 0 | — |
| 40 | `project_jdhyneri` | left·主板·8·SHORT | 主板·8·SHORT | ✅ | 0 | 是 |
| 41 | `project_tqlhuqzt` | left·主板·6/1·SHORT_GND | 主板·1/6·SHORT_GND | ✅ | 0 | — |
| 42 | `project_znvcmbzr` | left·主板·1/GND·SHORT_GND | 主板·1/GND·SHORT_GND | ✅ | 0 | — |
| 43 | `project_kjuapohq` | left·主板·2/1·BRIDGE | 主板·1/2·BRIDGE | ✅ | 0 | — |
| 44 | `project_gzzvrwqn` | right·对板·4·GROUND_OPEN | 对板·4·GROUND_OPEN | ✅ | 0 | — |
| 45 | `project_xfvalnvm` | right·对板·B5/A5·BRIDGE | 对板·A5/B5·BRIDGE | ✅ | 0 | — |
| 46 | `project_cmlrrthc` | right·对板·4/3·BRIDGE | 对板·3/4·BRIDGE | ✅ | 0 | — |
| 47 | `project_oemtvudl` | left·主板·2/3·BRIDGE | 主板·2/3·BRIDGE | ✅ | 0 | — |
| 48 | `project_piufwkon` | right·对板·1·SHORT | 对板·1·SHORT | ✅ | 0 | 是 |
| 49 | `project_eosflgat` | left·主板·1/2·BRIDGE | 主板·1/2·BRIDGE | ✅ | 0 | — |
| 50 | `project_wqkobjgz` | left·主板·6/GND·SHORT_GND | 主板·6/GND·SHORT_GND | ✅ | 0 | — |
| 51 | `project_xbtjveum` | right·对板·3/2·BRIDGE | 对板·2/3·BRIDGE | ✅ | 0 | — |
| 52 | `project_pljwmxch` | left·主板·2/GND·SHORT_GND | 主板·2/GND·SHORT_GND | ✅ | 0 | — |
| 53 | `wu-shua-dian-ji-kai-fa-ping-ta` | left·主板·4/2·BRIDGE | 主板·2/4·BRIDGE | ✅ | 0 | — |
| 54 | `project_cwhzlmyn` | left·主板·B5/GND·SHORT_GND | 主板·B5/GND·SHORT_GND | ✅ | 0 | — |
| 55 | `project_dtaelspz` | right·对板·1·GROUND_OPEN | 对板·1·GROUND_OPEN | ✅ | 0 | — |
| 56 | `project_kascerzs` | left·主板·3/GND·SHORT_GND | 主板·3/GND·SHORT_GND | ✅ | 0 | — |
| 57 | `project_dphkgvpf` | left·主板·2·GROUND_OPEN | 主板·2·GROUND_OPEN | ✅ | 0 | — |
| 58 | `project_frcxxozi` | right·对板·2/GND·SHORT_GND | 对板·2/GND·SHORT_GND | ✅ | 0 | — |
| 59 | `project_bpnjkxhi` | right·对板·3/2·BRIDGE | 对板·2/3·BRIDGE | ✅ | 0 | — |
| 60 | `project_qkowzfrl` | right·对板·3/4·SHORT_GND | 对板·3/4·SHORT_GND | ✅ | 0 | — |

## 错误分析

没有定位错误。

## 口径

- 全对：每一处注入的故障都被单独找到，板、类型一致，电源类按网络比对、其它按针号比对。
- 多报：除了正确结论之外多出来的故障条数。
- 坏件：注入时选定的那颗器件；只检查它有没有出现在修复流程的候选里。