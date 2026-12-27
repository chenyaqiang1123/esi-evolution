# 等字节基线再校准与双层不确定性（2026-12-27）

## 范围

这是零下载、零新推理的归档开发校准/诊断，**非 confirmatory**。脚本只解码仓库内证据；LongMemEval-S 口径是 80 个预选 ID、其中 76 个非弃权，不是“80 个非弃权”。420 个保留 ID 和 DC-Bench 293 个保留任务组均未打开；没有提出候选或决定 Paper 001 定位。

可复现派生证据为 [`continuity-recalibration-2026-12-27.json`](../../archive/evidence/continuity-recalibration-2026-12-27.json)。其中记录三个输入 ZIP 的 Base64 文件与解码 ZIP SHA-256、算法、固定种子 `20261227`、`B=2000` 和全部结果。读者/仪器诊断只保留最小必要摘要、源文件名与 SHA-256；全文不含完整对话或保留 ID。

重跑命令为 `python3 experiments/continuity/continuity_recalibration.py --output <output>`；派生 JSON 经 `cmp` 验证逐字节可复现，bundled Python 3.13.12 与 `/usr/bin/python3` 3.9.6 逐字节一致。CI 使用 3.12.10，但本机未实测该版本；浮点求和使用 `math.fsum`，不依赖解释器的内置求和实现。

## 等字节基线再校准

校验得到原归档 1,672 行、扩展归档 2,128 行；原归档计数为 recency/salience/coverage 各 456 行、full/reset 各 152 行，扩展归档另有 density 456 行。重叠 1,672 行排除 `encode_seconds` 与 `decode_rank_delivery_seconds` 后差异为 0。所有比较在相同 question_id、预算和 reader 内配对，以 question_id 为重采样单元；区间是双侧 95% percentile interval，绝非行级独立重采样。

下表是 density − baseline 的 TF-IDF 送达 gold-turn recall 百分点（点估计 `[区间]`）；BM25 与另外两项必报指标（stored turn recall、retrieved session recall）的完整 18 个比较单元均在派生 JSON 中。

| 预算 | vs recency | vs IDF salience | vs interleaved coverage |
|---:|---:|---:|---:|
| 8 KiB | -2.63 [-7.24, 1.97] | +1.32 [0.00, 3.95] | +1.32 [0.00, 3.95] |
| 32 KiB | -19.08 [-27.63, -10.53] | +3.55 [0.26, 7.50] | +2.24 [0.00, 5.40] |
| 128 KiB | -35.57 [-46.36, -24.12] | +25.59 [16.71, 34.34] | +20.72 [12.83, 29.28] |

既有文档的 TF-IDF recency 均值 3.95%、22.63%、71.69% 可由归档复算；density 是 1.32%、3.55%、36.12%，所以三个预算均低于 recency，与既有 density manifest 一致。128 KiB density 的 TF-IDF session recall 83.07% 与 turn recall 36.12% 的分离也一致；这再次说明 session/turn recall 不是任务效用。

每个 reader×预算×baseline 的 76 对在存储和独立送达上限内；派生 JSON 逐单元给出 `bytes` 与 `delivery_bytes` 实际最大值、超限行数（均 0）及整对合规布尔值。上限分别是 8/32/128 KiB 持久字节和固定 8 KiB 送达字节。

## 双层不确定性

DC-Bench ZIP 确认为 800 pairs、23 methods、364 task groups 和 73,600 scored rows。归档只有 `overall/domain/type/distance` 聚合计数，没有逐对或逐任务组行。因此任务组聚类 bootstrap **不可计算**；下列 Wilson 95% 区间未聚类，不能代替预注册的任务组聚类区间。要计算后者，至少需要每个 method×pair 的 task_group、L1 成对成功和 L2 成对成功行。

| method | L1/800 | L2/800 | 两层均正确/800（未聚类 Wilson 95%） |
|---|---:|---:|---:|
| acon | 431 | 185 | 143 [15.4%, 20.7%] |
| agent_s3 | 326 | 161 | 121 [12.8%, 17.8%] |
| bm25 | 87 | 46 | 31 [2.7%, 5.4%] |
| bm25_genq | 149 | 54 | 40 [3.7%, 6.7%] |
| dense | 124 | 46 | 28 [2.4%, 5.0%] |
| dense_genq | 163 | 50 | 36 [3.3%, 6.2%] |
| full | 608 | 334 | 287 [32.6%, 39.3%] |
| history_budget | 374 | 151 | 120 [12.7%, 17.6%] |
| history_budget_12k | 520 | 251 | 219 [24.4%, 30.6%] |
| history_budget_24k | 588 | 305 | 266 [30.1%, 36.6%] |
| history_budget_2k | 191 | 98 | 73 [7.3%, 11.3%] |
| ledger_events | 517 | 300 | 210 [23.3%, 29.4%] |
| magentic_dyn | 434 | 223 | 146 [15.7%, 21.1%] |
| mem0 | 164 | 46 | 34 [3.1%, 5.9%] |
| mem0_genq | 224 | 65 | 50 [4.8%, 8.1%] |
| memgpt | 451 | 194 | 147 [15.8%, 21.2%] |
| memgpt_genq | 460 | 211 | 159 [17.3%, 22.8%] |
| mindact | 48 | 9 | 3 [0.1%, 1.1%] |
| resum | 341 | 112 | 72 [7.2%, 11.2%] |
| resum_fixed | 490 | 221 | 164 [17.8%, 23.4%] |
| step | 207 | 33 | 21 [1.7%, 4.0%] |
| webarena | 9 | 9 | 1 [0.0%, 0.7%] |
| webvoyager | 230 | 78 | 56 [5.4%, 9.0%] |

作为描述性敏感性提示，跨方法×层内单元的成功率 min–max 为：domain 两层均正确 0–62%、L1 0–96%、L2 0–64%；type 为 0–41.5%、0–94%、0–43%；distance 为 0–52.20%、0–79.02%、0–65.85%。这不是新推断。

64 KiB 送达字节档案只匹配 `ledger_events` 与 `resum_fixed`，二者都是 800/800 pairs fitting；其余 21 方法均为 `unmatched`，不能推断合规。16 KiB 必须分开：ledger_events 仅 445/800，355/800 超限，故该比较作废；resum_fixed 是 800/800，但不能以可行子集挽救 16 KiB 假设。

读者/仪器诊断仍是否定或未决：Qwen2.5 blind 0/16、eligible=false；SmolLM 完成 38/48 且 oracle 理论上界 3/16；Qwen3 观察 14 次调用、9 个不可恢复，oracle 区间 [0,7]/16，未决；历史 replay 的 Qwen 为 threshold-impossible。QA 与 Generative CI 归档分别记录 oracle/词面差异以及 generative gate `9/31`、未通过。这些不能提供合格的双读者路径。

## 字节与墙钟

派生 JSON 的 `wall_clock_seconds` 按 policy/budget/reader 完整报告 `encode_seconds` 和 `decode_rank_delivery_seconds` 的均值与中位数；字节审计则独立记录实际最大持久/送达字节和超限行数。墙钟是归档中的单机单次观测，受机器和争用影响，不含 Python 工作内存或 index，不能换算为字节优势，也不是 joule、bit/J 或物理能效声明。

## 限制

- LongMemEval-S 指标是词法读者下的归档开发诊断，不是回答正确率、语义等价或跨读者优势。
- DC-Bench 缺逐任务组行，区间精度和预注册任务组聚类判据无法验证；未聚类 Wilson 区间不能补这个缺口。
- 只有两个方法有送达字节档案；其余方法不能称为等字节控制。
- 现有 Qwen、SmolLM、Qwen3 及 QA/Generative 仪器未建立至少两个合格读者族，故主假设不得测试。
- 依预注册停止条件，当前产出收窄为综述/资格负结果。只有独立批准下载固定修订的 191 MB 数据、提供更 capable 的本地读者和预声明墙钟预算后，才考虑全量 64 KiB 等字节重跑；否则停止候选编码与优势声明。
