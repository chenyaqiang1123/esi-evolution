# ESI 能量—结构—信息演化框架

[English](README.md) · [v0.3.0 候选理论](theory/ESI-v0.3.0.md) · [ACB v0.2 候选规范](benchmark/ACB-v0.2-candidate.md) · [研究路线](ROADMAP.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25132154.svg)](https://doi.org/10.5281/zenodo.25132154)

**状态：主分支为 v0.3.0 理论收敛候选稿；v0.2.1 是已存档版本。** 尚未发布 v0.3.0 或分配其 DOI。见[证据审查](research/v0.3/EVIDENCE-REVIEW.md)及[历史理论](theory/ESI-v0.1.md)。 ESI 是开放研究提案，而非已确立的物理定律；项目发起者身份已确认；历史版本的 MIT 授权保持不变，新增理论文档按明确标注采用 CC BY 4.0。

**当前研究主线：** 暂停新增参考算例，集中审查资源约束下的语义记录连续性。此前数学、分类、规则及漂移研究均为历史参考，不构成独立 ESI 定律。常规 CI 仅运行核心测试，历史复现按需执行。见[历史实验](experiments/001-transmission.md)和[漂移实验归档](archive/evidence/exp014-2026-12-13.json)。

## 核心问题

在服从热力学约束的物理世界中，系统如何通过结构与信息形成适应性智能？智能主体如何形成跨个体、跨时间的组织、传承及累积演化机制？

ESI 的研究对象包括物理结构、生命、智能与潜在的人工智能文明，但不假设它们必然沿线性路径发展，不将复杂性、意识和文明混为一谈。

## 理论与实验

| 模块 | 内容 |
|---|---|
| ESI | 三元限定表征、三项研究承诺、五项可证伪假说 |
| ESI-ACB | 人工文明基准测试：八维能力、独立安全门槛、长期实验 |
| ESI-ACM | 文明成熟度分级 L0—L7（研究定义） |
| Experiments | 固定资源、封闭环境、跨代传承与消融实验 |

限定表征：$Z_t=\pi_\Lambda(X_t)=(E_t,S_t,I_t)$。能量是物理约束，结构是关系组织，信息是状态与规律的编码；三者不必相互独立。开放系统与环境交换能量和信息。文明候选关注自主行动、组织、传承和演化的耦合。

## 运行评分示例

```sh
python -m benchmark.score benchmark/example.json
python -m unittest discover -s tests -v
```

当前 CI 采用 Python 3.12.x。旧评分器及新版 Python 证据校验器仅依赖标准库；历史数学实验复现还需要 Node.js 22.16.0，数据实验需要指定科学计算依赖。EXP-014 是普通数据漂移研究，不作为跨代知识传承证据。尚未运行真实 AI 文明实验。示例阈值不具有科学认证效力。

欢迎提出反例、数学修正、重复实验与失败报告。详见 [MIT 许可证](LICENSE) 与 [贡献规范](CONTRIBUTING.md)。

## 项目发起者与引用

**陈亚强（yaqiang.chen） · Independent Researcher（独立研究者）**。见 [作者信息](AUTHORS.md)、[标准引用](CITATION.cff)、[研究起源](ORIGIN.md)、[贡献记录](CONTRIBUTIONS.md)、[AI 辅助声明](AI-DISCLOSURE.md) 和 [许可证范围](LICENSES.md)。已有 MIT 授权保持不变；未来新增理论文档按明确标注采用 CC BY 4.0。v0.2.1 存档 DOI：[10.5281/zenodo.25132154](https://doi.org/10.5281/zenodo.25132154)。论文作者名单待确认。
