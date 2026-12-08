# 交付资产总索引

为避免每轮交付混在 outputs/preparation，已按轮次归档到 deliveries/。原始工作路径保留不变；归档为副本，Hash 以各轮 MANIFEST.json 为准。

- 总说明：deliveries/README.md
- 机器索引：deliveries/INDEX.json
- 最新/权威：deliveries/08_G4_Final_Fixes
- 当前状态：G4_PARTIAL_BLOCKED_ON_USER_ACTION

| 轮次 | 目录 | 主报告 |
|---|---|---|
| T0 | deliveries/00_T0_baseline | T0_BASELINE_AUDIT.md |
| T1 | deliveries/01_T1_scientific | T1_REVIEW_SINGLE_FILE.md |
| T2 | deliveries/02_T2_prep | T2_REVIEW_SINGLE_FILE.md |
| T2-C | deliveries/03_T2C_closeout | T2C_CLOSEOUT.md |
| T3 | deliveries/04_T3_toolchain | T3_REVIEW_SINGLE_FILE.md |
| Foundation | deliveries/05_Foundation | DS_FOUNDATION_CLOSEOUT_REVIEW.md |
| Advanced | deliveries/06_Advanced_Integration | DS_ADVANCED_INTEGRATION_REVIEW.md |
| G4 | deliveries/07_G4_Final | G4_FINAL_CLOSEOUT_REVIEW.md |
| G4-Fix | deliveries/08_G4_Final_Fixes | G4_FINAL_CLOSEOUT_REVIEW.md |

以后每轮：新建下一个编号目录，复制主报告/回执/复核包/实验 JSON/源码 zip/测试日志，生成该轮 MANIFEST.json，更新 INDEX.json 与 README 表格；不移动原始文件，不覆盖旧轮次。
