# 功能验收（按最初设计逐项）

对每个真实工程跑 `doctor / spec / mate / measure / guide / locate / fix`，并校验输出自洽：

- **spec**：每个连接器一节，表格行数 = 该工程连接器针数之和
- **mate**：工程与自身对拍必须判「通过」，且无任何 finding（只统计有 ≥2 针网名的连接器）
- **measure**：测量表行数 = 该连接器针数，每行都有期望值与测量方法
- **guide**：给出可照抄的命令与「怎么算过」；读不到连接器时明说，不给对接命令
- **locate**：喂一份「完全符合设计」的读数，必须判无异常（不误报）
- **fix**：给一个真实短路读数，必须产出有序修复步骤（每步带测量项）

工程总数：**389**（非 folder 清单跳过 8）
参与评估：**381**

| 功能 | 适用工程 | 通过 | 失败 |
|---|---:|---:|---:|
| doctor | 381 | **381** | 0 |
| spec | 381 | **381** | 0 |
| mate | 179 | **179** | 0 |
| measure | 179 | **179** | 0 |
| guide | 381 | **381** | 0 |
| locate | 179 | **179** | 0 |
| fix | 88 | **88** | 0 |

## 失败明细

无。

## 跳过的工程（非 folder 清单）

| 工程 | 原因 |
|---|---|
| `basic` | Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |
| `case1` | Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |
| `case2` | Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |
| `case3` | Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |
| `case4-git-mode` | Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |
| `tc1-dangling-pin` | case-fixed.eprj3 编码无法识别: 'gbk' codec can't decode byte 0x9e in position 18: illegal multibyte sequence |
| `tc2-power-short` | case-fixed.eprj3 编码无法识别: 'gbk' codec can't decode byte 0xfd in position 16: illegal multibyte sequence |
| `tc3-bom-and-label` | case-fixed.eprj3 编码无法识别: 'gbk' codec can't decode byte 0xa1 in position 14: illegal multibyte sequence |