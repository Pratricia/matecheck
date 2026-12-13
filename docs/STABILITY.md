# 真实工程批量验证

口径：只统计**带原理图页、且有带位号元件**的工程。无页面的、空夹具、非 folder 清单的工程跳过并单独计数。

- 工程总数：**283**
  - 无原理图页：18
  - 有页面但空板（无位号元件）：41
  - 清单不是 folder 格式：11
- 参与评估：**213**
- 解析成功：**213**（100.0%）
- 解析失败：**0**
- 成功工程中识别出连接器的：**55**
- 跳过的坏行（截断/跨行字符串）：1
- 连接器引脚总数：760
  - 已连到导线：**645**（84.9%）
  - 其中有网名：**545**（71.7%）
- 单工程耗时：中位 0.02s / p95 0.18s / 最慢 3.14s

## 明细（前 60 个）

| 工程 | 文档块 | 元件 | 连接器 | 网络 | 针解析 | 耗时(s) |
|---|---:|---:|---:|---:|---|---:|
| `1321machine__boardcheck\tests\fixtures\BadBoard\badboard.eprj3` | 14 | 2 | 0 | 0 | — | 0.01 |
| `1321machine__boardcheck\tests\fixtures\GoodBoard\goodboard.eprj3` | 10 | 3 | 0 | 2 | — | 0.01 |
| `1321machine__boardcheck\tests\fixtures\NetBoard\netboard.eprj3` | 10 | 3 | 0 | 2 | — | 0.01 |
| `1321machine__boardcheck\tests\fixtures\PowerBoard\powerboard.eprj3` | 7 | 4 | 0 | 3 | — | 0.01 |
| `1321machine__boardcheck\tests\fixtures\RotBoard\rotboard.eprj3` | 10 | 6 | 0 | 2 | — | 0.01 |
| `1321machine__boardcheck\tests\fixtures\TraceBoard\traceboard.eprj3` | 10 | 3 | 0 | 2 | — | 0.01 |
| `1demon5__refit\fixtures\REFITCaseE\REFITCaseE.eprj3` | 18 | 6 | 0 | 7 | — | 0.02 |
| `2160763843a-cpu__qingpingdiao-eda\benchmarks\case1_power_regulator\case1_power_regulator.eprj3` | 27 | 8 | 0 | 5 | — | 0.01 |
| `2160763843a-cpu__qingpingdiao-eda\benchmarks\case2_opamp_filter\case2_opamp_filter.eprj3` | 18 | 6 | 0 | 6 | — | 0.02 |
| `2160763843a-cpu__qingpingdiao-eda\benchmarks\case3_mcu_pwm_adc\case3_mcu_pwm_adc.eprj3` | 27 | 7 | 0 | 7 | — | 0.01 |
| `2160763843a-cpu__qingpingdiao-eda\benchmarks\case4_fault_tolerance\case4_fault_tolerance.eprj3` | 18 | 2 | 0 | 2 | — | 0.01 |
| `2160763843a-cpu__qingpingdiao-eda\benchmarks\case6_buck_pdn_4layer\case6_buck_pdn_4layer.eprj3` | 9 | 38 | 0 | 12 | — | 0.01 |
| `2160763843a-cpu__qingpingdiao-eda\benchmarks\case7_bridge_ina_adc\case7_bridge_ina_adc.eprj3` | 9 | 35 | 0 | 20 | — | 0.01 |
| `2160763843a-cpu__qingpingdiao-eda\benchmarks\case8_hbridge_motor_drv\case8_hbridge_motor_drv.eprj3` | 9 | 40 | 0 | 18 | — | 0.01 |
| `2160763843a-cpu__qingpingdiao-eda\benchmarks\case9_breath555_real_board\BREATH-555.eprj3` | 51 | 28 | 0 | 20 | — | 0.06 |
| `2160763843a-cpu__qingpingdiao-eda\samples\rc_filter_demo\rc_filter_demo.eprj3` | 13 | 2 | 0 | 3 | — | 0.01 |
| `682012__jlc-eprj3-doctor\cases\case1_official_example\eprj3-example.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `682012__jlc-eprj3-doctor\cases\case2_defect_demo\eprj3-example.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `682012__jlc-eprj3-doctor\cases\case3_diff_pair\eprj3-example.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `7vLLL__eprj3diff\examples\real-case\v1\DiffDemo.eprj3` | 17 | 3 | 0 | 3 | — | 0.02 |
| `7vLLL__eprj3diff\examples\real-case\v2\DiffDemo.eprj3` | 17 | 2 | 0 | 3 | — | 0.02 |
| `Absurdity233__PhysPCB-Agent\cases\case1_power_pour_neck\project\project.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `Absurdity233__PhysPCB-Agent\cases\case2_highspeed_impedance_astar\project\project.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `Absurdity233__PhysPCB-Agent\cases\case3_narrow_corridor_rollback\project\project.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `Absurdity233__PhysPCB-Agent\cases\case4_infeasible_lock\project\project.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `Absurdity233__PhysPCB-Agent\tests\fixtures\official_example\eprj3-example.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `aidileide__eprj3-eco-pilot\examples\case0-tapeout-rescue-autoheal\buggy_board\breath555.eprj3` | 58 | 40 | 1 | 29 | 6/16 | 0.14 |
| `aidileide__eprj3-eco-pilot\examples\case1-blink-baseline\blink.eprj3` | 14 | 3 | 0 | 3 | — | 0.01 |
| `aidileide__eprj3-eco-pilot\examples\case1-ra6e2-mcu-devboard\board\RA6E2.eprj3` | 73 | 38 | 0 | 40 | — | 0.09 |
| `aidileide__eprj3-eco-pilot\examples\case2-official-eprj3-rollback\board\eprj3-example.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `aidileide__eprj3-eco-pilot\examples\case3-kicad-migrated-audit\board\easyeda-eprj3-project.eprj3` | 52 | 13 | 0 | 0 | — | 0.03 |
| `aidileide__eprj3-eco-pilot\examples\_fixtures\breath555-clean\breath555.eprj3` | 58 | 40 | 1 | 29 | 6/16 | 0.14 |
| `baihanna926-ctrl__PinBridge-Agent\examples\01_mcu_migration_eco\project\industrial_sensor_ctrl.eprj3` | 39 | 21 | 1 | 23 | 14/16 | 0.08 |
| `baihanna926-ctrl__PinBridge-Agent\examples\02_multirail_iot_audit\project\multirail_iot_audit.eprj3` | 34 | 18 | 1 | 18 | 14/16 | 0.07 |
| `c123178__easyeda-pro-production-skills\skills\easyeda-eprj3\examples\blink\blink.eprj3` | 53 | 9 | 0 | 1 | — | 0.02 |
| `c123178__easyeda-pro-production-skills\skills\easyeda-eprj3\examples\easyeda-eprj3-project\easyeda-eprj3-project.eprj3` | 26 | 6 | 0 | 0 | — | 0.02 |
| `c123178__jlc-forge-agent\examples\fixtures\case-e1-defective-board\case_e1_defective_board.eprj3` | 49 | 19 | 1 | 31 | 14/14 | 0.05 |
| `c123178__jlc-forge-agent\examples\fixtures\case-e2-collision-board\case_e2_collision_board.eprj3` | 31 | 10 | 1 | 12 | 13/14 | 0.03 |
| `c123178__jlc-forge-agent\examples\fixtures\case-e3-placeholder-board\case_e3_placeholder_board.eprj3` | 31 | 10 | 1 | 12 | 14/14 | 0.03 |
| `dfsmhfj__RealPassKeyBand\RealPassKeyBand.eprj3` | 70 | 50 | 0 | 21 | — | 0.16 |
| `downsslowly__SpecGuard-EDA\cases\Case1_Industrial_DualLDO_Board\Case1_Industrial_DualLDO_Board.eprj3` | 28 | 16 | 0 | 6 | — | 0.04 |
| `downsslowly__SpecGuard-EDA\cases\Case2_Dual_MOSFET_LoadSwitch_Board\Case2_Dual_MOSFET_LoadSwitch_Board.eprj3` | 25 | 12 | 0 | 6 | — | 0.03 |
| `downsslowly__SpecGuard-EDA\cases\Case3_HeldOut_Domestic_LDO_Board\Case3_HeldOut_Domestic_LDO_Board.eprj3` | 23 | 6 | 0 | 2 | — | 0.02 |
| `downsslowly__SpecGuard-EDA\cases\SpecGuard-DualLDO-Case\SpecGuard-DualLDO-Case.eprj3` | 13 | 8 | 0 | 8 | — | 0.02 |
| `downsslowly__SpecGuard-EDA\cases\SpecGuard-MosfetSwitch-Case\SpecGuard-MosfetSwitch-Case.eprj3` | 10 | 6 | 0 | 8 | — | 0.01 |
| `dreamnotenough__wish2board\cases\A\out\锂电呼吸灯-布局A.eprj3` | 43 | 20 | 0 | 13 | — | 0.06 |
| `dreamnotenough__wish2board\cases\AA\out\WB-AA 双输入或非门.eprj3` | 21 | 12 | 0 | 7 | — | 0.02 |
| `dreamnotenough__wish2board\cases\AB\out\WB-AB 双输入与非门.eprj3` | 21 | 12 | 0 | 8 | — | 0.02 |
| `dreamnotenough__wish2board\cases\AC\out\WB-AC 微电流输入指示灯.eprj3` | 22 | 9 | 0 | 6 | — | 0.02 |
| `dreamnotenough__wish2board\cases\AD\out\WB-AD 慢沿延时反相.eprj3` | 20 | 9 | 0 | 5 | — | 0.02 |
| `dreamnotenough__wish2board\cases\AE\out\WB-AE 五伏逻辑转三伏三反相.eprj3` | 19 | 8 | 0 | 5 | — | 0.02 |
| `dreamnotenough__wish2board\cases\B\out\呼吸灯改版.eprj3` | 46 | 21 | 0 | 13 | — | 0.06 |
| `dreamnotenough__wish2board\cases\B\rebuild\呼吸灯改版.eprj3` | 40 | 19 | 1 | 13 | 6/6 | 0.02 |
| `dreamnotenough__wish2board\cases\D\out\锂电呼吸灯-4层.eprj3` | 43 | 20 | 0 | 13 | — | 0.05 |
| `dreamnotenough__wish2board\cases\E\out\锂电呼吸灯-6层.eprj3` | 43 | 20 | 0 | 13 | — | 0.05 |
| `dreamnotenough__wish2board\cases\F\out\WB-F 双级脉宽平滑.eprj3` | 20 | 8 | 0 | 4 | — | 0.02 |
| `dreamnotenough__wish2board\cases\G\out\WB-G 交流耦合与隔直.eprj3` | 20 | 8 | 0 | 4 | — | 0.01 |
| `dreamnotenough__wish2board\cases\H\out\WB-H 语音频带无源滤波.eprj3` | 20 | 8 | 0 | 4 | — | 0.01 |
| `dreamnotenough__wish2board\cases\I\out\WB-I 低压 ADC 分压前端.eprj3` | 20 | 8 | 0 | 4 | — | 0.02 |
| `dreamnotenough__wish2board\cases\J\out\WB-J 双级高通实验.eprj3` | 20 | 8 | 0 | 4 | — | 0.02 |

## 连接器最多的工程

| 工程 | 连接器 | 连接器引脚 | 已连导线 |
|---|---:|---:|---:|
| `pluto566__board-harness-compat-workflow\evidence\boards\cybertrack_a1_a4\A4\CyberTrack-A4.eprj3` | 15 | 81 | 70 |
| `XinOrigin__pogoforge\fixtures\cybertrack-a4\CyberTrack-A4.eprj3` | 15 | 81 | 70 |
| `pluto566__board-harness-compat-workflow\evidence\boards\cybertrack_a1_a4\A3\CyberTrack-A3.eprj3` | 14 | 79 | 68 |
| `pluto566__board-harness-compat-workflow\evidence\boards\cybertrack_a1_a4\A2\CyberTrack-A2.eprj3` | 13 | 76 | 65 |
| `pluto566__board-harness-compat-workflow\evidence\boards\cybertrack_a1_a4\A1\CyberTrack-A1.eprj3` | 11 | 46 | 40 |
| `dreamnotenough__wish2board\cases\Q\out\STM32 最小系统板（LQFP-48 + 8MHz + LDO）.eprj3` | 3 | 10 | 10 |
| `gjjjjjjjjjy__easyboard\examples\rs485-3v3\eda-project\rs485-3v3.eprj3` | 2 | 19 | 13 |
| `humbertcleopatr-hash__mechpcb-studio\examples\boards\breathing-led-555\breathing-led-555.eprj3` | 2 | 8 | 8 |
| `humbertcleopatr-hash__mechpcb-studio\examples\boards\trap-control-board\trap-control-board.eprj3` | 2 | 8 | 8 |
| `humbertcleopatr-hash__mechpcb-studio\examples\case01_555_breathing\iter1_eco_resolved\breathing-led-555\breathing-led-555.eprj3` | 2 | 8 | 8 |

## 方法与复现

1. 用 GitHub 搜索枚举含嘉立创工程文件的公开仓库（关键词 `eprj3` / `lceda` / `嘉立创EDA`）。
2. 只拉取每个工程的 `.eprj3` 清单与 `sch/**/*.esch2` 页面，不克隆整仓（`tools/corpus.py fetch`）。
3. 对每个工程跑 `doctor` + `spec`，记录文档块、元件、连接器、网络、引脚解析情况与耗时。
4. 语料不进版本库；上面的数字可用仓库内脚本复现：

```bash
python tools/corpus.py list  --limit 260 --pages 2
python tools/corpus.py fetch --limit 260 --jobs 12 --deadline 900
python tools/corpus.py run   --out docs/STABILITY.md
```

> 说明：`运行` 阶段全程离线，不联网、不需要嘉立创客户端。