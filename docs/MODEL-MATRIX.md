# 模型矩阵（3 个样例）

同一作品版本、同一组样例，每个厂商跑 3 个：设计通过 / 单故障 / 多故障。
判定：结论与引擎一致，且不出现事实之外的数值。

| 厂商 | 模型 | 通过 | 单故障 | 多故障 | 合计 |
|---|---|---:|---:|---:|---:|
| deepseek | `opencode-go/deepseek-v4.1-flash` | 通过 | 通过 | 通过 | **3/3** |
| zhipu | `opencode-go/glm-5.4` | 通过 | 通过 | 通过 | **3/3** |
| minimax | `opencode-go/minimax-m4` | 通过 | 通过 | 通过 | **3/3** |
| moonshot | `opencode-go/kimi-k3` | 通过 | 通过 | 通过 | **3/3** |
| openai | `opencode-go/gpt-6-luna` | 通过 | 通过 | 通过 | **3/3** |
| google | `opencode-go/gemini-4-argon` | 通过 | 通过 | 通过 | **3/3** |
| anthropic | `opencode-go/claude-haiku-5-5` | 通过 | 通过 | 通过 | **3/3** |
| stepfun | `opencode-go/step-5` | 通过 | 通过 | 通过 | **3/3** |
| meituan | `opencode-go/longcat-2.5` | 通过 | 通过 | 通过 | **3/3** |
| xiaomi | `opencode-go/mimo-v2.6-flash` | 通过 | 通过 | 通过 | **3/3** |

合计：**30/30**。

逐条记录（含 prompt_sha256、原始输出、事实外数字）在 `records/<样例>/<厂商>/<模型>/<日期>.json`。