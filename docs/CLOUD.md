# 立创开源广场工程批量验证

数据来源：公开工程的历史索引（见 `docs/OSHWHUB.md`），解密后按 `.esch2` 日志解析。

- 工程数：**68**
- 解析成功：**68**（100.0%）
- 失败：0
- 文档块合计：17003
- 元件合计：33193
- 识别出连接器的工程：60
- 连接器引脚：6835
- 已连到导线：**6292**（92.1%）
- 其中有网名：**3303**（48.3%）

## 可疑工程（待修）

| 工程 | 标记 | 元件 | 连接器 | 引脚 |
|---|---|---:|---:|---:|
| `flip_cover_phone_mr_rk3562_newer` | P3 疑似漏判 U3=fujitsu-f02d-flip-connect-change | 2097 | 44 | 676 |
| `project_adtbchcw` | P3 疑似漏判 L1=FXL0630-4R7-M | 104 | 4 | 18 |
| `project_cjhtauiq` | P3 疑似漏判 L1=SPH252012H680MT | 2695 | 222 | 930 |
| `project_cmlrrthc` | P3 疑似漏判 Q21=TPH1R403NL_1 | 320 | 7 | 68 |
| `project_cwhzlmyn` | P3 疑似漏判 U3=ANT-F-1-2.4G-1.6mmFR4-WCH | 196 | 22 | 180 |
| `project_dwgtwurz` | P2 无元件 | 0 | 0 | 0 |
| `project_ebmcznxd` | P3 疑似漏判 U19=XL-B2020RGBA-HF | 161 | 3 | 20 |
| `project_ebmdbmwy` | P3 疑似漏判 U12=FTC252010S2R2MBCA | 315 | 4 | 19 |
| `project_fczgfsko` | P3 疑似漏判 U17=HC-5557-4.2-2x2A | 1964 | 12 | 100 |
| `project_frcxxozi` | P3 疑似漏判 L1=FTC252010S4R7MBCA | 239 | 9 | 28 |
| `project_gfioqljv` | P3 疑似漏判 L7=PZ1005U121-1R0TF | 2631 | 17 | 332 |
| `project_gwlfoeko` | P3 疑似漏判 U17=FTC252010S1R5MBCA | 752 | 11 | 107 |
| `project_gzzvrwqn` | P3 疑似漏判 L6=UPZ1608E101-3R0TF | 4858 | 16 | 344 |
| `project_hfkibggr` | P2 无元件 | 0 | 0 | 0 |
| `project_kjuapohq` | P3 疑似漏判 L1=fact3225-510-2p-t | 187 | 3 | 14 |
| `project_ndbmsoip` | P3 疑似漏判 D2=PUSB3AB4Z | 838 | 7 | 157 |
| `project_nwqxhitp` | P3 疑似漏判 U4=HC-PZ254-11.5L-2x14PZ | 112 | 2 | 24 |
| `project_ojysfzxr` | P2 无元件 | 0 | 0 | 0 |
| `project_piufwkon` | P3 疑似漏判 U5=3719A-共阴-3位-15脚 | 284 | 6 | 30 |
| `project_rarhcffq` | P3 疑似漏判 U1=8.01A0.008200 | 378 | 18 | 205 |
| `project_tdidpuvw` | P3 疑似漏判 D4=USBLC6-2SC6_C7519 | 140 | 2 | 18 |
| `project_vhcqcjjy` | P3 疑似漏判 U14=LMD2718T271-OA5 | 266 | 4 | 60 |
| `project_wmiirhrl` | P2 无元件 | 0 | 0 | 0 |
| `project_xbtehjcx` | P3 疑似漏判 U3=DZ254S-11-07-50 | 72 | 1 | 10 |
| `project_xbtjveum` | P3 疑似漏判 D0-D3=LAIL-5P2.54-XH-ZC | 979 | 12 | 120 |
| `project_yswsumzb` | P2 无元件 | 0 | 0 | 0 |
| `project_yuzgzmsi` | P3 疑似漏判 L1=RSEQ32-120M | 788 | 4 | 56 |
| `project_zsnitqei` | P3 疑似漏判 U7=RFANT5220110A0T | 182 | 10 | 67 |
| `tai-shan-pai-1f-jin-shou-zhi-quan-gong-neng-di-ban` | P3 疑似漏判 L18=MPZ1608S101ATAH0 | 3086 | 50 | 340 |

## 明细

| 工程 | 文档块 | 元件 | 连接器 | 引脚 | 有网名 | 耗时(s) |
|---|---:|---:|---:|---:|---:|---:|
| `project_gzzvrwqn` | 754 | 4858 | 16 | 344 | 250 | 164.22 |
| `tai-shan-pai-1f-jin-shou-zhi-quan-gong-neng-di` | 1035 | 3086 | 50 | 340 | 250 | 75.47 |
| `project_cjhtauiq` | 777 | 2695 | 222 | 930 | 0 | 162.29 |
| `project_gfioqljv` | 468 | 2631 | 17 | 332 | 20 | 56.93 |
| `flip_cover_phone_mr_rk3562_newer` | 1967 | 2097 | 44 | 676 | 452 | 94.81 |
| `project_cgwwdszh` | 412 | 2019 | 147 | 657 | 230 | 87.33 |
| `project_fczgfsko` | 786 | 1964 | 12 | 100 | 42 | 79.59 |
| `project_bpnjkxhi` | 361 | 1764 | 23 | 134 | 56 | 31.97 |
| `wu-shua-dian-ji-kai-fa-ping-tai-v1-1` | 682 | 1329 | 54 | 344 | 285 | 15.39 |
| `project_xbtjveum` | 342 | 979 | 12 | 120 | 58 | 21.09 |
| `project_ndbmsoip` | 921 | 838 | 7 | 157 | 157 | 18.16 |
| `project_yuzgzmsi` | 196 | 788 | 4 | 56 | 34 | 41.87 |
| `project_gwlfoeko` | 327 | 752 | 11 | 107 | 37 | 17.36 |
| `tai-shan-pai-1f-jin-shou-zhi-he-xin-ban` | 264 | 717 | 1 | 260 | 260 | 34.35 |
| `project_qjdeovfd` | 791 | 456 | 6 | 74 | 35 | 247.81 |
| `project_vpmlitpb` | 234 | 396 | 23 | 68 | 63 | 9.42 |
| `project_rarhcffq` | 307 | 378 | 18 | 205 | 0 | 19.83 |
| `project_cmlrrthc` | 230 | 320 | 7 | 68 | 35 | 7.47 |
| `project_ebmdbmwy` | 261 | 315 | 4 | 19 | 12 | 7.69 |
| `usb-to-hid-touchscreen` | 189 | 302 | 22 | 220 | 178 | 7.92 |
| `project_piufwkon` | 117 | 284 | 6 | 30 | 3 | 4.34 |
| `project_vhcqcjjy` | 352 | 266 | 4 | 60 | 4 | 9.61 |
| `k08-xiao-zhi-_board_v2` | 248 | 250 | 13 | 104 | 61 | 7.17 |
| `project_asushlkw` | 86 | 240 | 19 | 63 | 0 | 4.78 |
| `project_frcxxozi` | 243 | 239 | 9 | 28 | 19 | 17.33 |
| `project_cwhzlmyn` | 113 | 196 | 22 | 180 | 116 | 24.61 |
| `project_kjuapohq` | 216 | 187 | 3 | 14 | 4 | 9.16 |
| `project_zsnitqei` | 253 | 182 | 10 | 67 | 8 | 8.76 |
| `project_yinidgxb` | 280 | 181 | 6 | 84 | 52 | 6.95 |
| `project_gktixpsv` | 101 | 173 | 3 | 8 | 0 | 20.33 |
| `project_ebmcznxd` | 242 | 161 | 3 | 20 | 9 | 20.03 |
| `project_wyiaurmb` | 90 | 158 | 5 | 35 | 0 | 2.79 |
| `project_tdidpuvw` | 126 | 140 | 2 | 18 | 14 | 3.15 |
| `hd-smart-motion-camera` | 73 | 124 | 6 | 148 | 102 | 4.11 |
| `project_nbrdteen` | 182 | 112 | 2 | 20 | 20 | 5.42 |
| `project_nwqxhitp` | 132 | 112 | 2 | 24 | 8 | 6.0 |
| `project_oemtvudl` | 58 | 108 | 8 | 62 | 41 | 3.46 |
| `project_adtbchcw` | 39 | 104 | 4 | 18 | 2 | 8.6 |
| `project_evpavxbn` | 103 | 93 | 2 | 24 | 0 | 2.41 |
| `project_fnnvunik` | 258 | 92 | 4 | 48 | 22 | 4.33 |
| `project_cplibxoc` | 99 | 84 | 4 | 17 | 14 | 3.31 |
| `project_dtaelspz` | 100 | 84 | 5 | 24 | 16 | 2.4 |
| `project_fhuxgzbc` | 61 | 84 | 10 | 44 | 34 | 1.98 |
| `k08-xiao-zhi-_board_v2_lcd2-0` | 238 | 79 | 5 | 50 | 38 | 3.08 |
| `project_kuozfnpx` | 120 | 77 | 1 | 3 | 2 | 3.07 |
| `project_ezuqhitc` | 61 | 72 | 4 | 50 | 44 | 2.86 |
| `project_xbtehjcx` | 248 | 72 | 1 | 10 | 10 | 7.96 |
| `project_nkxlwrgx` | 240 | 62 | 3 | 44 | 38 | 4.96 |
| `project_tagazvvm` | 151 | 58 | 5 | 32 | 28 | 3.48 |
| `project_uuorximp` | 71 | 57 | 7 | 79 | 40 | 1.58 |
| `project_pljwmxch` | 77 | 50 | 8 | 56 | 28 | 1.76 |
| `project_xzjfqtuy` | 37 | 50 | 5 | 52 | 14 | 3.69 |
| `project_srfofqpu` | 97 | 46 | 3 | 28 | 20 | 1.69 |
| `project_ndhnwlgi` | 181 | 38 | 0 | 0 | 0 | 2.56 |
| `foxbeartinyscreenboard_v1-2` | 42 | 37 | 8 | 8 | 0 | 2.8 |
| `jiang-xie-tong-kuan-ping-heng-xiao-che-di-ban` | 78 | 32 | 2 | 12 | 8 | 2.66 |
| `project_jqwlwobb` | 80 | 31 | 0 | 0 | 0 | 0.85 |
| `project_atbhyjcf` | 47 | 28 | 8 | 13 | 3 | 0.77 |
| `project_qkowzfrl` | 145 | 22 | 6 | 26 | 25 | 3.4 |
| `project_paadiyml` | 61 | 20 | 2 | 9 | 0 | 1.56 |
| `project_znvcmbzr` | 34 | 14 | 1 | 4 | 2 | 1.0 |
| `project_kpbinrbr` | 54 | 8 | 2 | 8 | 0 | 2.01 |
| `project_jfixxica` | 20 | 2 | 0 | 0 | 0 | 0.72 |
| `project_dwgtwurz` | 9 | 0 | 0 | 0 | 0 | 3.38 |
| `project_hfkibggr` | 9 | 0 | 0 | 0 | 0 | 2.8 |
| `project_ojysfzxr` | 17 | 0 | 0 | 0 | 0 | 1.27 |
| `project_wmiirhrl` | 1 | 0 | 0 | 0 | 0 | 4.09 |
| `project_yswsumzb` | 9 | 0 | 0 | 0 | 0 | 0.37 |