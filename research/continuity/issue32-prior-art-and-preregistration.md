# Issue #32：先行研究矩阵与预注册

范围：本文只为 Issue #32 固定 prior art、声明边界与后续评价协议。它不重开已冻结的 reference experiments，不改写仓库现有结论，不声称 ESI 新定律或学术优先权，也不合并 ESI、CST、CIL 或其他仓库。文献的「已核」表示调研时核对过公开元数据与摘要或正文；「未核」表示只有仓库转述或未取得原始元数据，不能视为已经核实。实验数字均为仓库档案报告值，本文未独立复算，也不引入新数据、API、额度或模型推理。

## 先行研究矩阵

矩阵覆盖 6 个方向、20 项公开工作（18 项已核，2 项未核；另有 1 项仅全文未核）。多方向交叉项只计为一项工作。

| 方向 | 工作 / 年份 / 链接（核验状态） | 已确立什么 | 对 ESI 的贡献边界（不能声称） |
|---|---|---|---|
| Information bottleneck | Tishby, Pereira & Bialek, *The information bottleneck method*, 2000，[arXiv:physics/0004057](https://arxiv.org/abs/physics/0004057)（已核） | 将保留目标相关信息同时压缩源形式化为率失真约束优化 | 不能把任务相关压缩或按任务保留信息称为 ESI 新定律；字节预算只是工程实例 |
| Information bottleneck | Tishby & Zaslavsky, *Deep Learning and the Information Bottleneck Principle*, 2015，[arXiv:1503.02406](https://arxiv.org/abs/1503.02406)（已核） | 用层间互信息讨论深度网络的信息曲线、泛化与分层表示 | 不能声称分层表示是 ESI 发现，更不能由此推出 joule 优势 |
| Information bottleneck / successive refinement | Charvin, Catenacci Volpi & Polani, *Exact and Soft Successive Refinement of the Information Bottleneck*, 2023，[doi:10.3390/e25091355](https://doi.org/10.3390/e25091355)（元数据与摘要已核；全文未核） | 联结 IB 与逐次细化，讨论改变粒度时复用表示的条件与损失 | 不能声称多粒度增量更新或粒度切换的理论优先，也不能假设无损细化 |
| Successive refinement | Equitz & Cover, *Successive Refinement of Information*, 1991，[PDF](https://www-isl.stanford.edu/people/cover/papers/paper94.pdf)（已核） | 给出逐次细化的条件，并说明并非所有源都可细化 | 不能把多档预算下的渐进压缩称为 ESI 原创 |
| Resource-rational decision making | Lieder & Griffiths, *Resource-rational analysis*, 2020，[doi:10.1017/S0140525X1900061X](https://doi.org/10.1017/S0140525X1900061X)（已核） | 提出有限计算资源下分析认知机制与表示的资源理性范式 | 将资源预算写入协议是方法应用，不是新的最优化原理 |
| Resource-rational decision making | Bhui, Lai & Gershman, *Resource-rational decision making*, 2021，[doi:10.1016/j.cobeha.2021.02.015](https://doi.org/10.1016/j.cobeha.2021.02.015)（已核） | 以信息论资源约束解释若干决策行为 | 不能把任务效用与表示成本的权衡或预算内信息选择称为 ESI 新机制 |
| Resource-rational decision making | Ortega & Braun, *Thermodynamics as a theory of decision-making with information-processing costs*, 2013（见 Bhui 2021 参考文献；未核） | 将信息处理成本纳入热力学式决策优化 | 不能据此把 E–S–I 写成物理能量与信息效用的等价定律；仓库没有 joule 测量 |
| Semantic interoperability | Gruber, *A translation approach to portable ontology specifications*, 1993，[doi:10.1006/knac.1993.1008](https://doi.org/10.1006/knac.1993.1008)（已核） | 用共享本体词汇和翻译机制支持知识共享与复用 | 不能声称类型化字段或共享词汇支持跨读者复用是 ESI 发明 |
| Semantic interoperability | de Mello et al., *Semantic interoperability in health records standards: a systematic literature review*, 2022，[doi:10.1007/s12553-022-00639-w](https://doi.org/10.1007/s12553-022-00639-w)（已核） | 综述通过标准、本体和分类法保持跨组织交换含义的方法 | 不能声称 schema 自动保证含义不丢失；语义约定也不是单一编码器能解决的问题 |
| Semantic interoperability | IEC SMB/SG 12, *Semantic interoperability*, 2024，[IEC PDF](https://www.iec.ch/system/files/2024-07/semantic-interoperability-report.pdf)（已核） | 强调机器互操作需要形式化语义规范与领域标准 | 不能声称不同读者理解同一工件有通用自动解；这里只能评价固定解释器 |
| Data condensation | Wang, Zhu, Torralba & Efros, *Dataset Distillation*, 2018，[arXiv:1811.10959](https://arxiv.org/abs/1811.10959)（已核） | 用少量合成样本保留固定学习算法的训练效用 | 不能声称用小工件保留下游效用是 ESI 原创；其目标也不是跨读者状态传输 |
| Data condensation | Zhao, Mopuri & Bilen, *Dataset Condensation with Gradient Matching*, 2020/2021，[arXiv:2006.05929](https://arxiv.org/abs/2006.05929)（已核） | 以梯度匹配凝练数据，并展示对学习任务的用途 | 不能把任务目标驱动的压缩占为 ESI 贡献；架构敏感性也反对表示与读者完全解耦 |
| Data condensation / budgeted coverage | Lin & Bilmes, *A Class of Submodular Functions for Document Summarization*, 2011，[ACL P11-1052](https://aclanthology.org/P11-1052/)（已核） | 给出文档摘要的次模目标与贪心选择框架 | density/词法覆盖属于既有方法；不能声称新编码方法或全局最优保证 |
| Data condensation / budgeted coverage | Khuller, Moss & Naor, *The Budgeted Maximum Coverage Problem*, 1999，[doi:10.1016/S0020-0190(99)00031-9](https://doi.org/10.1016/S0020-0190(99)00031-9)（**未核**；由仓库引用） | 奠定预算最大覆盖的近似算法基础 | 不能声称带字节预算的选择是 ESI 新理论；现有压缩与前缀启发式也没有该保证 |
| Task-specific state equivalence | Shalizi & Crutchfield, *Computational Mechanics: Pattern and Prediction, Structure and Simplicity*, 2001，[arXiv:cond-mat/9907176](https://arxiv.org/abs/cond-mat/9907176)（已核） | 定义因果状态与最简预测表示 | 不能声称状态聚合或最小充分预测统计的优先权 |
| Task-specific state equivalence | Ferns, Panangaden & Precup, *Metrics for Finite Markov Decision Processes*, 2004，[PDF](https://www.normferns.com/assets/documents/uai04paper.pdf)（已核） | 定义 MDP bisimulation 状态相似度并联系最优价值函数 | 不能声称任务等价或价值保持的状态聚合为 ESI 新定理 |
| Task-specific state equivalence | Lehnert, Littman & Frank, *Reward-predictive representations generalize across tasks in reinforcement learning*, 2020，[doi:10.1371/journal.pcbi.1008317](https://doi.org/10.1371/journal.pcbi.1008317)（已核） | 用转移和回报等价构造可跨任务复用的紧凑表示 | 不能声称跨任务状态等价表示为原创，也不能把已知 MDP 结构的结果外推到自由文本 |
| Task-specific state equivalence | Wang et al., *Building Minimal and Reusable Causal State Abstractions for Reinforcement Learning*, 2024，[arXiv:2401.12497](https://arxiv.org/abs/2401.12497)（已核） | 学习最小、任务特定且与 bisimulation 等价的因果状态抽象 | 不能声称最小任务特定状态抽象由 ESI 首创 |
| Task-specific state equivalence | Chittepu et al., *Learning Compact State Abstractions for LLM Agents*, 2026，[arXiv:2611.31800](https://arxiv.org/abs/2611.31800)（已核） | 以固定智能体的任务成功定义状态充分性，并用确定性程序压缩历史 | 不能声称以任务表现而非逐字等价定义紧凑状态是 ESI 首创；差异只能在等字节、多固定读者、联合成功和外部分布变化的合取边界 |

## 对 ESI 的含义

以下均是现有 continuity 文档的档案结论，不是本文的新分析。

- **已经关闭或已有负结果。** LongMemEval-S 的弱抽取与生成读者未过 oracle 校准，不能再用于候选选择；其存储校准还表明 session/turn 检索召回不能替代回答或任务效用。DC-Bench 的 L1 恢复与 L2 决策大量背离，因此只报检索、恢复或词面 F1 的主张已经失效。固定 DC-Bench 双读者资格门未通过，不能宣称跨读者收益。16 KiB 的已发布 DC-Ledger 比较也已被字节审计否决（355/800 对至少一臂超限；64 KiB 时两臂均可容纳 800/800）。
- **跨读者与漂移边界。** MemDelta 显示跨模型平均会掩盖联合失败，必须逐读者报告并报告同一查询在所有读者同时成功。XLand 漂移可被探针观察，但目标可行性门未过，不能用于记忆优劣或剂量—响应结论。EXP-001–013 是共享数学主题的解析/合成参考研究，不是独立经验确证；冻结实验不重开。
- **唯一仍站得住的差异化问题。** 对外部给定、已冻结的记录和独立标注查询，在持久与送达字节、固定且合格的至少两个解释器家族、以及预注册分布变化同时受约束时，类型化、多粒度、不可执行的语义表示是否比等字节强常规控制保留更高的逐读者配对任务效用和跨读者联合成功？这是评价协议的合取边界，不是新颖性或正效果声明。

当前设计最易被审稿人质疑的三点是：

1. **先行研究碰撞。** 类型化多粒度表示可被解释为 IB、逐次细化、语义互操作、预算覆盖和状态抽象的组合；必须用矩阵逐项限制 claim。
2. **评价仪器和读者资格不足。** 现有弱读者 oracle 失败，双读者门未成立，公开 holdout 也不是盲测或零污染测试；验证器自洽不能替代推理真实性。
3. **资源与基线不匹配。** 持久字节、送达字节、token、调用和墙钟不能互换，现有 16 KiB 比较不成立；所有强控制必须在同一上限内重跑后才可谈优势。

## 预注册

### 主假设与三种结果

唯一主假设 H1：在下述冻结语料、标签、固定合格读者与 **64 KiB 每臂持久序列化 UTF-8 主上限**下，冻结的类型化候选相对同上限内表现最强的常规控制，在每个合格读者族的 L2 配对任务成功率均提升至少 5 个百分点，且按任务组配对 bootstrap 的提升区间下界均大于 0；同时报告同一查询在所有读者均成功的比例，不以该附加指标替代主判据。

查看候选结果前固定三种互斥报告结论：

1. **类型化候选更好：** H1 的全部条件成立。
2. **最强常规控制更好：** 至少一个合格读者族中，最强匹配控制相对候选提升至少 5 个百分点，且对应配对 bootstrap 区间下界大于 0；逐读者和联合结果仍完整归档。
3. **无结论：** 以上两者均不成立，或资格、数据完整性、资源匹配、区间精度等门槛未满足。无结论不得改写成趋势性支持。

### 固定语料、标签与冻结纪律

- 主评价复用已锁定的 DC-Bench 800 对及其既有标签、修订与哈希分组：16 个开发任务组只用于设计和冻结，293 个保留任务组只在候选、控制、读者、评分器、上限和分析代码全部冻结并记录 SHA-256 后打开。不得按结果重分组、删题或换标签。
- LongMemEval-S 已选开发 ID 只可用于已有校准；其 420 个保留 ID 在候选冻结前不得打开。若以后作为外部评价，须另行预注册，不与本主检验合并或替换 DC-Bench 分母。
- 所有公开记录的 holdout 仅是划分纪律，不称为盲测、无污染测试或独立新数据。候选冻结前不得查看任何保留集结果、日志或聚合；意外泄露须记录并将受影响分析降为探索性。
- 候选是类型化、多粒度、不可执行的持久工件；强常规控制预先包括可用的逐字检索、recency、密度/次模覆盖、ReSum-fixed、DC-Ledger 与稠密检索。主控制是在相同资源口径内、开发组上预先选定的最强者，不在保留集上挑选赢家。

### 资源口径与主上限

- 主上限固定为每臂 **64 KiB（65,536 bytes）持久序列化 UTF-8**，计入 schema、scope/version、provenance 和恢复所需元数据；每查询送达字节另设相同方法间一致的固定上限，并单独报告，不能从持久额度借用。
- **16 KiB（16,384 bytes）仅为预声明敏感性分析。** 只有在候选与全部比较控制均以同一预先固定的 16 KiB 规则重新运行且逐臂合规时才作比较；不得仅保留可行对子、事后截断既有工件或把 unmatched 结果写成等字节优势。该分析不改变 64 KiB 主结论。
- 分开记录 writer/read 调用数，输入、输出与缓存 token，编码、检索和评分墙钟，以及失败数。墙钟受机器与争用影响；token、字节和墙钟互不换算。没有能量传感器，因此不报告或推断 joule、bit/J 或物理能效。

### 主效应、不确定性与失败处理

- 主终点为每个固定合格读者族的 L2 成对任务成功；L1 恢复仅作诊断。另报逐读者成功、全读者联合成功、L1 对而 L2 错及预声明分层，不用跨读者平均代替逐读者结果。
- 以既有任务组为配对重采样单元，对候选减最强匹配控制的百分点差做 bootstrap；冻结随机种子与重复次数（2,000 次），报告点估计和双侧 95% percentile 区间。不得改用查询级独立重采样缩窄区间。
- 任何超出持久或送达上限的臂标记 `unmatched`，不得进入优势判断。调用失败、无效输出、超时和缺失输出一律按任务失败计入原冻结分母；不补跑到成功、不选择性换分母。基础输入、身份、标签、工件与结果均以 SHA-256 清单锁定。
- 固定读者必须先在开发组通过独立预声明的 oracle 资格门；资格测试不得接触候选或保留组。若不足两个读者族合格，主假设不测试，只发布资格负结果。

### 执行与停止

候选、全部控制、解释器版本、prompt/解析器、评分器、资源规则、bootstrap 代码和清单冻结后，才允许一次性打开保留组。三种结果均完整归档；不得因负结果更换主上限、读者、控制或终点。预声明 CPU/墙钟额度耗尽时停止，保留已观测结果并按上述失败规则或无结论规则报告，不启用付费 API 补齐。

## 停止条件

出现任一条件即停止候选编码或关闭相应假设，并保留否定/无结论文档：

1. 独立评审认定 Chittepu et al.、DC-Bench、MemDelta 与相关先行研究已覆盖上述合取问题：停止编码，将产出收窄为综述或否定报告。
2. 在预声明资源时限内无法得到至少两个通过 oracle 资格门的固定读者族：停止主检验，不调名单、不看保留组、不启用付费 API。
3. 候选或所有强常规控制无法在 64 KiB 主上限下以同一口径复现，或审计无法验证身份、标签、字节和分母：停止等字节优势声明并报告无结论。
4. 16 KiB 无法容纳预声明的决策关键字段或全部控制不能同上限运行：关闭 16 KiB 假设；不得用可行子集挽救它，但 64 KiB 主检验可按预注册继续。
5. 开发组显示最强常规控制在所有预声明分层均压过候选的可行编码，或开发组任务组 bootstrap 区间宽到无法支持预声明判据：停止继续调候选，关闭类型化持久状态优势假设。
6. 保留集在冻结前被查看、哈希划分被改动，或发生无法界定影响范围的标签/评分泄露：停止 confirmatory 表述；受影响结果只能作为探索性档案，需新的独立数据与另行批准的预注册才能重启。

本文只是 Issue #32 的文档门。后续任何执行均需独立批准，并继续遵守仓库“不重开冻结实验、不声称新定律、负结果同样归档”的边界。
