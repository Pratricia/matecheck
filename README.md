# MateCheck · 板对板对接检查

> 读嘉立创EDA专业版工程（`.eprj3`），导出**连接器接口规格书**，检查**两块板能不能直接插一起**，板子做回来出问题时**分区到哪块板、哪一针**。

`#嘉立创EDA AI生态热身赛`

---

## 为什么做这个

一块核心板接一块底板，插上电，冒烟了。原因往往不是元件坏，而是**两根针接错了**：5V 进了 3.3V 域、UART 的 TX 接成了 TX、电源对到了地。

这类错误判据确定、后果致命，但现在只能靠人工对照两张原理图的连接器脚位。

而且现有 EDA 工具**全部是单工程视角**——打开一个工程只能看见自己，结构上看不见"两个工程之间"的关系。所以这类错误系统性失查。

设计改对了，板子焊回来还可能不工作：连锡、稳压器没起振、地没接上。这时问题变成"**哪块板、哪一针**"。
MateCheck 不让人自己分析：它给出测点，人照着量电压/电阻，把读数交回来，工具直接分区并给出依据。

与同赛项目的关系：工程体检、版本 diff、换料/换主控都有人做深；**板对板对接与实物故障分区没有第二家**。
最接近的是"线束兼容"（设计阶段算该退哪几针），我们管的是"已经做回来了，哪块板坏了"。详见 [`docs/COMPARE.md`](docs/COMPARE.md)。

## 能做什么

| 层 | 能力 | 状态 |
|---|---|---|
| P0 | **接口规格书**：连接器逐针表（针号 / 网络 / 分类 / 引脚名），Markdown 输出 | ✅ |
| P1 | **对接检查**：两块板逐针对拍，6 类判定 + 冲突清单 + 改针建议 | ✅ 核心规则 |
| P2 | **故障分区**：给实测电压/电阻，判断**哪块板、哪一针、共几处**，并给出依据 | ✅ 核心闭环 |
| P3 | **分步修复**：一处一处来，每步测什么、通过/不通过怎么办，复验通过才算修好 | ✅ 核心闭环 |
| P4 | **在位测量表**：插着板子不拆，每一针该是多少伏、用什么表测 | ✅ |
| P5 | **上手指引**：先做什么、命令是什么、看什么、怎么算过 | ✅ |
| P6 | **HTML 报告**：测点表 / 分区结论 / 修复流程，单文件离线、可打印 | ✅ |
| P7 | **网页工作台**（`matecheck ui`）：选工程 → 规格 → 对接 → 实测 → 修复，一步步带着走 | ✅ |

### 闭环怎么走

```
spec      这一针应该是什么
  ↓
mate      两块板的设计对不对（不用测就能判）
  ↓
measure   该测哪几针、期望多少
  ↓
locate    把实测值交回来 → 哪块板、哪一针、几处问题
  ↓
fix       一步一步改，每步回报读数；复验通过才收工
```

人只负责照着测、照着改，判断由工具做。

分区方法、判据与限制见 [`docs/LOCATE.md`](docs/LOCATE.md)；修复流程见 [`docs/FIX.md`](docs/FIX.md)。

### P1 的判定规则

| 规则 | 含义 | 级别 |
|---|---|---|
| `POWER_CONFLICT` | 两侧都是电源但电压不同（5V ↔ 3.3V） | 阻断 |
| `POWER_TO_GROUND` | 电源对地，上电即短路 | 阻断 |
| `POWER_TO_SIGNAL` | 电源/地直连信号 | 阻断 |
| `DIRECTION` | 两个输出（或两个输入）接在同一针，未交叉 | 阻断 |
| `DIFF_POLARITY` | 差分对极性反（D+ ↔ D-） | 阻断 |
| `OPEN_PIN` | 一侧有网络、另一侧悬空 | 提示 |
| `PIN_COUNT` | 连接器针数不一致 | 阻断 |

### 结论怎么判

| 结论 | 触发条件 | 给人什么建议 |
|---|---|---|
| **通过** | 没有任何发现 | 按这份针表接线 |
| **可以对接，但有风险** | 只有提示级问题（如 `OPEN_PIN`） | 先上电，事后再补 |
| **不可直接对接** | 至少一处阻断级问题 | 先断电，按报告第一条改 |

每条发现都带四项：**现状（两侧网络）→ 后果 → 怎么改 → 改完怎么验**。不会只报错不给路。

## 安装

无第三方依赖，Python ≥ 3.10。

```bash
python -m pip install -e .
```

## 用法

### 给普通用户：网页工作台

```bash
matecheck ui
```

浏览器会自动打开 `http://127.0.0.1:8765/`，按正常人的顺序走：

1. **选两份工程**：主板、对板各选一个文件夹（也可点「用示例试试」）；
2. **接口规格书**：两侧连接器逐针对照；
3. **能不能对接**：通过 / 有风险 / 不可直接对接，每条都给「怎么改」；
4. **按提示实测**：一次只问一项，填读数；不够就继续问，够了直接给结论；
5. **分步修复**：一步一个读数，通过进下一步，最后回到原针复验；
6. **完成**。

只监听本机、纯离线、标准库实现；工程文件只在本机读取，不上传。

| 选工程 | 能不能对接 |
|---|---|
| ![](docs/images/ui-step1.jpg) | ![](docs/images/ui-step3.jpg) |
| **测量定位** | **分步修复** |
| ![](docs/images/ui-locate.jpg) | ![](docs/images/ui-fix.jpg) |

### 命令行

```bash
# 上手指引：这个工程该怎么查、怎么测（命令可直接照抄）
matecheck guide path/to/board path/to/base

# 自检：工程能还原出什么
matecheck doctor path/to/board

# 导出连接器接口规格书
matecheck spec path/to/board --connector J1 --out spec.md

# 两块板对接检查（两个工程）
matecheck mate path/to/main path/to/base --connector J1 --out mate.md

# 同一工程内的两块板
matecheck mate path/to/project --boards "主板,底板" --connector J1 --out mate.md

# 在位测量表（每针期望值 + 先测哪几针）
matecheck measure path/to/main path/to/base --connector J1 --out measure.md

# 故障分区：先给测点，再拿读数换结论
matecheck locate path/to/main path/to/base --connector J1
matecheck locate path/to/main path/to/base --connector J1 --values readings.csv --out locate.md
matecheck locate path/to/main path/to/base --connector J1 --values readings.csv --html locate.html --open

# 一问一答：工具问一项，人测一项
matecheck locate path/to/main path/to/base --connector J1 --ask

# 分步修复：给修复流程；加 --ask 就一边问读数一边带你修
matecheck fix path/to/main path/to/base --connector J1 --values readings.csv -o fix.md
matecheck fix path/to/main path/to/base --connector J1 --values readings.csv --html fix.html
matecheck fix path/to/main path/to/base --connector J1 --ask

# 模型解释（只解释引擎结论，禁止自算数字）
matecheck explain path/to/main path/to/base -v deepseek --case bad_power -o records

# 多厂商矩阵（同一组样例）
matecheck matrix path/to/main path/to/base --vendors deepseek,zhipu -o records

# 三条样例 × 全部厂商（通过 / 单故障 / 多故障）
python tools/model_matrix.py

# 一条命令生成演示材料（spec / mate / 测点表 / 分区 / 修复，全 HTML）
python tools/demo.py

# 实板测点包：可打印测点表 + 空白读数 CSV + 安全步骤
python tools/bench.py fixtures/bench_main fixtures/bench_base -c J1 -o bench_out

# MCP 服务（stdio）
matecheck mcp
```

`locate` / `fix` 加 `--html` 会额外生成**单文件 HTML**：不联网、无 CDN、可直接打印；加 `--open` 自动用浏览器打开。
`python tools/demo.py` 生成的 `demo/index.html` 是 6 份材料的入口（仓库里已带一份）。

`mate` 默认输出**排查指引**：结论 → 第一步做什么（含"先断电"）→ 按顺序处理（每条带现状/后果/怎么改/怎么验）→ 处理完之后。
要看原始冲突表加 `--table`。`measure` 会先给"建议先测哪几针"（只列电源与地），`spec` 会说明网络与引脚名谁优先。

`locate` 的读数文件是 CSV，`pins` 写 `1` 或 `3+4`：

```csv
pins,condition,kind,value
1,both,V,0.4
2,both,V,0
1+2,left,R,15000
1+2,right,R,0.2
```

- `condition`：`both` 两块板接上 / `left` 只接主板 / `right` 只接对板（量电阻时一律断电）
- `kind`：`V` 电压 / `R` 电阻 / `I` 总电流
- 缺哪项，工具就让你补哪项，不会硬下结论

仓库里有现成示例（底板 5V 对地短路）：

```bash
matecheck locate fixtures/good_main fixtures/good_base -c J1 --values fixtures/readings-short.csv
```

输出：

```
## 结论：定位到 1 处故障（good_base）
1. **good_base** · 第 1 针（+5V） · 对地短路（确定）

## 依据
- 接上时 0.4 V（期望 5 V）；断电只接 good_base，该针对地 0.2 Ω（good_main 侧 15000 Ω）
```

MCP 暴露七个只读工具：`matecheck_doctor` / `matecheck_spec` / `matecheck_mate` / `matecheck_measure` / `matecheck_locate` / `matecheck_fix` / `matecheck_guide`，与 CLI 共用同一套引擎。

退出码：`mate` 判"通过"返回 0，否则返回 1，可直接用于 CI 门禁。

## 真实工程验证

不是只在自家夹具上跑。仓库内含批量验证脚本，可从公开仓库抓取真实 `.eprj3` 工程并统计：

```bash
python tools/corpus.py list  --limit 150   # 枚举候选工程
python tools/corpus.py fetch --limit 150 --jobs 8
python tools/corpus.py run   --out docs/STABILITY.md
```

口径：只统计**带原理图页且有带位号元件**的工程；无页面、空夹具、非 folder 清单的工程跳过并单独计数。
结果与失败明细见 [`docs/STABILITY.md`](docs/STABILITY.md)，支持范围见 [`docs/LIMITS.md`](docs/LIMITS.md)。

最近一次全量结果（283 个公开工程）：

| 指标 | 数值 |
|---|---|
| 工程总数 | 283（无页面 18 / 空夹具 41 / 非 folder 清单 11） |
| 参与评估 | **213** |
| 解析成功 | **213（100%）** |
| 失败 | **0** |
| 识别出连接器的板卡 | 55 |
| 连接器引脚 | 760（已连导线 645，84.9%；其中有网名 545，71.7%） |
| 单工程耗时 | 中位 0.02s / p95 0.18s / 最慢 3.14s |

### 立创开源广场工程（云端真实工程）

通过公开历史接口下载并解密，见 [`docs/OSHWHUB.md`](docs/OSHWHUB.md)。

| 指标 | 数值 |
|---|---|
| 工程数 | **110** |
| 解析成功 | **110（100%）** |
| 文档块合计 | 23856 |
| 元件合计 | 40840 |
| 识别出连接器的工程 | 95 |
| 连接器引脚 | 5549（已连导线 5113，92.1%；有网名 2979，53.7%） |
| 不变量违反（I1/I2/I4/I5） | **0** |

候选分类抽样（最新 60 个）：标准版 2、旧版 10、无历史 2、可用 46（**76.7% 可下载**）。
详见 [`docs/COVERAGE.md`](docs/COVERAGE.md)。

单项最大值：泰山派 1F 核心板 **260 针金手指，260/260 全部解析出网络**。

按最初设计的功能验收（[`docs/ACCEPTANCE.md`](docs/ACCEPTANCE.md)，覆盖全部 389 个工程目录）：

| 功能 | 适用工程 | 通过 | 失败 |
|---|---:|---:|---:|
| `doctor` 自检 | 381 | **381** | 0 |
| P0 `spec` 接口规格书 | 381 | **381** | 0 |
| P1 `mate` 对接检查 | 179 | **179** | 0 |
| P2 `measure` 在位测量表 | 179 | **179** | 0 |
| P3 `guide` 上手指引 | 381 | **381** | 0 |
| P2 `locate` 故障分区（按设计读数不误报） | 179 | **179** | 0 |
| P3 `fix` 分步修复（按真实短路读数生成流程） | 88 | **88** | 0 |

`mate` / `measure` 只统计**真的有 ≥2 针网名**的连接器（179 个），空连接器不算"通过"。
其余工程的实际情况见 [`docs/LIMITS.md`](docs/LIMITS.md) 的覆盖现状表。

校验的是输出自洽（节数/行数与针数一致、自对拍必须通过），不是"没报错"。

带连接器的工程单独验证（`docs/EVIDENCE.md`）：
| 指标 | 数值 |
|---|---|
| 带连接器的真实工程 | 56 |
| 能导出接口规格书 | **56（100%）** |
| 能做对接检查（≥2 针有网名） | 50 |
| 干净对接判定为「通过」 | 50 |
| 按真实针表注入一针错位 | 46 |
| **注入后被检出** | **46（100%）** |

规则级验证（`docs/RULES.md`，76 个真实工程、1426 针）：

| 指标 | 数值 |
|---|---|
| 真实针表自对拍（无错） | **76/76 判「通过」** |
| 单处注入（逐规则） | **284 次全部检出** |
| 多处叠加（2–3 处不同规则） | **57/57 全部检出** |
| 六类规则覆盖 | 电源冲突 33、电源对地 42、电源对信号 74、方向 31、差分极性 30、悬空 74 |

单个工程的解析耗时：引脚→网络匹配使用网格索引（1.0 分桶、3×3 邻格），
4 层参考设计（2432 个导线端点、2432 次查询）实测 **136.2 ms → 2.9 ms**。

### 盲测：只给读数，不许看答案

随机挑真实工程、随机注入故障，用**独立的物理模型**造一套万用表读数（电压跌落、对地电阻、单侧上电、断地），
只把读数交给工具，再对照注入的答案打分。工具看不到答案。

```bash
python tools/blind.py --trials=60 --seed=1                      # 单故障
python tools/blind.py --trials=20 --seed=2 --faults=2 --suffix=double   # 每题两处
python tools/blind.py --trials=6 --seed=11 --kind=NO_OUTPUT --suffix=nooutput
```

| 轮次 | 题数 | 全部答对 | 多报 |
|---|---:|---:|---:|
| 单故障 | 60 | **60/60** | **0** |
| 每题 2 处 | 20 | **20/20** | **0** |
| 每题 3 处 | 20 | **20/20** | **0** |
| 每题 4 处 | 15 | **15/15** | **0** |
| 每题 5 处 | 5 | **5/5** | **0** |
| 每题 6 处 | 3 | **3/3** | **0** |
| 每题 8 处 | 2 | **2/2** | **0** |
| 只出「无输出」 | 5 | **5/5** | **0** |

5 处以上只在网络多的连接器上出题（260 针金手指、100 针 FPC）；小连接器凑不出 5 个互不重叠的网络。
8 处的那两题，工具一次报出 8 条故障，没有多报。

修复流程里，真正坏的器件落在候选清单内的比例（候选上限 8 个）：单故障 8/11、双故障 6/6、无输出 5/5。

明细与每题的注入/结论见 [`docs/BLIND.md`](docs/BLIND.md)、[`docs/BLIND-double.md`](docs/BLIND-double.md)、
以及 `docs/BLIND-multi3.md` ～ `docs/BLIND-multi8.md`。
这是引擎级盲测：验证"给对读数能不能推对"，不替代实物验证。

## 验收表

| # | 能力 | 命令 | 预期 | 状态 |
|---|---|---|---|---|
| 1 | 工程自检 | `matecheck doctor fixtures/good_main` | 打印文档块、位号、网络、连接器数 | ✅ |
| 2 | 接口规格书 | `matecheck spec fixtures/good_main` | J1 四针，网络与引脚名齐备 | ✅ |
| 2b | 真实工程 | `matecheck spec <第三方工程>` | 10 个连接器、多数全解析，见 `docs/VALIDATION.md` | ✅ |
| 3 | 对接通过 | `matecheck mate fixtures/good_main fixtures/good_base` | 判定「通过」 | ✅ |
| 4 | 电源错位 | `matecheck mate fixtures/bad_power_main fixtures/bad_power_base` | 判 `POWER_CONFLICT`，指出针 1 为 5V↔3.3V | ✅ |
| 5 | 电源对地 | 见 `tests/test_mate.py::test_power_to_ground_blocks` | 判 `POWER_TO_GROUND` | ✅ |
| 6 | 方向未交叉 | 见 `tests/test_mate.py::test_same_direction_blocks` | 判 `DIRECTION` | ✅ |
| 7 | 单边悬空 | 见 `tests/test_mate.py::test_open_pin_warns` | 判 `OPEN_PIN`，针号正确 | ✅ |
| 8 | 针数不符 | 见 `tests/test_mate.py::test_pin_count_mismatch` | 判 `PIN_COUNT`，不静默对齐 | ✅ |
| 9 | 离线可跑 | `pytest -q` | 全绿，不需要客户端、不需要联网 | ✅ |
| 10 | 在位测量表 | `matecheck measure <主板> <对板> -c J1` | 每针期望值 + 测量方法 + 先测哪几针 | ✅ |
| 11 | 多模型 | `python tools/model_matrix.py` | 3 个样例（通过/单故障/多故障）× 10 家，记录在 `records/<样例>/`，汇总在 `docs/MODEL-MATRIX.md` | ✅ 30/30 通过 |
| 12 | 单处错误模拟 | `python tools/rule_matrix.py` | 六类规则逐条注入，全部检出（284/284），见 `docs/RULES.md` | ✅ |
| 13 | **多处错误模拟** | 同上 | 同一接口叠加 2–3 处不同规则的错位，57/57 全部检出 | ✅ |
| 14 | 无错不误报 | 同上 | 76 个真实工程的真实针表自对拍，76/76 判「通过」 | ✅ |
| 15 | 指导人怎么做 | `matecheck guide <主板> <对板>` | 按步骤给命令 + 看什么 + 怎么算过 | ✅ |
| 16 | 每条结论带改法 | `tests/test_mate.py::test_every_finding_has_actionable_suggestion` | 现状/后果/怎么改/怎么验 四项齐全 | ✅ |
| 17 | **故障分区：单处** | `matecheck locate <主板> <对板> -c J1 --values readings.csv` | 给出哪块板 + 哪一针 + 故障类型 + 读数依据 | ✅ |
| 18 | **故障分区：多处** | 同上 | 两块板各有故障时，分别列出并计数（`tests/test_locate.py::test_two_faults_on_two_boards_are_counted`） | ✅ |
| 19 | 证据不足不硬判 | 只给一针电压 | 结论为"需要补测"，并列出下一轮测点 | ✅ |
| 20 | 设计层与实物层分开 | 设计冲突的板对 + 读数 | 先报设计问题，不让人去测 | ✅ |
| 21 | **分步修复** | `matecheck fix <主板> <对板> -c J1 --values readings.csv` | 每处故障给出有序步骤、判据、复验标准 | ✅ |
| 22 | **修复引导** | 同上加 `--ask` | 每步收一个读数，通过进下一步，复验通过才算修好 | ✅ |
| 23 | 修不好不硬指 | 候选器件都拆过仍短路 | 明说"短路在板内/连接器"，给割线分段/换板建议（`tests/test_fix.py`） | ✅ |

## 现有限制

- **支持同一接口上多处独立故障**（盲测覆盖 2/3/4/5/6/8 处，全部全对）；不做**因果/级联分析**，比如"某针短路导致另一针电压异常"这类连带效应不推演
- 多处故障要求**网络互不重叠**；同一根网络上的两个独立缺陷会按一处根因处理
- 只覆盖**电源/地/方向/差分/悬空/针数**六类，不做信号完整性
- `locate` 能分区的是**电源/地/短路/连锡/无输出**；信号针的断路要靠固件或示波器，工具只给测量方案
- `fix` 给的是**按网络清单生成的排查顺序**，不是原理图级维修手册；具体引脚定义以器件手册为准
- 网名为空的内部网络无法参与比对，会明确标为"未命名"，**不默认通过**
- 旋转过的对称器件（电阻电容）引脚编号方向无法从数据区分，标记为待确认
- **不做供电路径分析**：`locate` 用"断开重测"的实测证据分区，不推断电流走哪条路
- **不定位到元件**

## 开发

```bash
pytest -q
```

若本机全局装了 `pytest-textual-snapshot` 等插件导致导入失败：

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q
```

### 目录

```
matecheck/
  esch2.py     .esch2 追加日志回放（空体=删除、DOCHEAD 分块、后写覆盖）
  project.py   .eprj3 目录工程（清单 / 原理图页 / PCB）
  analyze.py   元件还原、器件名解析、连接器识别
  pins.py      符号引脚坐标变换 → 导线端点匹配 → 网络
  spec.py      接口规格书
  mate.py      对接检查规则
  fixture.py   最小工程生成器（测试夹具）
  cli.py       命令行
tests/         15 个单测
fixtures/      参考夹具
```
