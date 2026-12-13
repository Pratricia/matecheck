# 多板工程：能力、搜索与结论

## 能力

同一 `.eprj3` 里可以有多块板（`profile.boards`）。工具按板拆分图纸，并支持板与板之间做对接检查：

```bash
# 列出工程里的板卡
matecheck doctor <工程>

# 同一工程内的两块板对接
matecheck mate <工程> --boards "主板,底板" -o mate.md
```

分板依据清单：`boards{uuid,title}` → `schematics{uuid,name,board}` → `sheets{schematic_uuid}`。
清单没有 `boards` 时退回单板处理，不影响原有用法。

## 搜索：公开工程里有多少"真正的多板"

对语料中的 283 个公开工程做全量扫描（`profile.boards` 或 `profile.pcbs` ≥2）：

| 项 | 数量 |
|---|---|
| 多板工程 | **18** |
| 其中两块板都含连接器（可直接做对接检查） | **0** |

18 个工程包括：RA6E2 开发板（2 板 / 4 PCB，三份拷贝）、`easyboard` 示例、`wish2board` 生成的 4 板工程、`eprj3diff` 的 DiffDemo、`boardcheck` 夹具、`DISPENSER-MTR-V1` 等。

**共同点：它们是"一块板 + 若干子模块/面板"，不是"主板 + 底板"这种需要对接的组合。** 两块板都有连接器的一个也没有。

另外按关键词（底板 / carrier / baseboard / 核心板）检索仓库，找到若干载板项目（如 `tianmengxing-expansion-board`、`astrx-m3-proplus-carrierboard`、`terralink-terminal`），但**这些仓库里没有 `.eprj3` 工程**（多为 Altium/KiCad 或只有文档），无法作为测试对象。

## 结论与处理

1. **功能已实现并有测试**：分板、按板取图纸、板对板对接检查（`tests/test_boards.py`）。
2. **公开数据里没有可用的真实"配对"**，所以 P1（对接检查）的真实性证据采用**半真实**方式：
   用真实工程的真实针表生成对板，注入一针错位，验证能否定位——见 `docs/EVIDENCE.md`（46/46 检出）。
3. 不把"多板"当成已用真实数据验证的能力。README 与本文档都如实标注。

## 如果有人提供真实配对工程

用法即：

```bash
matecheck mate 主板工程/ 底板工程/ -c J1
```

或在同一工程内：

```bash
matecheck mate 工程/ --boards "核心板,底板" -c J1
```
