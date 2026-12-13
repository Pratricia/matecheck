# 从立创开源广场直接下载工程

## 为什么需要

GitHub 上带 `.eprj3` 的公开工程有限，而且几乎没有「核心板 + 底板」的真实配对。
立创开源广场上有大量专业版工程，但网页没有提供"下载工程文件"的公开接口——
打开设计图只能进编辑器，编辑器菜单是 canvas，无法脚本化。

## 怎么做的

读公开的**工程历史索引**，拿到每个版本的加密数据块，本地解密：

```
GET https://pro.lceda.cn/api/v4/projects/{id}
GET https://pro.lceda.cn/api/v4/projects/{id}/branches?getStartNode=true&isNotPage=yes
GET https://pro.lceda.cn/api/v4/projects/branches/histories?path=&project=&branch=&history=&limit=100
GET <dataStrUrl>[-1..num]        # 加密块
```

每个块的解密方式（与官方客户端一致）：

- `key` / `iv` 为 hex 字符串
- 正文 = `AES-GCM(key, iv)` 解密 → `gzip` 解压 → UTF-8 文本
- 文本就是 `.esch2` / `.epcb2` 的追加日志，多段按时间顺序拼接

实现：`tools/oshwhub.py`（依赖 `cryptography`，仅下载用；主程序不依赖）。

**不需要登录**：上述接口都是公开数据。

## 用法

```bash
# 单个工程（URL / user/path / uuid 都行）
python tools/oshwhub.py get https://oshwhub.com/<user>/<project> corpus/oshwhub

# 批量：按关键词搜索专业版工程并下载
python tools/oshwhub.py batch "核心板 专业版" --limit 15 --out corpus/oshwhub

# 只列出候选
python tools/oshwhub.py find "底板"
```

下载结果写入 `corpus/oshwhub/<工程名>/`：一个最小 `.eprj3` 清单 +
`sch/Cloud/All.esch2`（全部文档合并在一个日志里）。`corpus/` 不进版本库。

## 实测结果（2026-12-13）

| 项 | 数值 |
|---|---|
| 下载的工程 | 13 |
| 可被本工具解析 | **13 / 13** |
| 文档块合计 | 2995 |
| 元件合计 | 4719 |
| 连接器合计 | 86 |
| 连接器引脚 | 891（有网名 652，73%） |

典型样本：

| 工程 | 文档块 | 元件 | 连接器 | 引脚 |
|---|---:|---:|---:|---:|
| 泰山派 1F 核心板 | 264 | 717 | 1 | **260（260/260 有网名）** |
| 泰山派 1F 全功能底板 | 1035 | 3086 | 46 | 312 |
| k08 小智 board v2 | 248 | 250 | 11 | 92 |

## 已知限制

- **标准版工程**没有 `.eprj3`，搜索时会按 `origin` 过滤掉（约一半）。
- 部分工程「没有分支」（新建但未提交历史），无法下载，跳过并记录原因。
- 下载的是**最新分支的完整历史回放**，不是作者本地工作区，可能不含未提交改动。
- 云日志里的 `DEVICE` 文档常常只有空壳（1 个元素），器件→符号的引用要靠
  **器件名匹配同名符号文档**兜底；已实现，但同名冲突时会退化。
- 泰山派那对「核心板 + 全功能底板」在**原理图层面无法对拍**：底板只画了 260 pin
  金手指的焊盘，没有对应的连接器符号。物理上是一对，数据上不是——这种不匹配
  正是本工具存在的理由，但用它本身当演示样本不合适。

## 合规

只下载**公开、开源**工程；不绕过任何登录或付费限制；不重新分发作者文件；
`corpus/oshwhub` 已在 `.gitignore` 中，仅用于本地统计。
