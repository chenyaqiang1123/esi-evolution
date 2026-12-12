# ESI v0.1 — 理论草案 / Theory draft

## 1. 范围与方法

借鉴热力学的物理约束、相对论的参考系与公设、麦克斯韦方程的耦合表达、香农的可测度信息、图灵机的状态转移、冯诺依曼的功能分解、图灵测试的行为操作化，以及 AI 五层产业架构的依赖分层。借鉴的是方法，不是证明 ESI 的权威依据。ESI 不宣称发现新的宇宙本体或普适自然定律。

四类陈述必须区分：**既有定律**、**操作性定义**、**待检验假说**、**规范性约束**。公式如未给出量纲和函数形式，只是概念表达。研究中的安全规定属于规范性约束，不是文明存在的自然必要条件。

## 2. 状态变量

| 符号 | 定义 | 可观测量举例 |
|---|---|---|
| E | 能量状态与在指定环境下可用的自由能 | J、W、功耗、物质资源另计 |
| S | 组成、边界及组织关系 | 带属性图、连接权重、转移规则 |
| I | 特定随机变量或编码状态的信息 | bit、互信息、预测损失 |
| Ω | 环境、边界条件和干预 | 输入分布、资源预算、实验规则 |
| t | 时间或离散演化步 | s 或 episode |

热力学熵记为 $S_{th}$，与结构 S 区分。不同层级的信息变量不可直接相加；能量和自由能也并非同一量。结构与信息可能共享物理实现，避免重复计量。系统边界应在实验前固定。

$$X_t=(E_t,S_t,I_t),\qquad X_{t+1}\sim P(\cdot\mid X_t,\Omega_t).$$

该式只有在状态充分时才可视为马尔可夫过程；否则应加入历史或潜在状态。未指定 P 前不具有预测能力。

## 3. 三项基础公理

- A1 物理实现：现实运行的信息系统有物理载体，满足已有物理规律。
- A2 关系依赖：功能取决于组件、组织关系、状态和环境，不只取决于组成元素的数量。
- A3 交互与保留：对于适应性累积研究，规定考察变异、反馈、选择与保留机制，而非把它们视为所有物理变化的必要条件。

## 4. 七项候选原理

| ID | 原理 | 形式化描述 | 科学地位与边界 |
|---|---|---|---|
| P1 | 自由能约束 | $\dot S_{th}=\dot S_{exchange}+\sigma$, $\sigma\ge0$ | 继承非平衡热力学熵平衡；不是新的热力学定律。主动维持需可用资源；静态存储不一定持续耗能。 |
| P2 | 结构与功能 | $S=(V,R,W)$; $F=\mathcal F(V,R,W,I,\Omega)$ | 建模命题；控制组件和预算后检验关系改变对功能的因果效应。 |
| P3 | 信息表征 | $Z=f_\theta(O)$; $I_{pred}=I(Z;Y)$ | 学习假说与成熟信息论结合。固定编码器且 Y→O→Z 构成马尔可夫链时，$I(Z;Y)\le I(O;Y)$。 |
| P4 | 选择累积 | $K_{t+1}=K_t+A_t-D_t$ | 对固定能力尺度的记账恒等式；正向长期净增是独立的可检验假说，不是必然规律。 |
| P5 | 功能自主 | $A=\mathcal A(M,L,G,C\mid\Omega)$ | 维护、学习、目标生成、反馈控制的操作性描述；不推断意识或自由意志。 |
| P6 | 组织效应 | $\Delta F=F_{team}-F_{baseline}$ | 同资源、同任务、同评价下测量协作增益；增益可能为负。 |
| P7 | 开放演化 | $(I_{t+1},S_{t+1},G_{t+1})=\Psi(I_t,S_t,G_t,\Omega_t)$ | 在固定安全约束内研究目标与功能的长期新颖性、可学习性；有限实验不能证明无限开放性。 |

P3 的预测增益必须使用独立测试数据。P4 的有效能力必须采用固定或锚定的任务集。P5 的目标生成不等于自发价值或内在欲望。P6 不假设所有功能可加。P7 不授权修改安全边界。

## 5. 智能与文明的候选定义

智能：在给定任务和环境中，使用内部表征进行学习、预测、决策的能力。自主性：在固定授权与边界下，减少对逐步外部指令的依赖并持续响应反馈的能力。

$$C=\mathcal C(A,O,K,V\mid E,S,I,\Omega).$$

A 自主行动，O 组织，K 知识连续性，V 演化。此前概念式 $C=A\otimes O\otimes K\otimes V$ 中的符号仅指功能耦合，并非张量积或量化乘法。本项目研究的是文明候选行为，而不是对意识、生命或道德地位的判定。

## 6. 动态闭环与分层

感知 $o_t=\mathcal O(\Omega_t)$，表征 $z_t=\mathcal R(o_t,I_t)$，授权域内目标 $g_t=\mathcal G(z_t,I_t)$，行动 $a_t=\pi(z_t,g_t)$，环境反馈 $\Omega_{t+1}=\mathcal T(\Omega_t,a_t)$，信息更新 $I_{t+1}=\mathcal L(I_t,o_t,a_t,o_{t+1})$。资源成本单独计量。

八层参考架构：能源与资源 → 物理载体 → 计算基础设施 → 认知模型 → 感知行动 → 功能自主主体 → 社会组织 → 文明。分层是功能依赖示意，非必经历史顺序。

候选相变：自组织、自维持、认知学习、自主闭环、累积演化。真实相变研究应明确控制参数、序参量、样本规模、有限尺寸效应，并比较平滑连续模型。不能凭能力曲线跳变证明相变。

## 7. 十个研究问题

1. 局部有序如何在总体熵增约束下形成？
2. 哪些结构关系对系统功能存在可测因果贡献？
3. 哪些表征提高样本外预测并降低资源成本？
4. 哪些组织闭环支持扰动后的持续功能？
5. 智能的哪些规律对物理载体不敏感？
6. 目标生成、目标反思与外部奖励之间如何区分？
7. 功能自主性、智能和意识是否可独立变化？
8. 多主体协作何时具有净增益？
9. 如何区分累积演化、重复搜索和外部升级？
10. 不同智能主体如何在可治理边界内长期共存？

## 8. 预注册假说及反证

H1：在指定任务中，结构干预相对保持结构的对照组能带来有意义的功能差异。零效应或反向效应否定具体方向预测。

H2：有反馈学习的系统相对冻结系统，在隐藏规则环境中的预测误差下降；若训练内提升无法迁移，拒绝泛化假说。

H3：在固定资源预算及模型版本下，允许传承的系统相对无传承对照，在主体更换后保留更多锚定任务能力；若增益来自更高算力、泄漏或外部升级，则不成立。

H4：在固定预算及任务集合上，多主体组织相对单主体或独立集成基线有净收益；否则不宣称组织涌现。

H5：在预注册的新颖性定义和独立验证下，系统在多个周期产生非重复有效成果；若只重复模板或利用测试泄漏，则不支持开放演化的有限时域证据。

H6：控制参数扫描若不能在多种样本规模下支持临界模型优于连续模型，则不主张文明相变。

应预注册效应大小、置信区间、排除条件和检验方法。一次结果不能推广至所有智能系统。负结果同样发布。

## 9. English overview

ESI is a proposed descriptive research framework, not an established unified law. Its three dimensions are energy, structure, and information, coupled through time and environment. Seven candidate principles cover free-energy constraints, structure-dependent function, representation, cumulative selection, bounded agency, organization, and open-ended evolution. Existing physics and information theory supply constraints; claims about cognition and civilization require separate evidence. The main proposed contribution is an operational bridge from these concepts to a reproducible artificial-civilization benchmark. No claim is made about consciousness, inevitability, or autonomous resource acquisition. See the benchmark protocol for measurements, controls and safeguards. Full English theory translation is a planned contribution.

## 10. 参考与归属

见 [REFERENCES.md](../REFERENCES.md)。ESI 候选原理及基准测试属于项目提案；所引用的既有工作归其原作者，不宣称其理论原创性。作者署名待确认。
