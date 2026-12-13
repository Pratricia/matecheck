# 立创开源广场工程批量验证

数据来源：公开工程的历史索引（见 `docs/OSHWHUB.md`），解密后按 `.esch2` 日志解析。

- 工程数：**13**
- 解析成功：**13**（100.0%）
- 失败：0
- 文档块合计：2995
- 元件合计：4719
- 识别出连接器的工程：10
- 连接器引脚：891
- 已连到导线：**850**（95.4%）
- 其中有网名：**652**（73.2%）

## 可疑工程（待修）

| 工程 | 标记 | 元件 | 连接器 | 引脚 |
|---|---|---:|---:|---:|
| `jiang-xie-tong-kuan-ping-heng-xiao-che-di-ban` | P5 坏行 23 | 32 | 2 | 12 |
| `k08-xiao-zhi-_board_v2` | P5 坏行 20 | 250 | 11 | 92 |
| `k08-xiao-zhi-_board_v2_lcd2-0` | P5 坏行 1 | 79 | 4 | 44 |
| `project_dtaelspz` | P5 坏行 8 | 84 | 5 | 24 |
| `project_dwgtwurz` | P2 无元件, P5 坏行 26 | 0 | 0 | 0 |
| `project_fnnvunik` | P5 坏行 1 | 92 | 3 | 42 |
| `project_kuozfnpx` | P3 疑似漏判连接器, P5 坏行 51 | 77 | 0 | 0 |
| `project_nkxlwrgx` | P5 坏行 85 | 62 | 1 | 14 |
| `project_tagazvvm` | P5 坏行 1 | 58 | 3 | 24 |
| `project_wmiirhrl` | P2 无元件 | 0 | 0 | 0 |
| `project_zsnitqei` | P5 坏行 157 | 182 | 10 | 67 |
| `tai-shan-pai-1f-jin-shou-zhi-he-xin-ban` | P5 坏行 9 | 717 | 1 | 260 |
| `tai-shan-pai-1f-jin-shou-zhi-quan-gong-neng-di-ban` | P5 坏行 28 | 3086 | 46 | 312 |

## 明细

| 工程 | 文档块 | 元件 | 连接器 | 引脚 | 有网名 | 耗时(s) |
|---|---:|---:|---:|---:|---:|---:|
| `tai-shan-pai-1f-jin-shou-zhi-quan-gong-neng-di` | 1035 | 3086 | 46 | 312 | 226 | 23.0 |
| `tai-shan-pai-1f-jin-shou-zhi-he-xin-ban` | 264 | 717 | 1 | 260 | 260 | 10.38 |
| `k08-xiao-zhi-_board_v2` | 248 | 250 | 11 | 92 | 53 | 1.1 |
| `project_zsnitqei` | 253 | 182 | 10 | 67 | 8 | 1.77 |
| `project_fnnvunik` | 258 | 92 | 3 | 42 | 19 | 0.67 |
| `project_dtaelspz` | 100 | 84 | 5 | 24 | 16 | 0.39 |
| `k08-xiao-zhi-_board_v2_lcd2-0` | 238 | 79 | 4 | 44 | 34 | 0.49 |
| `project_kuozfnpx` | 120 | 77 | 0 | 0 | 0 | 0.51 |
| `project_nkxlwrgx` | 240 | 62 | 1 | 14 | 8 | 0.93 |
| `project_tagazvvm` | 151 | 58 | 3 | 24 | 20 | 0.55 |
| `jiang-xie-tong-kuan-ping-heng-xiao-che-di-ban` | 78 | 32 | 2 | 12 | 8 | 0.38 |
| `project_dwgtwurz` | 9 | 0 | 0 | 0 | 0 | 0.2 |
| `project_wmiirhrl` | 1 | 0 | 0 | 0 | 0 | 0.47 |