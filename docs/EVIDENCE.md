# 带连接器工程的实际可用性验证

两个口径分开算：**规格书**只要连接器有引脚就有内容；**对接检查**要求至少两针有网名才能比对。

- 带连接器的真实工程：**56**
- 规格书可用（有连接器引脚）：**56**
- 对接检查可用（≥2 针有网名）：**50**
- 干净对接判定为「通过」：**50**
- 可注入错位的板卡：**46**
- 注入后被检出：**46**
- 注入检出率：**100.0%**

注入方式：按真实针表造一个对板，只改其中一针（电压冲突 / 电源对地 / 同向信号未交叉），看工具能否定位到该针。

> 单针注入是这张表的口径（GitHub 语料）。逐规则、多处叠加、以及 76 个云工程的验证见 [`RULES.md`](RULES.md)。

## 明细

| 工程 | 连接器 | 针数 | 有网名 | 干净对接 | 注入 | 检出规则 |
|---|---|---:|---:|---|---|---|
| `7vLLL__eprj3diff\examples\real-case\v1\DiffDemo.eprj3` | C1 | 5 | 2 | 通过 | 无法注入 | — |
| `aidileide__eprj3-eco-pilot\examples\case0-tapeout-rescue-autoheal\buggy_board\breath555.eprj3` | J1 | 16 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `aidileide__eprj3-eco-pilot\examples\_fixtures\breath555-clean\breath555.eprj3` | J1 | 16 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `baihanna926-ctrl__PinBridge-Agent\examples\01_mcu_migration_eco\project\industrial_sensor_ctrl.eprj3` | USB1 | 16 | 14 | 通过 | 5V → +3V3 | POWER_CONFLICT |
| `baihanna926-ctrl__PinBridge-Agent\examples\02_multirail_iot_audit\project\multirail_iot_audit.eprj3` | USB1 | 16 | 14 | 通过 | 5V → +3V3 | POWER_CONFLICT |
| `c123178__jlc-forge-agent\examples\fixtures\case-e1-defective-board\case_e1_defective_board.eprj3` | J1 | 14 | 14 | 通过 | 5V → +3V3 | POWER_CONFLICT |
| `c123178__jlc-forge-agent\examples\fixtures\case-e2-collision-board\case_e2_collision_board.eprj3` | J1 | 14 | 13 | 通过 | 5V → +3V3 | POWER_CONFLICT |
| `c123178__jlc-forge-agent\examples\fixtures\case-e3-placeholder-board\case_e3_placeholder_board.eprj3` | J1 | 14 | 14 | 通过 | 5V → +3V3 | POWER_CONFLICT |
| `dreamnotenough__wish2board\cases\B\rebuild\呼吸灯改版.eprj3` | J1 | 6 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `dreamnotenough__wish2board\cases\Q\out\STM32 最小系统板（LQFP-48 + 8MHz + LDO）.eprj3` | J2 | 4 | 4 | 通过 | GND → +5V（电源对地） | POWER_TO_GROUND |
| `dreamnotenough__wish2board\examples\01-blink555\project\blink555.eprj3` | J1 | 6 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `easyeda__easyeda-viewer\samples\H610-eprj3\电脑主板-H610-PCB-完整版.eprj3` | FUSB2 | 19 | 16 | 通过 | GND → +5V（电源对地） | POWER_TO_GROUND |
| `fxiosite__lceda-eprj-refactor\cases\T2-microusb-to-typec\baseline\DISPENSER-MTR-V1.eprj3` | SW1 | 4 | 2 | 通过 | 无法注入 | — |
| `fxiosite__lceda-eprj-refactor\cases\T2-microusb-to-typec\upgraded\DISPENSER-MTR-V1.eprj3` | J1 | 16 | 4 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `gjjjjjjjjjy__easyboard\examples\aht20-node\eda-project\aht20-node.eprj3` | H1 | 5 | 3 | 通过 | SWDIO → SWDIO_ALT（同向未交叉） | DIRECTION |
| `gjjjjjjjjjy__easyboard\examples\ch340-3v3-mini\eda-project\ch340-3v3-mini.eprj3` | J1 | 16 | 6 | 通过 | 无法注入 | — |
| `gjjjjjjjjjy__easyboard\examples\ch340-3v3-ttl\eda-project\ch340-3v3-ttl.eprj3` | J1 | 16 | 6 | 通过 | 无法注入 | — |
| `gjjjjjjjjjy__easyboard\examples\rs485-3v3\eda-project\rs485-3v3.eprj3` | H1 | 4 | 3 | 通过 | TXD → TXD_ALT（同向未交叉） | DIRECTION |
| `gjjjjjjjjjy__easyboard\examples\th-node-qwiic\eda-project\th-node-qwiic.eprj3` | H1 | 5 | 3 | 通过 | SWDIO → SWDIO_ALT（同向未交叉） | DIRECTION |
| `humbertcleopatr-hash__mechpcb-studio\examples\boards\breathing-led-555\breathing-led-555.eprj3` | J1 | 6 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `humbertcleopatr-hash__mechpcb-studio\examples\boards\oled-control-panel\oled-control-panel.eprj3` | J1 | 6 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `humbertcleopatr-hash__mechpcb-studio\examples\boards\trap-control-board\trap-control-board.eprj3` | J1 | 6 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `humbertcleopatr-hash__mechpcb-studio\examples\case01_555_breathing\iter1_eco_resolved\breathing-led-555\breathing-led-555.eprj3` | J1 | 6 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `humbertcleopatr-hash__mechpcb-studio\examples\case02_oled_control_panel\eprj3_with_3d_shell\oled-control-panel\oled-control-panel.eprj3` | J1 | 6 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `humbertcleopatr-hash__mechpcb-studio\examples\case03_trap_diagnosis_and_guard\subcase_a_traps\iter1_eco_resolved\trap-control-board\trap-control-board.eprj3` | J1 | 6 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `hyr106__assertboard\cases\i2c-address-shared\conflict-project\i2c-address-shared.eprj3` | J1 | 4 | 4 | 通过 | GND → +5V（电源对地） | POWER_TO_GROUND |
| `hyr106__assertboard\cases\i2c-address-shared\control-project\i2c-address-shared.eprj3` | J1 | 4 | 4 | 通过 | GND → +5V（电源对地） | POWER_TO_GROUND |
| `hyr106__assertboard\cases\upstream-rc-filter\project\upstream-rc-filter.eprj3` | J1 | 3 | 3 | 通过 | GND → +5V（电源对地） | POWER_TO_GROUND |
| `linxi27667__agent-eda-flow\examples\case1-555-typec-breath-led\board_eprj3\typec_555_breath_led.eprj3` | J1 | 2 | 2 | 通过 | VBUS5V → +3V3 | POWER_CONFLICT |
| `linxi27667__agent-eda-flow\examples\case3-industrial-io-spice-handoff\rev_a\open_io_module_rev_a.eprj3` | J2 | 2 | 2 | 通过 | MCU_UART1_TX → MCU_UART1_TX_ALT（同向未交叉） | DIRECTION |
| `linxi27667__agent-eda-flow\examples\case3-industrial-io-spice-handoff\rev_b\open_io_module_rev_b.eprj3` | J2 | 2 | 2 | 通过 | MCU_UART1_TX → MCU_UART1_TX_ALT（同向未交叉） | DIRECTION |
| `magnetpackk__LCEDA-GatePilot\cases\case02_buggy_mcu_benchmark\muse s31 asuka zerocarrier.eprj3` | U_AMP | 7 | 4 | 通过 | I2S_BCLK → I2S_BCLK_ALT（同向未交叉） | DIRECTION |
| `magnetpackk__LCEDA-GatePilot\cases\case03_s31_voice_carrier_4layer\muse s31 asuka zerocarrier.eprj3` | U_AMP | 7 | 4 | 通过 | I2S_BCLK → I2S_BCLK_ALT（同向未交叉） | DIRECTION |
| `pluto566__board-harness-compat-workflow\evidence\boards\cybertrack_a1_a4\A1\CyberTrack-A1.eprj3` | J1 | 20 | 14 | 通过 | GND_SYS → +5V（电源对地） | POWER_TO_GROUND |
| `pluto566__board-harness-compat-workflow\evidence\boards\cybertrack_a1_a4\A2\CyberTrack-A2.eprj3` | J17 | 28 | 23 | 通过 | CAM_2V8 → +3V3 | POWER_CONFLICT |
| `pluto566__board-harness-compat-workflow\evidence\boards\cybertrack_a1_a4\A3\CyberTrack-A3.eprj3` | J17 | 28 | 23 | 通过 | CAM_2V8 → +3V3 | POWER_CONFLICT |
| `pluto566__board-harness-compat-workflow\evidence\boards\cybertrack_a1_a4\A4\CyberTrack-A4.eprj3` | J17 | 28 | 23 | 通过 | CAM_2V8 → +3V3 | POWER_CONFLICT |
| `Pratricia__matecheck\fixtures\bad_power_base\bad_power_base.eprj3` | J1 | 4 | 4 | 通过 | +3V3 → +5V | POWER_CONFLICT |
| `Pratricia__matecheck\fixtures\bad_power_main\bad_power_main.eprj3` | J1 | 4 | 4 | 通过 | +5V → +3V3 | POWER_CONFLICT |
| `Pratricia__matecheck\fixtures\good_base\good_base.eprj3` | J1 | 4 | 4 | 通过 | +5V → +3V3 | POWER_CONFLICT |
| `Pratricia__matecheck\fixtures\good_main\good_main.eprj3` | J1 | 4 | 4 | 通过 | +5V → +3V3 | POWER_CONFLICT |
| `Pratricia__matecheck\fixtures\real_uart_base_bad\real_uart_base_bad.eprj3` | UART1 | 3 | 3 | 通过 | DGND → +5V（电源对地） | POWER_TO_GROUND |
| `Pratricia__matecheck\fixtures\real_uart_base_ok\real_uart_base_ok.eprj3` | UART1 | 3 | 3 | 通过 | DGND → +5V（电源对地） | POWER_TO_GROUND |
| `WeiZhuoFeng__jlc-review-agent\examples\li-ion-555-breathing.eprj3\li-ion-555-breathing.eprj3` | J1 | 6 | 6 | 通过 | VBUS → +3V3 | POWER_CONFLICT |
| `xicunw2027-del__lceda-review-agent\examples\case2_usbc_buck\case2_usbc_buck.eprj3` | J1 | 16 | 4 | 通过 | VBUS_5V → +3V3 | POWER_CONFLICT |
| `XinOrigin__pogoforge\fixtures\cybertrack-a4\CyberTrack-A4.eprj3` | J17 | 28 | 23 | 通过 | CAM_2V8 → +3V3 | POWER_CONFLICT |
| `yuki-z1__pinbridge-eda\examples\01_normal_stm32_board\NormalStm32Board.eprj3` | J1 | 4 | 4 | 通过 | VCC_3V3 → +5V | POWER_CONFLICT |
| `yuki-z1__pinbridge-eda\examples\02_faulty_diagnostics_board\FaultyDiagBoard.eprj3` | J1 | 4 | 3 | 通过 | Vcc_3V3 → +5V | POWER_CONFLICT |
| `yuki-z1__pinbridge-eda\examples\03_revision_v1_v2\v1\RevBoard.eprj3` | J1 | 4 | 2 | 通过 | UART1_TX → UART1_TX_ALT（同向未交叉） | DIRECTION |
| `yuki-z1__pinbridge-eda\examples\03_revision_v1_v2\v2\RevBoard.eprj3` | J1 | 4 | 2 | 通过 | UART1_TX → UART1_TX_ALT（同向未交叉） | DIRECTION |

## 未参与

| 工程 | 原因 |
|---|---|
| `fxiosite__lceda-eprj-refactor\cases\T3-image-pcb\baseline\DC-PWM-555.eprj3` | no_named_pins |
| `fxiosite__lceda-eprj-refactor\cases\T3-image-pcb\upgraded\DC-PWM-555.eprj3` | no_named_pins |
| `magnetpackk__LCEDA-GatePilot\cases\case01_typec_ldo_power\muse s31 asuka zerocarrier.eprj3` | no_named_pins |
| `magnetpackk__LCEDA-GatePilot\examples\wish_demo\stage_s3\project\WishVoiceDemo.eprj3` | no_named_pins |
| `v0id-byte__lceda-pcb-automation\examples\ldo-breakout\routed\ldo-breakout\ldo-breakout.eprj3` | no_named_pins |
| `v0id-byte__lceda-pcb-automation\examples\ldo-breakout\start\ldo-breakout\ldo-breakout.eprj3` | no_named_pins |

## 一个真实例子：`pluto566__board-harness-compat-workflow`

连接器 `J17`（FH12-24S-0.5SVA(54)），23/28 针有网名。

# 接口规格书
## J17 · FH12-24S-0.5SVA(54)
封装：`SMD,P=0.5mm`
解析：23/28 针有网名（23/28 针已连到导线）
| 针 | 网络 | 分类 | 引脚名 |
|---:|---|---|---|
| 1 | CAM_2V8 | 信号 | 1 |
| 2 | GND_SYS | 地 | 2 |
| 3 | D2_1V8 | 电源 | 3 |
| 4 | D1_1V8 | 电源 | 4 |
| 5 | D3_1V8 | 电源 | 5 |
| 6 | D0_1V8 | 电源 | 6 |
| 7 | D4_1V8 | 电源 | 7 |
| 8 | PCLK_FPC | 信号 | 8 |
| 9 | D5_1V8 | 电源 | 9 |
| 10 | GND_SYS | 地 | 10 |
| 11 | D6_1V8 | 电源 | 11 |
| 12 | XCLK_FPC | 信号 | 12 |
| 13 | D7_1V8 | 电源 | 13 |
| 14 | CAM_1V8 | 电源 | 14 |
| 15 | CAM_CORE_CAP | 信号 | 15 |
| 16 | HREF_1V8 | 电源 | 16 |
| 17 | PWDN_1V8 | 电源 | 17 |
| 18 | VSYNC_1V8 | 电源 | 18 |
| 19 | RST_1V8 | 电源 | 19 |
| 20 | SCL_1V8 | 电源 | 20 |