# brief

状态：**P0 / P1 / P2 完成（P2 = 故障分区 locate，2026-12-14 补回）**
赛道：工具生态
日期：2026-12-13（P2 更新 2026-12-14）

> 2026-12-14 追加：`fix` 分步修复——定位之后继续一步一步带人改到复验通过，见 `docs/FIX.md`。

## 项目

**MateCheck（对接检查）**：读嘉立创EDA专业版 `.eprj3` 工程，导出的不是电路分析，而是**接口**——连接器每一针是什么、以及两块板能不能直接插一起。

三层，按可独立验收的顺序：

| 层 | 能力 | 输入 | 输出 |
|---|---|---|---|
| P0 | 接口规格书 | 单板 | `J1` 逐针表（针号 / 网络 / 方向 / 电压域），Markdown + CSV |
| P1 | 对接检查 | 两块板 | 逐针对齐表 + `会烧 / 不通 / 通过` 判定 + 改针建议 |
| P2 | 故障分区：给实测电压/电阻，判断哪块板、哪一针、几处问题 | 两块板 + 实测读数 | 故障板 + 针号 + 依据 + 还需测什么 |

P2 只定位到板，不定位到元件——这条要写进 README，主动划界。

## 为什么是它

- 59 个参赛仓库、GitHub 全站检索：`connector pinout checker` / `eprj3 connector` / `board to board connector verify` **全部 0 命中**。
- 空位是结构性的：所有 EDA 工具都是单工程视角，"两个工程之间的关系"天然看不见。
- 不做诊断器：`HAJImi0507/jlceda-board-agent` 已经做得很深（焊盘、走线、波形、固件、编辑器内高亮），正面撞车没有胜算。

## 已完成的实测结论（决定架构的事实）

| 事实 | 证据 |
|---|---|
| `.eprj3` 是**目录**，不是压缩包 | 清单 JSON + `sch/*.esch2` + `pcb/*.epcb2` |
| `.esch2` 是**追加日志**，空体=删除 | 51412 行里 35484 行空体；按 58 个 DOCHEAD 回放后存活 15870 元素 |
| 一个文件里有 58 个文档块 | 21 SYMBOL + 21 DEVICE + 14 FOOTPRINT + 1 SCH_PAGE + 1 BLOB |
| 器件参数就在属性里 | `Value`、`Tolerance`、`LCSC Part Name`、`Datasheet`、`Manufacturer Part` |
| 网络名挂在**导线**上 | 229 个 `ATTR key=NET`，`parentId` 全部指向 WIRE id |
| 导线几何在 LINE 里 | `LINE{startX,startY,endX,endY,lineGroup=导线id}` |
| 引脚在 SYMBOL 文档里 | 页面里 PIN 元素数 = 0，必须做坐标变换 |

→ 结论：**位号/器件/参数已经能拿，引脚→网络还需要几何连通**。这是 W1 的最后一块。

## 验收表（README 最终要含此表）

| # | 能力 | 命令 | 预期 |
|---|---|---|---|
| 1 | 工程自检 | `matecheck doctor <工程>` | 打印文档块数、位号数、网络数、连接器数 |
| 2 | 接口规格书 | `matecheck spec <工程> --connector J1` | 逐针表，针号/网络/电压域齐备 |
| 3 | 对接通过 | `matecheck mate A/ B/` | 判定 PASS，无冲突 |
| 4 | 电源错位 | `matecheck mate fixtures/bad_5v_3v3` | 判 `POWER_CONFLICT`，指出针号与两侧网络 |
| 5 | 方向错 | `matecheck mate fixtures/bad_tx_tx` | 判 `DIRECTION`，建议交换针 |
| 6 | 悬空针 | `matecheck mate fixtures/bad_open` | 判 `OPEN_PIN` |
| 7 | 针数不符 | `matecheck mate fixtures/bad_pincount` | 判 `PIN_COUNT`，不被静默对齐 |
| 8 | 分区 | `matecheck locate <A> <B> --connector J1 --values readings.csv` | 输出"故障在底板，第 1 针对地短路"及读数依据 |
| 9 | 离线 | 无客户端、断网 `pytest -q` | 全绿 |
| 10 | 多模型 | `matecheck explain --provider deepseek` / 另一家 | 同一断言通过，记录厂商与模型版本 |

## 里程碑

| 周 | 目标 |
|---|---|
| W1（本周） | 回放解析器 ✅、器件/参数 ✅、连接器识别 ✅、**引脚→网络（几何）** |
| W2 | 规格书导出（P0）+ 测试 |
| W3 | 对接检查（P1）+ 6 类判定 + fixture |
| W4 | 跨板分区（P2）+ 报告 |
| W5 | MCP + 多模型 + 兼容性矩阵 |
| W6 | README/验收表/视频/提交 |

## 模型矩阵（兼容性加分）

规则要求：**同一作品版本 + 同一组测试样例**，每家须注明模型名称及版本、附测试样例、预期结果、运行命令。

计划验证（2026-12-13 逐个实测连通性，全部走 OpenCode Go 宿主，零额外成本）：

| 厂商 | 模型 | 实测 |
|---|---|---|
| 深度求索 | `opencode-go/deepseek-v4.1-flash` | ✅ 12.4s |
| 智谱 | `opencode-go/glm-5.4` | ✅ 3.1s |
| MiniMax | `opencode-go/minimax-m4` | ✅ 3.2s |
| 月之暗面 | `opencode-go/kimi-k3` | ✅ 5.4s |
| OpenAI | `opencode-go/gpt-6-luna` | ✅ 3.1s |
| Google | `opencode-go/gemini-4-argon` | ✅ 5.8s |
| Anthropic | `opencode-go/claude-haiku-5-5` | ✅ 2.7s |
| 阶跃星辰 | `opencode-go/step-5` | ✅ 3.4s |
| 美团 | `opencode-go/longcat-2.5` | ✅ 4.4s |
| 小米 | `opencode-go/mimo-v2.6-flash` | ✅ 2.7s |
| 待确认 | `opencode-go/hy4` | ✅ 4.3s（疑似腾讯混元，厂商未确认前不计入） |
| 阿里通义 | `opencode-go/qwen3.7-plus` | ❌ `provider.no-route: Model unavailable` |

→ **可计分厂商 10 家**（不含 hy4）。连通性只是第一关，正式记录要用同一组样例跑。

实测命令（连通用例）：
```
opencode run -m opencode-go/<model> --format json --archived "reply with exactly: ok"
```
赛事原文允许「云端 API、Agent 宿主或本地模型」三种接入方式，宿主方式合规。

记录产物（每跑一次生成一个，进仓库）：

```
records/<provider>/<model>/<YYYY-MM-DD>.json
  { provider, model, version, date, case, prompt_sha256,
    command, expected, actual, pass }
docs/MODEL-MATRIX.md      # 汇总表：厂商 / 模型 / 日期 / 通过用例数
```

一条命令跑全部：`matecheck matrix --case fixtures/bad_5v_3v3 --providers all`
单家：`matecheck explain --provider deepseek --case ...`

适配器两种后端：

1. **宿主后端（默认）**：`opencode run -m opencode-go/<model> --format json --archived "<prompt>"`，零额外成本，无 key。
2. **直连后端（可选）**：任何 OpenAI 兼容端点 + 环境变量 `MATE_LLM_BASE_URL` / `MATE_LLM_API_KEY`，用于补充订阅外的厂商。

原则：**没跑通的不写进表**，缺失即空着。占位符、编造的版本号一律不写。

## 提交前检查清单（DoD，逐条打勾才提交）

- [ ] 验收表 10 项全部实测通过，README 里每项都有命令与产物路径
- [ ] `pytest -q` 在无客户端、断网环境下全绿
- [ ] **模型矩阵：用同一组 fixture + 同一段提示词，把 10 家厂商各跑一遍**（DeepSeek / 智谱 / MiniMax / 月之暗面 / OpenAI / Google / Anthropic / 阶跃 / 美团 / 小米），记录写入 `records/`，汇总进 `docs/MODEL-MATRIX.md`
- [ ] 记录里 model 名称、厂商返回的版本号、日期、命令、样例、预期、实际齐全，缺的留空不编
- [ ] README 首屏有参赛话题 `#嘉立创EDA AI生态热身赛`
- [ ] 演示视频：按验收表逐条演示，简介里贴同一张表并带话题
- [ ] `docs/limits.md` 写明"只定位到板、不定位到元件"等边界
- [ ] commit 记录连续、无一次性上传
- [ ] 仓库公开可访问

## 风险

| 风险 | 现状 | 对策 |
|---|---|---|
| 引脚→网络需几何变换 | 未验证 | 用已知 2 脚器件反推变换（旋转/镜像 4 种组合暴力比对），选出能对上导线的那个，再固定下来 |
| 连接器没有统一判据 | 已解决 heuristic，3 候选 | 用 `Type` / `LCSC Part Name` / `Description` 三类文本，允许用户显式指定 |
| 工程多为单板 | — | P0 单板即有价值，P1/P2 才需要成对 |
| 时间 | 每天 1–2 小时 | P2 可砍，P0+P1 仍是完整作品 |
