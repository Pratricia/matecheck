# research.md — 嘉立创EDA AI 工具生态热身赛 · 选题调研

调研日期：2026-12-12
调研人：agent（供 D:\项目集\26 项目使用）

---

## 0. 结论先说

1. **「能想到的常规题目」已经被占满**。用 `eprj3` 检索 GitHub，得到 **59 个仓库**，其中 40+ 个是 2026-12-03 之后新建的参赛作品，题域高度重叠：语义 diff 7 个、工程体检 8 个、ECO 改版 8 个、许愿式生成 6 个、引脚契约 6 个、DFM 4 个。
2. **因此「选题新颖」不应理解为找一个没人想到的题，而是找一个「题域空着 + 判定可量化 + 一个人两周能打穿」的切片。**
3. **推荐切片：上电存活检查**。59 个仓库中**零个**覆盖（详见 §2）。
4. **但必须诚实**：「电源树分析」本身是**成熟品类**，市面已有工具（含 EasyEDA 生态内的 `easyeda-mcp-pro`）。差异化不在"算树"，而在**零录入的自动抽取 + 顺序/域依赖判定**。详见 §6。
4. **一个硬阻塞必须先解决**：本机嘉立创EDA专业版是 **3.2.91**，而 CLI 与 `.eprj3` 需要 **4.1.70+（推荐 4.1.118+）**，必须升级。

---

## 1. 赛事硬约束（已核实）

| 项 | 内容 | 来源 |
|---|---|---|
| 时间 | 报名立项与作品提交同一窗口：2026-12-03 ~ 2027-02-12 | 赛事页 |
| 起点 | 官方标题即写明「以嘉立创EDA CLI 与 .eprj3 工程文件为起点」 | 赛事页 |
| 赛道 | 工具生态（插件/CLI/SDK/MCP/CI/转换器）或 AI Agent（Agent/Skill/Workflow），**只能选一个** | 赛事页 |
| 交付 | 公开 GitHub 仓库 + **中文 README + 目标验收表** + **≥3 个可运行测试**（写明安装/运行/预期结果）+ 演示视频 | 赛事页 |
| 过程 | commit 必须真实连续，不允许截止日一次性上传；项目须赛期内新立项 | 赛事页 |
| 话题 | README 与视频简介须保留 `#嘉立创EDA AI生态热身赛` | 赛事页 |
| 兼容加分 | 用**同一版本 + 同一组测试样例**验证不同模型厂商，实测通过一家计一次，越多加分越多 | 赛事页 |
| 名额 | 优胜奖 20 名（Agent 14 / 工具 6）；铜奖 8（5/3）；前 60% 得里程碑奖 ¥150–300 | 赛事页 |
| 评审 | 四维度，且**逐项核验「立项目标 vs 实际交付」** | 赛事页 |

**推论**：前 60% 门槛不高（当前可比对象仅 59 个且多数 0★），**「说到做到 + 测试可跑 + 视频能复现」比「功能多」更值钱**。

---

## 2. 生态占用图（竞品密度）

数据来源：GitHub Search API `q=eprj3`（59 个）、`q="嘉立创EDA"`（473 个），按创建时间排列，读取于 2026-12-12。仓库均为公开可查。

| 题域 | 已有仓库（节选，括号为创建日） | 密度 | 判定 |
|---|---|---|---|
| 语义 diff / 版本审查 | `yakiooo/eda-diff-mcp`（32★, 12-04）、`klein4861/boarddiff`、`7vLLL/eprj3diff`、`bohemian343/eprj3-diff-review`、`pwdh2026/boardsentinel`、`YongHaiKui/boardgate` | 6–7 | **死** |
| 工程体检 / 静态检查 | `naixi000777/eprj3-doctor`、`682012/jlc-eprj3-doctor`、`fare13413/eprj3-doctor`、`1321machine/boardcheck`、`xicunw2027-del/lceda-review-agent`、`minrbook/boardproof-agent`(16★)、`huachen19867/lceda-hardware-contract`、`HEFLY-yu/…Verification-Tool` | 8+ | **死** |
| ECO / 受控改版 | `1demon5/refit`、`huicishengbodebianfu/eco-copilot`、`xu2007yj/easyeco`、`ricardivalme2-commits/erespin-agent`、`fxiosite/lceda-eprj-refactor`、`downsslowly/SpecGuard-EDA`、`aidileide/eprj3-eco-pilot`、`c123178/jlc-forge-agent` | 8+ | **死** |
| 许愿式端到端生成 | `dreamnotenough/wish2board`、`terry65536/wish2eda`、`Patrick-Arnold0712/HardwareGenerator`、`gjjjjjjjjy/easyboard`(34★)、`LeftSeineM/Jambu`、`FaZheng820169/wishcraft-eda` | 6 | **死**（且超单人能力） |
| 引脚契约 / 软硬对接 | `tangyu2005/pinpact`、`foxxo1001/PinContract`、`wdfdsyhb/pincontract`、`syh0531/lceda-pinmap-agent`、`baihanna926-ctrl/PinBridge-Agent` | 6 | **死** |
| DFM / 可制造性 | `caiminqian/geotruth`、`Z-zlt/dfm-guard`、`linxi27667/agent-eda-flow` | 4 | **死** |
| 布局 / 丝印 / 布线 | `lemonsana/layout-polish-agent`、`HoaXQuill/lceda-layout-skill`、`staystrongluo-eng/lceda-layout-skill`(38★)、`nengjiazhi-stack/jlc-pcb-layout-skill` | 5+ | **死** |
| 叠层 / 阻抗 / SI-PI | `Sun-beining/lceda-hw-agent`、`luozhengyou680-rgb/easyeda-impedance`、`SPIDER-zl/coppertwin`、`agent-eda-flow` | 4 | **死** |
| 板壳 / 机电协同 | `Edward-e-o/Shell2Eprj-JLCEDA-MCAD`、`humbertcleopatr-hash/mechpcb-studio`、`For-Zer/fr4-panel-agent` | 3 | **死** |
| 故障注入 / 调试训练 | `For-Zer/pcb-fault-gym`、`LeitingZ/board-debug-agent` | 2 | 死 |
| 制造文件反推工程 | `For-Zer/circuit-rea` | 1 | 死 |
| 艺术板 / 初学 | `snsididjdjsjsj/lceda-art2pcb` | 1 | 死 |
| 钢网 / 治具 | `XinOrigin/pogoforge`、`ShanQuea/easyeda-3d-stencil` | 2 | 死 |
| **电源树 / 上电时序 / 电源域** | **无** | **0** | **空** |
| 器件库治理（库健康度） | 无参赛仓库；官方扩展有「元件属性刷新」 | 0 | 半空 |
| 技术交底 / 设计说明书 | 无 | 0 | 空（但浅） |

> 注：`agent-eda-flow`（17 套叠层 SI/PI、EMC 门禁）与 `PhysPCB-Agent`（物理场感知）虽都自称"物理"，但一个是叠层/DRC、一个是铜皮几何修正，**均不涉及电源树拓扑与时序**。

---

## 3. 候选切片评分

评分 1–5，权重按"优胜奖 + 单人两周 + 无 PCB 经验"校准。

| 方案 | 独特性 | 可量化验证 | 演示力 | 单人可行性 | 弥补无经验 | 总分 |
|---|---|---|---|---|---|---|
| **P1 电源树/上电时序体检** | 5 | 5 | 5 | 4 | 5 | **24** |
| P2 器件库治理（库健康度+归一化） | 4 | 4 | 2 | 5 | 4 | 19 |
| P3 技术交底书生成（电源树/时钟树/接口清单） | 4 | 2 | 3 | 5 | 5 | 19 |
| （否决）语义 diff / ECO / DFM / 许愿式 | 1 | — | — | — | — | — |

### 为什么 P1 胜出

1. **零直接竞品**，且对上官方灵感项「电源设计 AI 助手」。
2. **判定是算术，不是口味**。反馈分压比反算输出电压、LDO 压差、电流预算求和——这三类检查**模型无法幻觉**，评委可以拿计算器复核。这正好绕开"无 PCB 经验"这个短板：工具的价值不依赖作者的布板审美。
3. **失败模式真实且痛**：3.3V IO 域早于 1.8V 核心域上电→闩锁/漏电；EN 分压取自未上电域→起不来；USB VBUS 与电池互灌；LDO 压差不足带不动。
4. **演示天然好看**：一张电源树 + 一条时序轴 + 三个"数字对不上"，视频 90 秒能讲完。
5. **兼容性加分最便宜**：核心引擎确定性，LLM 只做"解释与修复建议"，同一组样例换 provider 即可跑，天然适配"多厂商实测"计分。

### P1 的风险与对策

| 风险 | 对策 |
|---|---|
| 需要"器件知识"（哪个脚是 VIN/EN/FB、额定电流多少） | 先做 20 个常见稳压器型号的内置知识卡（AMS1117/MP1584/TPS5430/XL4015…），未知型号降级为"拓扑可判、参数待标注"，并显式标注置信度 |
| 无法从网表识别电源网络 | 三路证据合成：网络名（VCC/3V3/VBUS）、器件引脚名、器件类型知识卡；给出识别理由，允许人工覆盖 |
| `.eprj3` 解析不牢 | 双通道：① 直接解析 `.eprj3`（格式文档公开）② 走官方 CLI 导出网表。测试对两条通道都给 fixture |
| 被质疑"这算 AI 吗" | LLM 负责：把图翻译成人话、给出改法、解释后果、生成报告；且必须多厂商实测 |

---

## 4. 技术可行性核查

| 依赖 | 状态 |
|---|---|
| `.eprj3` 格式文档 | 公开：`easyeda/easyeda-eprj3-format`、`easyeda/easyeda-netlist-format`、`prodocs.lceda.cn/cn/format/`（SCH/PCB 文档层 + 图元层 + 示例层） |
| 网表格式 | 公开：`easyeda/easyeda-netlist-format` |
| 官方 CLI | `easyeda/easyeda-client-cli`（47★）+ `easyeda/easyeda-cli-skill`（53★，SKILL.md + 跨平台检测脚本） |
| 官方 eprj3 创建 | `easyeda/easyeda-eprj3-skill`（159★，可直接生成 fixture 工程） |
| 格式查看器 | `easyeda/easyeda-viewer`（可在网页内嵌预览，演示视频可直接用） |
| 本机环境 | lceda-pro **3.2.91**（`D:\…\lceda-pro\lceda-pro.exe`）→ **需升级到 4.1.118+** |
| 本机工具链 | git / node / python3.11 / uv 均可用；pnpm 缺失 |

---

## 5. 参考链接

- 赛事页：https://oshwhub.com/activities/ai-hardware-tool-ecosystem
- CLI Skill：https://github.com/easyeda/easyeda-cli-skill
- CLI 本体：https://github.com/easyeda/easyeda-client-cli
- eprj3 创建 Skill：https://github.com/easyeda/easyeda-eprj3-skill
- eprj3 格式说明：https://github.com/easyeda/easyeda-eprj3-format
- 网表格式：https://github.com/easyeda/easyeda-netlist-format
- 格式文档站：https://prodocs.lceda.cn/cn/format/index/
- 格式查看器：https://github.com/easyeda/easyeda-viewer
- 扩展广场（竞品对照）：https://jlc-ext.com
- 占用图原始查询：`https://api.github.com/search/repositories?q=eprj3&per_page=100&sort=created&order=desc`

---

## 6. 价值核验：这算不算"造轮子"

**结论：「电源树分析」是成熟品类，正面做=造轮子；但"零录入自动抽取 + 上电顺序判定"没人做。**

### 6.1 已有的成熟工具（必须承认）

| 工具 | 覆盖能力 | 输入方式 |
|---|---|---|
| `oaslananka/easyeda-mcp-pro`（297★） | 源/稳压器/轨/负载/保护/bulk 电容/dropout/热余量 | 文档自述：模型由 agent 从 CircuitIR / BOM / **用户自建** 提供，**不调用 EasyEDA 桥** |
| `drewsum/KiPI`（158★）、`kbralten/KiPIDA`（58★） | DC 压降、电流密度、多相 VRM、功率树块图 | 导入 `pdn.json` 或逐条手工添加 |
| `bin2ai/powertree` | 功率预算、min/typ/max、余量分析、PDF/Excel 报表 | 桌面 app 手工建树 |
| ST eDesignSuite PowerTree / Electronics Architect / geekychris | 选型、效率、结温、电池寿命 | 手工拖拽 |
| `anarthrous-eda/FYPA` | Altium/KiCad PDN 压降与去耦目标阻抗 | 直接读设计 |

**因此绝不能宣称"首创电源树分析"。**

### 6.2 空位在哪（三条可辩护的差异）

| 差异 | 依据 |
|---|---|
| **零录入**：从 `.eprj3` 直接还原拓扑 | 上表所有工具都需要人先建模型；`easyeda-mcp-pro` 明确说明其工具只接收"已构造好的模型" |
| **判顺序，不判功率**：EN 挂哪条轨、PGOOD 是否真串、IO 域是否先于核心域、双源是否互灌 | 现有工具的输出指标是效率/压降/结温/余量，**没有一家以"上电顺序可满足性"为判定对象** |
| **参数来自工程自身**：`Voltage Dropout`、`Output Voltage`、`Output Current`、`Topology`、`PSRR` 等属性直接存在于立创器件属性中 | 本机实测（见 §7），无需手写知识卡，也无需猜 |

---

## 7. 技术验证记录（2026-12-12 实测）

目的：确认不装/不升级客户端也能开发。

### 7.1 `.eprj3` 是什么

实测样本：`easyeda/using-easyeda-cli-to-design-pcb-with-ai` 的 4 层参考设计。

```
prompt-badge-4layer.eprj3        2 KB   ← 工程清单 JSON（format: "folder"）
sch/Schematic1/P1.esch2        7.4 MB   ← 原理图页，纯文本、逐行 JSON
pcb/*.epcb2                    ...      ← PCB 文档
```

`.eprj3` 不是压缩包，是**目录工程**：一个 JSON 清单 + 若干文本文档。清单里有 `profile.schematics/sheets/pcbs` 映射表。

### 7.2 `.esch2` 的行格式

每行一条图元，形如：

```
{"type":"ATTR","ticket":36,"id":"e26"}||{"key":"Pin Name","value":"GND","parentId":"e25",...}|
```

实测 51412 行、26 种类型，主要计数：
`ATTR=43140  LINE=4645  COMPONENT=1022  WIRE=756  PIN=141  PAD=133  PART=21`

### 7.3 关键发现：**引脚→网络是数据，不是几何**

- `ATTR key="NET"`（229 处）：`parentId` 指向引脚图元，`value` 即网络名（`GND` / `VBUS` / `CC1` / `USB_DM` …）
- `ATTR key="Global Net Name"`（43 处）：全局网络标签值（`+5V` / `GND` / `5V` …）
- `ATTR key="Pin Name"/"Pin Number"/"Pin Type"`（141 处）：引脚语义
- `ATTR key="Designator"`（326 处）：位号

→ **不需要解 WIRE 几何就能建网表**。原计划里最大的技术风险（几何连通推导）直接消失。

### 7.4 关键发现：器件参数已在工程里

属性键中出现且可直接用于算术的：
`Voltage Dropout`、`Output Voltage`、`Output Current`、`Current - Max`、`Topology`、`Frequency - Switching`、`Power Supply Rejection Ratio (PSRR)`、`Standby Current`、`Voltage - Supply`、`Tolerance`、`Power Dissipation`

→ 原计划"手写 20 个稳压器知识卡"降级为"兜底"，主路径改为**读工程自带参数 + 声明置信度**。

### 7.5 待验证（W1 任务）

- [ ] 一个含真实稳压器的工程里，能否稳定拿到 `Designator → Device → 引脚 → NET` 完整链
- [ ] 存在多个 sheet（P1/P2/P3）时跨页网络如何合并
- [ ] 自建库器件缺参数时的降级路径

### 7.6 复现命令

```powershell
git clone --depth 1 https://github.com/easyeda/easyeda-eprj3-format.git
git clone --depth 1 https://github.com/easyeda/using-easyeda-cli-to-design-pcb-with-ai.git
# 解析 P1.esch2，按 || 切分 head/body，统计 type、抽 ATTR key
```
