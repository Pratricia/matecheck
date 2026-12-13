# 立创开源广场工程批量验证

数据来源：公开工程的历史索引（见 `docs/OSHWHUB.md`），解密后按 `.esch2` 日志解析。

- 工程数：**68**
- 解析成功：**68**（100.0%）
- 失败：0
- 文档块合计：17003
- 元件合计：33193
- 识别出连接器的工程：57
- 连接器引脚：6279
- 已连到导线：**5604**（89.2%）
- 其中有网名：**2954**（47.0%）

## 可疑工程（待修）

| 工程 | 标记 | 元件 | 连接器 | 引脚 |
|---|---|---:|---:|---:|
| `flip_cover_phone_mr_rk3562_newer` | P3 疑似漏判 U3=fujitsu-f02d-flip-connect-change | 2097 | 42 | 672 |
| `foxbeartinyscreenboard_v1-2` | P4 引脚未落地 | 37 | 8 | 8 |
| `project_adtbchcw` | P3 疑似漏判 L1=FXL0630-4R7-M | 104 | 4 | 18 |
| `project_atbhyjcf` | P4 引脚未落地 | 28 | 8 | 13 |
| `project_bpnjkxhi` | P3 疑似漏判 U7=WAFER-GH1.25-4PWB | 1764 | 0 | 0 |
| `project_cjhtauiq` | P3 疑似漏判 U16=XH2.54_4P_直插 | 2695 | 204 | 866 |
| `project_cmlrrthc` | P3 疑似漏判 Q21=TPH1R403NL_1 | 320 | 7 | 68 |
| `project_cwhzlmyn` | P3 疑似漏判 U3=ANT-F-1-2.4G-1.6mmFR4-WCH | 196 | 22 | 180 |
| `project_dwgtwurz` | P2 无元件 | 0 | 0 | 0 |
| `project_ebmcznxd` | P3 疑似漏判 U19=XL-B2020RGBA-HF | 161 | 3 | 20 |
| `project_ebmdbmwy` | P3 疑似漏判 U12=FTC252010S2R2MBCA, P4 引脚未落地 | 315 | 1 | 2 |
| `project_fczgfsko` | P3 疑似漏判 U17=HC-5557-4.2-2x2A | 1964 | 12 | 100 |
| `project_frcxxozi` | P3 疑似漏判 L1=FTC252010S4R7MBCA | 239 | 9 | 28 |
| `project_gfioqljv` | P3 疑似漏判 L7=PZ1005U121-1R0TF | 2631 | 17 | 332 |
| `project_gwlfoeko` | P3 疑似漏判 U17=FTC252010S1R5MBCA | 752 | 10 | 105 |
| `project_gzzvrwqn` | P3 疑似漏判 L6=UPZ1608E101-3R0TF | 4858 | 12 | 256 |
| `project_hfkibggr` | P2 无元件 | 0 | 0 | 0 |
| `project_kjuapohq` | P3 疑似漏判 L1=fact3225-510-2p-t | 187 | 3 | 14 |
| `project_ndbmsoip` | P3 疑似漏判 D2=PUSB3AB4Z | 838 | 5 | 145 |
| `project_nkxlwrgx` | P3 疑似漏判 U1=ZX-PZ2.54-1-15PZZ | 62 | 1 | 14 |
| `project_nwqxhitp` | P3 疑似漏判 U4=HC-PZ254-11.5L-2x14PZ | 112 | 2 | 24 |
| `project_ojysfzxr` | P2 无元件 | 0 | 0 | 0 |
| `project_piufwkon` | P3 疑似漏判 U5=3719A-共阴-3位-15脚 | 284 | 6 | 30 |
| `project_pljwmxch` | P3 疑似漏判 U4=WAFER-PH2.0-3PWB | 50 | 5 | 47 |
| `project_qkowzfrl` | P3 疑似漏判 U4=BX-XH2.54-5PWT | 22 | 5 | 19 |
| `project_rarhcffq` | P3 疑似漏判 U1=8.01A0.008200 | 378 | 18 | 205 |
| `project_tdidpuvw` | P3 疑似漏判 D4=USBLC6-2SC6_C7519 | 140 | 2 | 18 |
| `project_vhcqcjjy` | P3 疑似漏判 U14=LMD2718T271-OA5 | 266 | 4 | 60 |
| `project_wmiirhrl` | P2 无元件 | 0 | 0 | 0 |
| `project_xbtehjcx` | P3 疑似漏判 U3=DZ254S-11-07-50 | 72 | 1 | 10 |
| `project_xbtjveum` | P3 疑似漏判 D0-D3=LAIL-5P2.54-XH-ZC | 979 | 12 | 120 |
| `project_yswsumzb` | P2 无元件 | 0 | 0 | 0 |
| `project_yuzgzmsi` | P3 疑似漏判 L1=RSEQ32-120M | 788 | 4 | 56 |
| `project_zsnitqei` | P3 疑似漏判 U7=RFANT5220110A0T | 182 | 10 | 67 |
| `tai-shan-pai-1f-jin-shou-zhi-quan-gong-neng-di-ban` | P3 疑似漏判 U15=WAFER-PH2.0-4PWB | 3086 | 46 | 312 |
| `wu-shua-dian-ji-kai-fa-ping-tai-v1-1` | P3 疑似漏判 U52=HX PZ2.54-3x2P ZZ | 1329 | 47 | 302 |

## 明细

| 工程 | 文档块 | 元件 | 连接器 | 引脚 | 有网名 | 耗时(s) |
|---|---:|---:|---:|---:|---:|---:|
| `project_gzzvrwqn` | 754 | 4858 | 12 | 256 | 220 | 986.62 |
| `tai-shan-pai-1f-jin-shou-zhi-quan-gong-neng-di` | 1035 | 3086 | 46 | 312 | 226 | 52.11 |
| `project_cjhtauiq` | 777 | 2695 | 204 | 866 | 0 | 125.17 |
| `project_gfioqljv` | 468 | 2631 | 17 | 332 | 20 | 270.44 |
| `flip_cover_phone_mr_rk3562_newer` | 1967 | 2097 | 42 | 672 | 450 | 96.68 |
| `project_cgwwdszh` | 412 | 2019 | 140 | 606 | 208 | 63.7 |
| `project_fczgfsko` | 786 | 1964 | 12 | 100 | 42 | 62.35 |
| `project_bpnjkxhi` | 361 | 1764 | 0 | 0 | 0 | 33.3 |
| `wu-shua-dian-ji-kai-fa-ping-tai-v1-1` | 682 | 1329 | 47 | 302 | 246 | 14.83 |
| `project_xbtjveum` | 342 | 979 | 12 | 120 | 40 | 19.79 |
| `project_ndbmsoip` | 921 | 838 | 5 | 145 | 145 | 21.25 |
| `project_yuzgzmsi` | 196 | 788 | 4 | 56 | 34 | 20.91 |
| `project_gwlfoeko` | 327 | 752 | 10 | 105 | 37 | 194.05 |
| `tai-shan-pai-1f-jin-shou-zhi-he-xin-ban` | 264 | 717 | 1 | 260 | 260 | 16.15 |
| `project_qjdeovfd` | 791 | 456 | 4 | 66 | 21 | 302.94 |
| `project_vpmlitpb` | 234 | 396 | 23 | 68 | 48 | 10.18 |
| `project_rarhcffq` | 307 | 378 | 18 | 205 | 0 | 18.62 |
| `project_cmlrrthc` | 230 | 320 | 7 | 68 | 13 | 6.24 |
| `project_ebmdbmwy` | 261 | 315 | 1 | 2 | 0 | 5.9 |
| `usb-to-hid-touchscreen` | 189 | 302 | 22 | 220 | 178 | 5.5 |
| `project_piufwkon` | 117 | 284 | 6 | 30 | 3 | 4.22 |
| `project_vhcqcjjy` | 352 | 266 | 4 | 60 | 4 | 9.73 |
| `k08-xiao-zhi-_board_v2` | 248 | 250 | 11 | 92 | 53 | 8.23 |
| `project_asushlkw` | 86 | 240 | 19 | 63 | 0 | 4.67 |
| `project_frcxxozi` | 243 | 239 | 9 | 28 | 19 | 61.51 |
| `project_cwhzlmyn` | 113 | 196 | 22 | 180 | 116 | 18.4 |
| `project_kjuapohq` | 216 | 187 | 3 | 14 | 4 | 10.07 |
| `project_zsnitqei` | 253 | 182 | 10 | 67 | 8 | 3.64 |
| `project_yinidgxb` | 280 | 181 | 6 | 84 | 52 | 7.12 |
| `project_gktixpsv` | 101 | 173 | 3 | 8 | 0 | 81.09 |
| `project_ebmcznxd` | 242 | 161 | 3 | 20 | 9 | 11.79 |
| `project_wyiaurmb` | 90 | 158 | 5 | 35 | 0 | 2.89 |
| `project_tdidpuvw` | 126 | 140 | 2 | 18 | 14 | 3.03 |
| `hd-smart-motion-camera` | 73 | 124 | 6 | 148 | 102 | 3.46 |
| `project_nbrdteen` | 182 | 112 | 2 | 20 | 20 | 6.04 |
| `project_nwqxhitp` | 132 | 112 | 2 | 24 | 8 | 5.93 |
| `project_oemtvudl` | 58 | 108 | 8 | 62 | 41 | 3.43 |
| `project_adtbchcw` | 39 | 104 | 4 | 18 | 2 | 5.27 |
| `project_evpavxbn` | 103 | 93 | 0 | 0 | 0 | 2.71 |
| `project_fnnvunik` | 258 | 92 | 3 | 42 | 19 | 3.71 |
| `project_cplibxoc` | 99 | 84 | 4 | 17 | 8 | 3.54 |
| `project_dtaelspz` | 100 | 84 | 5 | 24 | 16 | 2.32 |
| `project_fhuxgzbc` | 61 | 84 | 10 | 44 | 34 | 1.72 |
| `k08-xiao-zhi-_board_v2_lcd2-0` | 238 | 79 | 4 | 44 | 34 | 2.31 |
| `project_kuozfnpx` | 120 | 77 | 1 | 3 | 2 | 3.22 |
| `project_ezuqhitc` | 61 | 72 | 4 | 50 | 38 | 2.69 |
| `project_xbtehjcx` | 248 | 72 | 1 | 10 | 10 | 6.99 |
| `project_nkxlwrgx` | 240 | 62 | 1 | 14 | 8 | 6.24 |
| `project_tagazvvm` | 151 | 58 | 3 | 24 | 20 | 3.28 |
| `project_uuorximp` | 71 | 57 | 7 | 79 | 40 | 1.67 |
| `project_pljwmxch` | 77 | 50 | 5 | 47 | 26 | 1.57 |
| `project_xzjfqtuy` | 37 | 50 | 5 | 52 | 14 | 3.32 |
| `project_srfofqpu` | 97 | 46 | 3 | 28 | 20 | 1.77 |
| `project_ndhnwlgi` | 181 | 38 | 0 | 0 | 0 | 2.71 |
| `foxbeartinyscreenboard_v1-2` | 42 | 37 | 8 | 8 | 0 | 3.56 |
| `jiang-xie-tong-kuan-ping-heng-xiao-che-di-ban` | 78 | 32 | 2 | 12 | 8 | 3.04 |
| `project_jqwlwobb` | 80 | 31 | 0 | 0 | 0 | 0.79 |
| `project_atbhyjcf` | 47 | 28 | 8 | 13 | 0 | 0.85 |
| `project_qkowzfrl` | 145 | 22 | 5 | 19 | 14 | 3.22 |
| `project_paadiyml` | 61 | 20 | 2 | 9 | 0 | 1.59 |
| `project_znvcmbzr` | 34 | 14 | 0 | 0 | 0 | 0.41 |
| `project_kpbinrbr` | 54 | 8 | 2 | 8 | 0 | 2.14 |
| `project_jfixxica` | 20 | 2 | 0 | 0 | 0 | 0.71 |
| `project_dwgtwurz` | 9 | 0 | 0 | 0 | 0 | 2.15 |
| `project_hfkibggr` | 9 | 0 | 0 | 0 | 0 | 3.14 |
| `project_ojysfzxr` | 17 | 0 | 0 | 0 | 0 | 1.17 |
| `project_wmiirhrl` | 1 | 0 | 0 | 0 | 0 | 4.41 |
| `project_yswsumzb` | 9 | 0 | 0 | 0 | 0 | 0.35 |