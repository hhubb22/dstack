# 格式与证据

## 目录

顶层文件记录本次研究的来源。路径遵守项目的可移植与隐私约定。Git 项目记录完整提交号，另记工作树差异。没有版本依据时写 unknown，勿虚构哈希。

```yaml
---
sut_path: .
commit: <完整提交号或 uncommitted>
updated: YYYY-MM-DD
external_references: []
---
```

与 Antithesis 工具交换时，按上游约定填写本机绝对 sut_path；共享版本优先记录可移植路径。有外部来源时每项包含 path、why。区分明确仅限仓库与尚未提供外部资料。正文先写范围、假设和全局 Open Questions，再按系统职责或保证分类，每类说明风险并优先列出影响大的性质。全量研究同时保存 sut-analysis.md、existing-assertions.md、deployment-topology.md、property-relationships.md 与 evaluation/。局部研究把必要的上下文放进证据文件即可。

## property-catalog.md 条目模板

```markdown
### <slug> — <性质名称>

| | |
|---|---|
| **Type** | Safety / Liveness / Reachability 三选一 |
| **Property** | 写清对象、范围、前提与一条可反驳的保证 |
| **Invariant** | 检查位置、判定条件、断言种类与选型理由 |
| **Antithesis Angle** | 可能暴露问题的故障、时序或交错。静态约束注明为何不适用 |
| **Why It Matters** | 违反后的实际后果，相关事故或 Issue |
| **Source** | 行为编号、已确认的契约、ADR 或候选来源 |
| **Priority / Confidence / Status** | P0 / medium / Proposed |
| **Verification** | 计划或已有的检查入口，标明是否已实现 |
| **Evidence** | [证据](properties/<slug>.md) |

**Open Questions:**

- None
```

沿用 Antithesis 前五个核心字段、Open Questions 和独立证据。其余是 dstack 的追踪字段。slug 用含义明确的 kebab-case，同时作为标题标识、证据文件名和关系引用。复用同一保证时引用 slug。改名记录旧 ID，替换或退役保留原因与去向。

- 优先级按后果与暴露面定。置信度指来源的可信程度。执行结果由具体版本的验证证据给出。三者彼此独立。
- Proposed 是待确认候选。仅当明确的权威契约或负责人已确认时写 Accepted，附依据。Retired 记录失效原因。已接受语义变更单列提案。
- Safety 给禁止发生的反例。Liveness 写清进展前提、观察起点与判定边界。未约定时限时，有限观察未完成只能说明证据不足。Reachability 指明可达见证或禁止状态，不用“本轮没遇见”证明不可达。
- 映射到 Antithesis SDK 时按当前 SDK 语义选择 Always、Sometimes、Reachable 等；Sometimes 命中一次不能证明每个请求最终完成。断言种类无法决定时先拆分或放入候选区。静态依赖限制可写成 Safety 并给出实际检查范围。

## 断言选择

| 检查目的 | 断言 | 另查什么 |
|---|---|---|
| 每次观察都成立，路径应被触发 | Always | 记录前提命中次数，防止条件永假 |
| 路径可选，一旦出现就要成立 | AlwaysOrUnreachable | 说明为何允许零命中 |
| 至少一次观察到特定语义结果 | Sometimes(cond) | 逐请求进展需另跟踪待完成集合及期限 |
| 见证一次稀有执行路径 | Reachable | 命中位置能否证明目标事件实际发生 |
| 一旦进入该状态即违反契约 | Unreachable | 标明有限探索能覆盖的范围 |

每个检查点用能区分语义的唯一消息。若对外响应观察不到瞬时状态，标明系统内部需补的观测点。缺少对应 SDK 时用等价本地判据，注明语义差异。

## properties/<slug>.md

按需要组织正文，保留发现背景、具体版本与符号、契约依据、冲突证据、最小反例、观测点、独立判据、现有断言、环境依赖与证明边界。每个问题说明不同答案会怎样改变保证。仅记录可核实的发现与理由。

对关键假设，写明依据、由谁保证，以及假设失效时哪些性质会失去支持。区分已独立核实的前提和仍需信任的条件。新增或放宽假设时，复核受影响的承诺。

在 Investigation Log 按问题记录检查过的资料、发现和缺口。未调查的条目不加标签，部分查明用 (partial: 已确认的事实)，查尽当前资料仍需业务判断才用 (needs human input)。已解决问题移出目录清单，结论写回证据和相关字段。正文不得比证据更确定。

## property-relationships.md

每条关系写来源 slug、关系、目标 slug、依据与确认程度。区分前提、蕴含、冲突、共享故障窗口和共同观测点。共享代码不代表逻辑蕴含。变更时沿关系复核受影响条目。
