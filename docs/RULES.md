# 规则级验证：单处注入与多处叠加

每个工程都用**它自己的真实针表**造对板：先验证无错时判「通过」，再逐条注入、最后叠加 2–3 处。

注入方式贴近真实改错：错位针换成对板上**真实存在的另一个网络**（差分极性换成该对的反极性网络），不是凭空造名，所以测的是接错，不是改名。

- 参与工程：**76**，合计 **1426** 针
- 无错自对拍判「通过」：**76/76**

## 单处注入（逐规则）

| 规则 | 注入次数 | 检出 | 检出率 |
|---|---:|---:|---:|
| POWER_CONFLICT | 33 | **33** | 100.0% |
| POWER_TO_GROUND | 42 | **42** | 100.0% |
| POWER_TO_SIGNAL | 74 | **74** | 100.0% |
| DIRECTION | 31 | **31** | 100.0% |
| DIFF_POLARITY | 30 | **30** | 100.0% |
| OPEN_PIN | 74 | **74** | 100.0% |

## 多处叠加（2–3 处不同规则）

- 可叠加的工程：**57**
- 全部检出：**57**

## 明细（前 40 个）

| 工程 | 连接器 | 无错判定 | 单规则命中 | 多处叠加 |
|---|---|---|---|---|
| `drink-alarm` | USB1 | 通过 | POWER_TO_GROUND/POWER_CONFLICT/POWER_TO_SIGNAL/OPEN_PIN | 通过 |
| `flip_cover_phone_mr_rk3562_newer` | JP3 | 通过 | DIFF_POLARITY/POWER_TO_SIGNAL/OPEN_PIN/DIRECTION | 通过 |
| `guang-zhou-da-xue-jin-chang-da-luo-si-yu` | P6 | 通过 | POWER_TO_SIGNAL/OPEN_PIN | — |
| `hd-smart-motion-camera` | FPC6 | 通过 | DIFF_POLARITY/POWER_TO_SIGNAL/OPEN_PIN/DIRECTION/POWER_TO_GROUND/POWER_CONFLICT | 通过 |
| `helixlink` | CN10 | 通过 | POWER_TO_SIGNAL/OPEN_PIN/DIRECTION | 通过 |
| `jiang-xie-tong-kuan-ping-heng-xiao-che-d` | M1 | 通过 | DIFF_POLARITY/POWER_TO_SIGNAL/OPEN_PIN | — |
| `k08-xiao-zhi-_board_v2` | FPC2 | 通过 | POWER_TO_SIGNAL/DIRECTION/OPEN_PIN/POWER_TO_GROUND/POWER_CONFLICT | 通过 |
| `k08-xiao-zhi-_board_v2_lcd2-0` | FPC1 | 通过 | POWER_TO_GROUND/POWER_TO_SIGNAL/OPEN_PIN/POWER_CONFLICT/DIRECTION | 通过 |
| `multi-function-usb-transfer-unit` | H1 | 通过 | DIFF_POLARITY/POWER_TO_SIGNAL/OPEN_PIN/DIRECTION/POWER_TO_GROUND | 通过 |
| `nas-ji-xiang-ji-hua` | USB2 | 通过 | POWER_TO_GROUND/POWER_TO_SIGNAL/OPEN_PIN | 通过 |
| `project_biwxtbck` | GND | 通过 | POWER_TO_SIGNAL/DIRECTION/OPEN_PIN | — |
| `project_bpnjkxhi` | CN2 | 通过 | POWER_TO_SIGNAL/OPEN_PIN/POWER_TO_GROUND | 通过 |
| `project_cgwwdszh` | U13 | 通过 | POWER_TO_SIGNAL/DIRECTION/OPEN_PIN | — |
| `project_cmlrrthc` | FPC1 | 通过 | POWER_TO_SIGNAL/OPEN_PIN | — |
| `project_cplibxoc` | UART | 通过 | POWER_TO_SIGNAL/OPEN_PIN/POWER_TO_GROUND | 通过 |
| `project_cwhzlmyn` | H6 | 通过 | POWER_TO_SIGNAL/OPEN_PIN/DIRECTION | 通过 |
| `project_dphkgvpf` | H3 | 通过 | POWER_TO_SIGNAL/OPEN_PIN/DIRECTION/POWER_CONFLICT/POWER_TO_GROUND | 通过 |
| `project_dtaelspz` | USBC1 | 通过 | POWER_TO_GROUND/POWER_CONFLICT/DIFF_POLARITY/POWER_TO_SIGNAL/OPEN_PIN | 通过 |
| `project_dxxgzktm` | 拓展1 | 通过 | POWER_TO_SIGNAL/OPEN_PIN/POWER_CONFLICT/POWER_TO_GROUND | 通过 |
| `project_ebmcznxd` | H3 | 通过 | POWER_TO_SIGNAL/DIRECTION/OPEN_PIN | — |
| `project_ebmdbmwy` | U2 | 通过 | POWER_TO_SIGNAL/OPEN_PIN/DIFF_POLARITY/POWER_TO_GROUND | 通过 |
| `project_edizmsvq` | U5 | 通过 | POWER_TO_SIGNAL/DIRECTION/OPEN_PIN | — |
| `project_eosflgat` | H1 | 通过 | POWER_TO_GROUND/POWER_TO_SIGNAL/DIRECTION/OPEN_PIN/POWER_CONFLICT | 通过 |
| `project_ezuqhitc` | USBC1 | 通过 | POWER_TO_GROUND/POWER_CONFLICT/POWER_TO_SIGNAL/OPEN_PIN/DIFF_POLARITY | 通过 |
| `project_fczgfsko` | HDMI1 | 通过 | DIFF_POLARITY/POWER_TO_SIGNAL/OPEN_PIN/DIRECTION | 通过 |
| `project_fhuxgzbc` | H2 | 通过 | POWER_TO_SIGNAL/OPEN_PIN/POWER_TO_GROUND | 通过 |
| `project_fnnvunik` | USB1 | 通过 | POWER_TO_GROUND/POWER_CONFLICT/POWER_TO_SIGNAL/OPEN_PIN/DIFF_POLARITY | 通过 |
| `project_frcxxozi` | USB1 | 通过 | POWER_TO_GROUND/POWER_TO_SIGNAL/OPEN_PIN/DIFF_POLARITY | 通过 |
| `project_gfioqljv` | USB1 | 通过 | DIFF_POLARITY/POWER_TO_SIGNAL/OPEN_PIN | — |
| `project_gwlfoeko` | H2 | 通过 | POWER_TO_GROUND/POWER_CONFLICT/POWER_TO_SIGNAL/OPEN_PIN | 通过 |
| `project_gzzvrwqn` | FPC4 | 通过 | POWER_TO_GROUND/DIFF_POLARITY/POWER_TO_SIGNAL/OPEN_PIN/DIRECTION/POWER_CONFLICT | 通过 |
| `project_hbzjjqug` | H1 | 通过 | POWER_TO_SIGNAL/DIRECTION/OPEN_PIN | — |
| `project_jdhyneri` | H3 | 通过 | DIFF_POLARITY/POWER_TO_SIGNAL/OPEN_PIN/DIRECTION/POWER_TO_GROUND | 通过 |
| `project_kascerzs` | H1 | 通过 | POWER_TO_SIGNAL/DIRECTION/OPEN_PIN | — |
| `project_kjuapohq` | USB1 | 通过 | POWER_TO_SIGNAL/OPEN_PIN/DIFF_POLARITY/POWER_TO_GROUND | 通过 |
| `project_kuozfnpx` | H1 | 通过 | POWER_TO_SIGNAL/OPEN_PIN | — |
| `project_lorblnaq` | USB1 | 通过 | POWER_TO_GROUND/POWER_CONFLICT/POWER_TO_SIGNAL/OPEN_PIN/DIFF_POLARITY | 通过 |
| `project_msawjkiu` | H4 | 通过 | POWER_CONFLICT/POWER_TO_GROUND/POWER_TO_SIGNAL/OPEN_PIN | 通过 |
| `project_nbrdteen` | H2 | 通过 | POWER_TO_SIGNAL/OPEN_PIN/POWER_CONFLICT/POWER_TO_GROUND | 通过 |
| `project_ndbmsoip` | X2 | 通过 | POWER_TO_SIGNAL/OPEN_PIN/POWER_TO_GROUND/DIFF_POLARITY/POWER_CONFLICT/DIRECTION | 通过 |