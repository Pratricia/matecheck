# 真实工程批量验证

- 工程总数：**152**
- 解析成功：**146**（96.1%）
- 解析失败：**6**
- 连接器引脚总数：109
- 已解析到网络的引脚：38
- 引脚网络解析率：**34.9%**
- 单工程耗时：中位 0.00s / p95 0.11s / 最慢 3.40s

## 失败分类

| 类型 | 数量 |
|---|---:|
| ValueError | 5 |
| PermissionError | 1 |

## 失败明细

| 工程 | 错误 |
|---|---|
| `klxf__STM32Ruler_Demo.eprj3` | PermissionError: [Errno 13] Permission denied: 'D:\\项目集\\26\\corpus\\klxf__STM32Ruler_Demo.eprj3' |
| `klein4861__boarddiff\examples\case4-git-mode\Basic.eprj3` | ValueError: Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |
| `klein4861__boarddiff\tests\fixtures\basic\Basic.eprj3` | ValueError: Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |
| `klein4861__boarddiff\tests\fixtures\basic_v2\case1\Basic.eprj3` | ValueError: Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |
| `klein4861__boarddiff\tests\fixtures\basic_v2\case2\Basic.eprj3` | ValueError: Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |
| `klein4861__boarddiff\tests\fixtures\basic_v2\case3\Basic.eprj3` | ValueError: Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |

## 明细（前 60 个）

| 工程 | 文档块 | 元件 | 连接器 | 网络 | 针解析 | 耗时(s) |
|---|---:|---:|---:|---:|---|---:|
| `1demon5__refit\fixtures\REFITCaseE\REFITCaseE.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `682012__jlc-eprj3-doctor\cases\case1_official_example\eprj3-example.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `682012__jlc-eprj3-doctor\cases\case2_defect_demo\eprj3-example.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `682012__jlc-eprj3-doctor\cases\case3_diff_pair\eprj3-example.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `7vLLL__eprj3diff\examples\real-case\v1\DiffDemo.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `7vLLL__eprj3diff\examples\real-case\v2\DiffDemo.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `Absurdity233__PhysPCB-Agent\cases\case1_power_pour_neck\project\project.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `Absurdity233__PhysPCB-Agent\cases\case2_highspeed_impedance_astar\project\project.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `Absurdity233__PhysPCB-Agent\cases\case3_narrow_corridor_rollback\project\project.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `Absurdity233__PhysPCB-Agent\cases\case4_infeasible_lock\project\project.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `Absurdity233__PhysPCB-Agent\cases\case5_official_4layer_ai_board\project\project.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `Absurdity233__PhysPCB-Agent\tests\fixtures\official_example\eprj3-example.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `aidileide__eprj3-eco-pilot\examples\case0-tapeout-rescue-autoheal\buggy_board\breath555.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `aidileide__eprj3-eco-pilot\examples\case1-blink-baseline\blink.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `aidileide__eprj3-eco-pilot\examples\case1-ra6e2-mcu-devboard\board\RA6E2.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `aidileide__eprj3-eco-pilot\examples\case2-official-eprj3-rollback\board\eprj3-example.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `aidileide__eprj3-eco-pilot\examples\case3-kicad-migrated-audit\board\easyeda-eprj3-project.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `aidileide__eprj3-eco-pilot\examples\case4-4layer-294part-audit\board\prompt-badge-4layer.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `aidileide__eprj3-eco-pilot\examples\_fixtures\breath555-clean\breath555.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `c123178__easyeda-pro-production-skills\skills\easyeda-eprj3\examples\blink\blink.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `c123178__easyeda-pro-production-skills\skills\easyeda-eprj3\examples\easyeda-eprj3-project\easyeda-eprj3-project.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `c123178__easyeda-pro-production-skills\skills\easyeda-eprj3\templates\project-index.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `c123178__jlc-forge-agent\examples\fixtures\case-e1-defective-board\case_e1_defective_board.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `c123178__jlc-forge-agent\examples\fixtures\case-e2-collision-board\case_e2_collision_board.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `c123178__jlc-forge-agent\examples\fixtures\case-e3-placeholder-board\case_e3_placeholder_board.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `dfsmhfj__RealPassKeyBand\RealPassKeyBand.eprj3` | 70 | 50 | 0 | 21 | — | 0.18 |
| `dreamnotenough__wish2board\cases\A\out\锂电呼吸灯-布局A.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `dreamnotenough__wish2board\cases\B\out\呼吸灯改版.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `dreamnotenough__wish2board\cases\B\rebuild\呼吸灯改版.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `dreamnotenough__wish2board\cases\D\out\锂电呼吸灯-4层.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `dreamnotenough__wish2board\cases\E\out\锂电呼吸灯-6层.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `dreamnotenough__wish2board\cases\K\out\锂电呼吸灯-16P-v2.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `dreamnotenough__wish2board\cases\L\out\3通道低压调光.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `dreamnotenough__wish2board\cases\M\out\4通道低压调光.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `dreamnotenough__wish2board\cases\N\out\锂电呼吸灯-16P-N.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `dreamnotenough__wish2board\cases\P\out\TB6612 双路电机驱动模块.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `dreamnotenough__wish2board\cases\Q\out\STM32 最小系统板（LQFP-48 + 8MHz + LDO）.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `dreamnotenough__wish2board\cases\R\out\双路电源与压降测量.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `dreamnotenough__wish2board\cases\T\out\5V-3V3-DCDC-buck.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `dreamnotenough__wish2board\examples\01-blink555\project\blink555.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `easyeda__easyeda-eprj3-format\example\eprj3-example\eprj3-example.eprj3` | 48 | 12 | 0 | 0 | — | 0.05 |
| `easyeda__easyeda-eprj3-skill\templates\project-index.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `easyeda__easyeda-viewer\samples\H610-eprj3\电脑主板-H610-PCB-完整版.eprj3` | 1367 | 927 | 6 | 721 | 26/29 | 3.4 |
| `easyeda__easyeda-viewer\samples\RA6E2-eprj3\RA6E2.eprj3` | 73 | 38 | 0 | 40 | — | 0.13 |
| `easyeda__easyeda-viewer\samples\X86-PC-eprj3\X86-PC-eprj3.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `easyeda__kicad-to-easyeda-eprj3\example\easyeda\easyeda-eprj3-project\easyeda-eprj3-project.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `easyeda__using-easyeda-cli-to-design-pcb-with-ai\board\rev3-4layer\prompt-badge-4layer.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `Edward-e-o__Shell2Eprj-JLCEDA-MCAD\tests\fixtures\industrial_controller_board\industrial_controller_board.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `Edward-e-o__Shell2Eprj-JLCEDA-MCAD\tests\fixtures\sensor_board_base\sensor_board_base.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `Edward-e-o__Shell2Eprj-JLCEDA-MCAD\tests\fixtures\sunken_typec_board\sunken_typec_board.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `gjjjjjjjjjy__easyboard\examples\aht20-node\eda-project\aht20-node.eprj3` | 58 | 25 | 1 | 9 | 0/16 | 0.17 |
| `gjjjjjjjjjy__easyboard\examples\ch340-3v3-mini\eda-project\ch340-3v3-mini.eprj3` | 28 | 10 | 1 | 8 | 6/16 | 0.13 |
| `gjjjjjjjjjy__easyboard\examples\ch340-3v3-ttl\eda-project\ch340-3v3-ttl.eprj3` | 144 | 48 | 1 | 8 | 6/16 | 0.3 |
| `gjjjjjjjjjy__easyboard\examples\rs485-3v3\eda-project\rs485-3v3.eprj3` | 51 | 14 | 1 | 6 | 0/16 | 0.11 |
| `gjjjjjjjjjy__easyboard\examples\th-node-qwiic\eda-project\th-node-qwiic.eprj3` | 312 | 122 | 1 | 11 | 0/16 | 0.69 |
| `huicishengbodebianfu__eco-copilot\docs\api\_raw\index-shape.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `huicishengbodebianfu__eco-copilot\fixtures\board\R1Spike.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `huicishengbodebianfu__eco-copilot\fixtures\mini\X.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `JLCproject-hardwareengineer__hardwareengineer\data\easyeda_skill\reference\rev3-4layer\prompt-badge-4layer.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |
| `Kananosa__eprj3-lens\examples\base\DemoBoard.eprj3` | 0 | 0 | 0 | 0 | — | 0.0 |