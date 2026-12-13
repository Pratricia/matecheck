# 真实工程批量验证

口径：只统计**带原理图页、且有带位号元件**的工程。无页面的、空夹具、非 folder 清单的工程跳过并单独计数。

- 工程总数：**151**
  - 无原理图页：10
  - 有页面但空板（无位号元件）：37
  - 清单不是 folder 格式：5
- 参与评估：**99**
- 解析成功：**99**（100.0%）
- 解析失败：**0**
- 成功工程中识别出连接器的：**15**
- 跳过的坏行（截断/跨行字符串）：0
- 连接器引脚总数：233
  - 已连到导线：**179**（76.8%）
  - 其中有网名：**109**（46.8%）
- 单工程耗时：中位 0.04s / p95 0.47s / 最慢 4.56s

## 明细（前 60 个）

| 工程 | 文档块 | 元件 | 连接器 | 网络 | 针解析 | 耗时(s) |
|---|---:|---:|---:|---:|---|---:|
| `1demon5__refit\fixtures\REFITCaseE\REFITCaseE.eprj3` | 18 | 6 | 0 | 7 | — | 0.02 |
| `682012__jlc-eprj3-doctor\cases\case1_official_example\eprj3-example.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `682012__jlc-eprj3-doctor\cases\case2_defect_demo\eprj3-example.eprj3` | 48 | 12 | 0 | 0 | — | 0.05 |
| `682012__jlc-eprj3-doctor\cases\case3_diff_pair\eprj3-example.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `7vLLL__eprj3diff\examples\real-case\v1\DiffDemo.eprj3` | 17 | 3 | 0 | 3 | — | 0.02 |
| `7vLLL__eprj3diff\examples\real-case\v2\DiffDemo.eprj3` | 17 | 2 | 0 | 3 | — | 0.02 |
| `Absurdity233__PhysPCB-Agent\cases\case1_power_pour_neck\project\project.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `Absurdity233__PhysPCB-Agent\cases\case2_highspeed_impedance_astar\project\project.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `Absurdity233__PhysPCB-Agent\cases\case3_narrow_corridor_rollback\project\project.eprj3` | 48 | 12 | 0 | 0 | — | 0.04 |
| `Absurdity233__PhysPCB-Agent\cases\case4_infeasible_lock\project\project.eprj3` | 48 | 12 | 0 | 0 | — | 0.04 |
| `Absurdity233__PhysPCB-Agent\tests\fixtures\official_example\eprj3-example.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `aidileide__eprj3-eco-pilot\examples\case0-tapeout-rescue-autoheal\buggy_board\breath555.eprj3` | 58 | 40 | 1 | 29 | 6/16 | 0.14 |
| `aidileide__eprj3-eco-pilot\examples\case1-blink-baseline\blink.eprj3` | 14 | 3 | 0 | 3 | — | 0.01 |
| `aidileide__eprj3-eco-pilot\examples\case1-ra6e2-mcu-devboard\board\RA6E2.eprj3` | 73 | 38 | 0 | 40 | — | 0.1 |
| `aidileide__eprj3-eco-pilot\examples\case2-official-eprj3-rollback\board\eprj3-example.eprj3` | 48 | 12 | 0 | 0 | — | 0.03 |
| `aidileide__eprj3-eco-pilot\examples\case3-kicad-migrated-audit\board\easyeda-eprj3-project.eprj3` | 52 | 13 | 0 | 0 | — | 0.04 |
| `aidileide__eprj3-eco-pilot\examples\_fixtures\breath555-clean\breath555.eprj3` | 58 | 40 | 1 | 29 | 6/16 | 0.16 |
| `c123178__easyeda-pro-production-skills\skills\easyeda-eprj3\examples\blink\blink.eprj3` | 53 | 9 | 0 | 1 | — | 0.03 |
| `c123178__easyeda-pro-production-skills\skills\easyeda-eprj3\examples\easyeda-eprj3-project\easyeda-eprj3-project.eprj3` | 26 | 6 | 0 | 0 | — | 0.02 |
| `c123178__jlc-forge-agent\examples\fixtures\case-e1-defective-board\case_e1_defective_board.eprj3` | 49 | 19 | 1 | 31 | 14/14 | 0.07 |
| `c123178__jlc-forge-agent\examples\fixtures\case-e2-collision-board\case_e2_collision_board.eprj3` | 31 | 10 | 1 | 12 | 13/14 | 0.03 |
| `c123178__jlc-forge-agent\examples\fixtures\case-e3-placeholder-board\case_e3_placeholder_board.eprj3` | 31 | 10 | 1 | 12 | 14/14 | 0.03 |
| `dfsmhfj__RealPassKeyBand\RealPassKeyBand.eprj3` | 70 | 50 | 0 | 21 | — | 0.21 |
| `dreamnotenough__wish2board\cases\A\out\锂电呼吸灯-布局A.eprj3` | 43 | 20 | 0 | 13 | — | 0.07 |
| `dreamnotenough__wish2board\cases\B\out\呼吸灯改版.eprj3` | 46 | 21 | 0 | 13 | — | 0.09 |
| `dreamnotenough__wish2board\cases\B\rebuild\呼吸灯改版.eprj3` | 40 | 19 | 0 | 13 | — | 0.03 |
| `dreamnotenough__wish2board\cases\D\out\锂电呼吸灯-4层.eprj3` | 43 | 20 | 0 | 13 | — | 0.1 |
| `dreamnotenough__wish2board\cases\E\out\锂电呼吸灯-6层.eprj3` | 43 | 20 | 0 | 13 | — | 0.06 |
| `dreamnotenough__wish2board\cases\K\out\锂电呼吸灯-16P-v2.eprj3` | 43 | 20 | 0 | 15 | — | 0.06 |
| `dreamnotenough__wish2board\cases\L\out\3通道低压调光.eprj3` | 58 | 43 | 0 | 25 | — | 0.12 |
| `dreamnotenough__wish2board\cases\M\out\4通道低压调光.eprj3` | 68 | 56 | 0 | 32 | — | 0.19 |
| `dreamnotenough__wish2board\cases\N\out\锂电呼吸灯-16P-N.eprj3` | 43 | 20 | 0 | 15 | — | 0.08 |
| `dreamnotenough__wish2board\cases\P\out\TB6612 双路电机驱动模块.eprj3` | 17 | 13 | 0 | 14 | — | 0.03 |
| `dreamnotenough__wish2board\cases\Q\out\STM32 最小系统板（LQFP-48 + 8MHz + LDO）.eprj3` | 38 | 18 | 0 | 13 | — | 0.05 |
| `dreamnotenough__wish2board\cases\R\out\双路电源与压降测量.eprj3` | 32 | 14 | 0 | 6 | — | 0.06 |
| `dreamnotenough__wish2board\cases\T\out\5V-3V3-DCDC-buck.eprj3` | 19 | 11 | 0 | 4 | — | 0.03 |
| `dreamnotenough__wish2board\examples\01-blink555\project\blink555.eprj3` | 41 | 18 | 0 | 13 | — | 0.06 |
| `easyeda__easyeda-eprj3-format\example\eprj3-example\eprj3-example.eprj3` | 48 | 12 | 0 | 0 | — | 0.05 |
| `easyeda__easyeda-viewer\samples\H610-eprj3\电脑主板-H610-PCB-完整版.eprj3` | 1415 | 951 | 6 | 746 | 26/29 | 4.56 |
| `easyeda__easyeda-viewer\samples\RA6E2-eprj3\RA6E2.eprj3` | 73 | 38 | 0 | 40 | — | 0.12 |
| `easyeda__easyeda-viewer\samples\X86-PC-eprj3\X86-PC-eprj3.eprj3` | 258 | 131 | 0 | 89 | — | 0.72 |
| `easyeda__kicad-to-easyeda-eprj3\example\easyeda\easyeda-eprj3-project\easyeda-eprj3-project.eprj3` | 52 | 13 | 0 | 0 | — | 0.09 |
| `gjjjjjjjjjy__easyboard\examples\aht20-node\eda-project\aht20-node.eprj3` | 58 | 25 | 1 | 9 | 0/16 | 0.41 |
| `gjjjjjjjjjy__easyboard\examples\ch340-3v3-mini\eda-project\ch340-3v3-mini.eprj3` | 28 | 10 | 1 | 8 | 6/16 | 0.25 |
| `gjjjjjjjjjy__easyboard\examples\ch340-3v3-ttl\eda-project\ch340-3v3-ttl.eprj3` | 144 | 48 | 1 | 8 | 6/16 | 0.47 |
| `gjjjjjjjjjy__easyboard\examples\rs485-3v3\eda-project\rs485-3v3.eprj3` | 51 | 14 | 1 | 6 | 0/16 | 0.16 |
| `gjjjjjjjjjy__easyboard\examples\th-node-qwiic\eda-project\th-node-qwiic.eprj3` | 312 | 122 | 1 | 11 | 0/16 | 1.02 |
| `huicishengbodebianfu__eco-copilot\fixtures\board\R1Spike.eprj3` | 11 | 3 | 0 | 0 | — | 0.02 |
| `klxf__STM32Ruler_Demo.eprj3\STM32Ruler_Demo.eprj3` | 66 | 32 | 0 | 43 | — | 0.2 |
| `lemonsana__layout-polish-agent\examples\faulty-vs-fixed\faulty\stm32f405_faulty.eprj3` | 76 | 63 | 0 | 68 | — | 0.26 |
| `lemonsana__layout-polish-agent\examples\faulty-vs-fixed\fixed\stm32f405_fixed.eprj3` | 76 | 63 | 0 | 68 | — | 0.35 |
| `lemonsana__layout-polish-agent\samples\current_0_20ma_board\current_0_20ma_board.eprj3` | 105 | 81 | 0 | 22 | — | 0.42 |
| `lemonsana__layout-polish-agent\samples\official_ref\ra6e2_eprj3\RA6E2.eprj3` | 73 | 38 | 0 | 40 | — | 0.18 |
| `lemonsana__layout-polish-agent\samples\stm32f405_board\stm32f405_board.eprj3` | 76 | 63 | 0 | 68 | — | 0.4 |
| `lemonsana__layout-polish-agent\samples\usb_hub_board\usb_hub_board.eprj3` | 83 | 66 | 0 | 33 | — | 0.41 |
| `linxi27667__agent-eda-flow\examples\case1-555-typec-breath-led\board_eprj3\typec_555_breath_led.eprj3` | 29 | 10 | 0 | 8 | — | 0.04 |
| `linxi27667__agent-eda-flow\examples\case2-4layer-mcu-emc-audit\faulty_board\mcu_4layer_emc_faulty.eprj3` | 36 | 12 | 0 | 8 | — | 0.04 |
| `linxi27667__agent-eda-flow\examples\case2-4layer-mcu-emc-audit\fixed_board\mcu_4layer_emc_fixed.eprj3` | 37 | 13 | 0 | 8 | — | 0.05 |
| `linxi27667__agent-eda-flow\examples\case3-industrial-io-spice-handoff\rev_a\open_io_module_rev_a.eprj3` | 26 | 6 | 0 | 6 | — | 0.02 |
| `linxi27667__agent-eda-flow\examples\case3-industrial-io-spice-handoff\rev_b\open_io_module_rev_b.eprj3` | 27 | 7 | 0 | 8 | — | 0.03 |