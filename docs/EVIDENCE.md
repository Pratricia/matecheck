# 带连接器工程的实际可用性验证

两个口径分开算：**规格书**只要连接器有引脚就有内容；**对接检查**要求至少两针有网名才能比对。

- 带连接器的真实工程：**56**
- 规格书可用（有连接器引脚）：**31**
- 对接检查可用（≥2 针有网名）：**25**
- 干净对接判定为「通过」：**25**
- 可注入错位的板卡：**24**
- 注入后被检出：**24**
- 注入检出率：**100.0%**

注入方式：按真实针表造一个对板，只改其中一针（电压冲突 / 电源对地 / 同向信号未交叉），看工具能否定位到该针。

## 明细

| 工程 | 连接器 | 针数 | 有网名 | 干净对接 | 注入 | 检出规则 |
|---|---|---:|---:|---|---|---|
| `7vLLL__eprj3diff\examples\real-case\v1\DiffDemo.eprj3` | C1 | 5 | 2 | 通过 | 无法注入 | — |
| `c123178__jlc-forge-agent\examples\fixtures\case-e1-defective-board\case_e1_defective_board.eprj3` | J1 | 14 | 14 | 通过 | 5V → +3V3 | POWER_CONFLICT |
| `c123178__jlc-forge-agent\examples\fixtures\case-e2-collision-board\case_e2_collision_board.eprj3` | J1 | 14 | 13 | 通过 | 5V → +3V3 | POWER_CONFLICT |
| `c123178__jlc-forge-agent\examples\fixtures\case-e3-placeholder-board\case_e3_placeholder_board.eprj3` | J1 | 14 | 14 | 通过 | 5V → +3V3 | POWER_CONFLICT |
| `dreamnotenough__wish2board\cases\B\rebuild\呼吸灯改版.eprj3` | J1 | 6 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `dreamnotenough__wish2board\examples\01-blink555\project\blink555.eprj3` | J1 | 6 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `humbertcleopatr-hash__mechpcb-studio\examples\boards\oled-control-panel\oled-control-panel.eprj3` | J1 | 6 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `humbertcleopatr-hash__mechpcb-studio\examples\case02_oled_control_panel\eprj3_with_3d_shell\oled-control-panel\oled-control-panel.eprj3` | J1 | 6 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `hyr106__assertboard\cases\i2c-address-shared\conflict-project\i2c-address-shared.eprj3` | J1 | 4 | 4 | 通过 | GND → +5V（电源对地） | POWER_TO_GROUND |
| `hyr106__assertboard\cases\i2c-address-shared\control-project\i2c-address-shared.eprj3` | J1 | 4 | 4 | 通过 | GND → +5V（电源对地） | POWER_TO_GROUND |
| `hyr106__assertboard\cases\upstream-rc-filter\project\upstream-rc-filter.eprj3` | J1 | 3 | 3 | 通过 | GND → +5V（电源对地） | POWER_TO_GROUND |
| `linxi27667__agent-eda-flow\examples\case1-555-typec-breath-led\board_eprj3\typec_555_breath_led.eprj3` | J1 | 2 | 2 | 通过 | VBUS5V → +3V3 | POWER_CONFLICT |
| `linxi27667__agent-eda-flow\examples\case3-industrial-io-spice-handoff\rev_a\open_io_module_rev_a.eprj3` | J2 | 2 | 2 | 通过 | MCU_UART1_TX → MCU_UART1_TX_ALT（同向未交叉） | DIRECTION |
| `linxi27667__agent-eda-flow\examples\case3-industrial-io-spice-handoff\rev_b\open_io_module_rev_b.eprj3` | J2 | 2 | 2 | 通过 | MCU_UART1_TX → MCU_UART1_TX_ALT（同向未交叉） | DIRECTION |
| `Pratricia__matecheck\fixtures\bad_power_base\bad_power_base.eprj3` | J1 | 4 | 4 | 通过 | +3V3 → +5V | POWER_CONFLICT |
| `Pratricia__matecheck\fixtures\bad_power_main\bad_power_main.eprj3` | J1 | 4 | 4 | 通过 | +5V → +3V3 | POWER_CONFLICT |
| `Pratricia__matecheck\fixtures\good_base\good_base.eprj3` | J1 | 4 | 4 | 通过 | +5V → +3V3 | POWER_CONFLICT |
| `Pratricia__matecheck\fixtures\good_main\good_main.eprj3` | J1 | 4 | 4 | 通过 | +5V → +3V3 | POWER_CONFLICT |
| `Pratricia__matecheck\fixtures\real_uart_base_bad\real_uart_base_bad.eprj3` | UART1 | 3 | 3 | 通过 | DGND → +5V（电源对地） | POWER_TO_GROUND |
| `Pratricia__matecheck\fixtures\real_uart_base_ok\real_uart_base_ok.eprj3` | UART1 | 3 | 3 | 通过 | DGND → +5V（电源对地） | POWER_TO_GROUND |
| `WeiZhuoFeng__jlc-review-agent\examples\li-ion-555-breathing.eprj3\li-ion-555-breathing.eprj3` | J1 | 6 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `xicunw2027-del__lceda-review-agent\examples\case2_usbc_buck\case2_usbc_buck.eprj3` | J1 | 16 | 4 | 通过 | VBUS_5V → +3V3 | POWER_CONFLICT |
| `yuki-z1__pinbridge-eda\examples\02_faulty_diagnostics_board\FaultyDiagBoard.eprj3` | J1 | 4 | 3 | 通过 | Vcc_3V3 → +5V | POWER_CONFLICT |
| `yuki-z1__pinbridge-eda\examples\03_revision_v1_v2\v1\RevBoard.eprj3` | J1 | 4 | 2 | 通过 | UART1_TX → UART1_TX_ALT（同向未交叉） | DIRECTION |
| `yuki-z1__pinbridge-eda\examples\03_revision_v1_v2\v2\RevBoard.eprj3` | J1 | 4 | 2 | 通过 | UART1_TX → UART1_TX_ALT（同向未交叉） | DIRECTION |

## 未参与

| 工程 | 原因 |
|---|---|
| `aidileide__eprj3-eco-pilot\examples\case0-tapeout-rescue-autoheal\buggy_board\breath555.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `aidileide__eprj3-eco-pilot\examples\_fixtures\breath555-clean\breath555.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `baihanna926-ctrl__PinBridge-Agent\examples\01_mcu_migration_eco\project\industrial_sensor_ctrl.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `baihanna926-ctrl__PinBridge-Agent\examples\02_multirail_iot_audit\project\multirail_iot_audit.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `dreamnotenough__wish2board\cases\Q\out\STM32 最小系统板（LQFP-48 + 8MHz + LDO）.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `easyeda__easyeda-viewer\samples\H610-eprj3\电脑主板-H610-PCB-完整版.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `fxiosite__lceda-eprj-refactor\cases\T2-microusb-to-typec\baseline\DISPENSER-MTR-V1.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `fxiosite__lceda-eprj-refactor\cases\T2-microusb-to-typec\upgraded\DISPENSER-MTR-V1.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `fxiosite__lceda-eprj-refactor\cases\T3-image-pcb\baseline\DC-PWM-555.eprj3` | no_named_pins |
| `fxiosite__lceda-eprj-refactor\cases\T3-image-pcb\upgraded\DC-PWM-555.eprj3` | no_named_pins |
| `gjjjjjjjjjy__easyboard\examples\aht20-node\eda-project\aht20-node.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `gjjjjjjjjjy__easyboard\examples\ch340-3v3-mini\eda-project\ch340-3v3-mini.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `gjjjjjjjjjy__easyboard\examples\ch340-3v3-ttl\eda-project\ch340-3v3-ttl.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `gjjjjjjjjjy__easyboard\examples\rs485-3v3\eda-project\rs485-3v3.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `gjjjjjjjjjy__easyboard\examples\th-node-qwiic\eda-project\th-node-qwiic.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `humbertcleopatr-hash__mechpcb-studio\examples\boards\breathing-led-555\breathing-led-555.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `humbertcleopatr-hash__mechpcb-studio\examples\boards\trap-control-board\trap-control-board.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `humbertcleopatr-hash__mechpcb-studio\examples\case01_555_breathing\iter1_eco_resolved\breathing-led-555\breathing-led-555.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `humbertcleopatr-hash__mechpcb-studio\examples\case03_trap_diagnosis_and_guard\subcase_a_traps\iter1_eco_resolved\trap-control-board\trap-control-board.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `magnetpackk__LCEDA-GatePilot\cases\case01_typec_ldo_power\muse s31 asuka zerocarrier.eprj3` | no_named_pins |
| `magnetpackk__LCEDA-GatePilot\cases\case02_buggy_mcu_benchmark\muse s31 asuka zerocarrier.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `magnetpackk__LCEDA-GatePilot\cases\case03_s31_voice_carrier_4layer\muse s31 asuka zerocarrier.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `magnetpackk__LCEDA-GatePilot\examples\wish_demo\stage_s3\project\WishVoiceDemo.eprj3` | no_named_pins |
| `pluto566__board-harness-compat-workflow\evidence\boards\cybertrack_a1_a4\A1\CyberTrack-A1.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `pluto566__board-harness-compat-workflow\evidence\boards\cybertrack_a1_a4\A2\CyberTrack-A2.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `pluto566__board-harness-compat-workflow\evidence\boards\cybertrack_a1_a4\A3\CyberTrack-A3.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `pluto566__board-harness-compat-workflow\evidence\boards\cybertrack_a1_a4\A4\CyberTrack-A4.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `v0id-byte__lceda-pcb-automation\examples\ldo-breakout\routed\ldo-breakout\ldo-breakout.eprj3` | no_named_pins |
| `v0id-byte__lceda-pcb-automation\examples\ldo-breakout\start\ldo-breakout\ldo-breakout.eprj3` | no_named_pins |
| `XinOrigin__pogoforge\fixtures\cybertrack-a4\CyberTrack-A4.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |
| `yuki-z1__pinbridge-eda\examples\01_normal_stm32_board\NormalStm32Board.eprj3` | 对接检查失败: 连接器不唯一，用 --connector 指定位号 |

## 一个真实例子：`c123178__jlc-forge-agent`

连接器 `J1`（TYPE-C 16PIN 2MD(073)），14/14 针有网名。

# 接口规格书
## J1 · TYPE-C 16PIN 2MD(073)
封装：`ff959c18d0104523b877175ad4db4332`
解析：14/14 针有网名（14/14 针已连到导线）
| 针 | 网络 | 分类 | 引脚名 |
|---:|---|---|---|
| 13 | GND | 地 | EH |
| 14 | GND | 地 | EH |
| A1B12 | GND | 地 | GND |
| A4B9 | 5V | 电源 | VBUS |
| A5 | CC1 | 信号 | CC1 |
| A6 | NC_J1_A6 | 信号 | Dp1 |
| A7 | NC_J1_A7 | 信号 | Dn1 |
| A8 | NC_J1_A8 | 信号 | SBU1 |
| B1A12 | GND | 地 | GND |
| B4A9 | 5V | 电源 | VBUS |
| B5 | CC2 | 信号 | CC2 |
| B6 | NC_J1_B6 | 信号 | Dp2 |
| B7 | NC_J1_B7 | 信号 | Dn2 |
| B8 | NC_J1_B8 | 信号 | SBU2 |