# 真实工程验证记录

目的：证明解析器在**别人写的真实工程**上可用，而不只是在自家夹具上。

所有结果可用下面命令复现（不需要客户端、不需要联网）。

---

## 1. 官方 4 层参考设计

```bash
git clone --depth 1 https://github.com/easyeda/using-easyeda-cli-to-design-pcb-with-ai.git
python -m matecheck spec board/rev3-4layer
```

| 指标 | 值 |
|---|---|
| 文件 | `sch/Schematic1/P1.esch2`（7.4 MB） |
| 文档块 | 58（21 SYMBOL + 21 DEVICE + 14 FOOTPRINT + 1 SCH_PAGE + 1 BLOB） |
| 回放后存活元素 | 15870 |
| 元件（带位号） | 294 |
| 连接器 | 2 |
| 不同网络名 | 74 |

| 连接器 | 型号 | 解析 |
|---|---|---|
| J1 | TYPE-C 16PIN 2MD | 10/14 有网名，12/14 已连导线（SBU1/SBU2 未连接） |
| J2 | HX PZ2.54-1x4P | 4/4 |

## 2. 第三方真实工程：esp32_s3_central_control

```bash
git clone --depth 1 https://github.com/UnCrash-ORG/esp32_s3_central_control.git
python -m matecheck spec lceda
```

| 指标 | 值 |
|---|---|
| 原理图页 | 2（Main、Power） |
| 文档块 | 127 |
| 元件（带位号） | 80 |
| 连接器 | 10 |
| 不同网络名 | 50 |

| 连接器 | 型号 | 解析 |
|---|---|---|
| BAT1 | XT60PW-M | 4/4 |
| SER1–SER4 | PZ254V-11-03P | 各 3/3 |
| IMU1 | 2.54-1*8P 母排 | 6/8 |
| USB2 | TYPE-C 16PIN 2MD | 10/14 有网名，12/14 已连导线 |
| UART1 | PZ254V-11-03P | 3/3 |
| VBUS1 / VBUS2 | 2.54-1*1P | 各 1/1 |

## 3. 第三方真实工程：finger-control

```bash
git clone --depth 1 https://github.com/wyyyz1937365497/finger-control.git
python -m matecheck doctor esp32_hand
```

| 指标 | 值 |
|---|---|
| 原理图页 | 1 |
| 文档块 | 13 |
| 元件（带位号） | 8 |
| 连接器 | 0（该板无连接器） |
| 不同网络名 | 25 |

---

## 4. 半真实对接检查

左板是真实工程，右板**按该工程的真实针表生成**（因此不是两块真实板，但网络名与针位来自真实数据）。

左：`esp32_s3_central_control`，连接器 `UART1`（PZ254V-11-03P）

| 针 | 网络 | 分类 |
|---|---|---|
| 1 | DGND | 地 |
| 2 | RX | 输入 |
| 3 | TX | 输出 |

```bash
# 正确接法：交叉
python -m matecheck mate <工程> fixtures/real_uart_base_ok -c UART1
# → 判定：通过

# 错误接法：RX 对 RX、TX 对 TX
python -m matecheck mate <工程> fixtures/real_uart_base_bad -c UART1
# → 判定：不可直接对接
#   | 2 | DIRECTION | RX | MCU_RX | 同为输入，未交叉 |
#   | 3 | DIRECTION | TX | MCU_TX | 同为输出，未交叉 |
```

## 通过真实数据发现并修复的问题

| 问题 | 现象 | 处理 |
|---|---|---|
| 旋转方向写反 | `BAT1`（rot=90）0/4 针落地 | 标定后改为**逆时针**旋转，`BAT1` 恢复 4/4 |
| 无网名被当成"没连上" | `IMU1` 0/8 | 区分两个指标：`有网名` 与 `已连到导线`，分别显示 |
| 连接器误判 | MCU（描述含 "USB"）被当成连接器 | 判定只看 `Type` / `LCSC Part Name` / 器件名结构线索 |

## 已知差异（不掩盖）

- **未命名网络**：页面里大量导线没有 `NET` 属性（EDA 自动命名未写入文件）。这类引脚"已连导线但无网名"，报告中如实分开统计，不当作通过。
- `IMU1` 6/8：两个引脚确实没有引出导线。
- `USB2` 10/14 有网名：SBU1/SBU2 未连接，CC 等按实际接线。
- 旋转器件的**引脚编号方向**：几何位置已标定正确，但对称器件无法从数据区分 1/2 脚，遇到旋转过的连接器时报告会标注，不静默通过。
