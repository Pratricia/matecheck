# 功能验收（按最初设计逐项）

对每个真实工程跑 `doctor / spec / mate / measure`，并校验输出自洽：

- **spec**：每个连接器一节，表格行数 = 该工程连接器针数之和
- **mate**：工程与自身对拍必须判「通过」，且无任何 finding
- **measure**：测量表行数 = 该连接器针数，每行都有期望值与测量方法

工程数：**389**

| 功能 | 适用工程 | 通过 | 失败 |
|---|---:|---:|---:|
| doctor | 381 | **381** | 0 |
| spec | 381 | **381** | 0 |
| mate | 207 | **207** | 0 |
| measure | 207 | **207** | 0 |

## 失败明细

| 工程 | 失败功能 | 说明 |
|---|---|---|
| `tc1-dangling-pin` |  | 解析: UnicodeDecodeError: 'utf-8' codec can't decode byte 0x9d in position 11: invalid start byte |
| `tc2-power-short` |  | 解析: UnicodeDecodeError: 'utf-8' codec can't decode byte 0x9d in position 11: invalid start byte |
| `tc3-bom-and-label` |  | 解析: UnicodeDecodeError: 'utf-8' codec can't decode byte 0x9d in position 11: invalid start byte |
| `case4-git-mode` |  | 解析: ValueError: Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |
| `basic` |  | 解析: ValueError: Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |
| `case1` |  | 解析: ValueError: Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |
| `case2` |  | 解析: ValueError: Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |
| `case3` |  | 解析: ValueError: Basic.eprj3 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: Extra data: line 1 column 39 (char 38) |