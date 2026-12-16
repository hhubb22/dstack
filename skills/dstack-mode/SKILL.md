---
name: dstack-mode
description: >-
  dstack 个人工程工作流总入口与路由器。按任务类型匹配剧本，按需索引并加载个人工程原则与原子技能，保持代码简洁、低耦合、易于删除。当用户要求以 dstack 风格工作、规划功能、重构、排查复杂问题或统筹使用 dstack 技能时使用。
---

# dstack-mode

同属本插件的其他技能位于当前文件相对路径 `../<skill-name>/SKILL.md`。本文件是路由索引，不复述叶子技能全文。

## 通用纪律

- **按需读取 + 决策留痕**：应用任意原则前，先完整读取对应的叶子 `SKILL.md`。回复末尾简短点名每条实际生效的原则，以及它具体改变了哪一个决策；只能引用本次会话实际读过叶子文件的原则。
- **先锚定目标**：首轮回复先用一句话重述用户目标与满足目标的最小改动路径，再动手。长对话切换主题时，重新匹配剧本，不要沿用上一任务的修改惯性。
- **坦诚优于奉承**：当方案存在过度设计、范围膨胀，或为求快用权宜补丁绕过设计问题时，直接提出反对或更干净的替代方案；“不值得做”和“删掉它”都是正当答案。
- **严格隔离任务类型**：区分新增行为（feature）、修复缺陷（bug-fix）与纯结构整理（refactor），不在同一次改动里把它们搅在一起；若动手前发现既有设计挡路，优先建议先做独立前置小重构铺路，再落功能或修复，不在坏结构外围打补丁绕路。
- **子 Agent 透传**：若派发子 Agent 执行局部实现，在任务说明中明确给出目标、边界约束，以及本插件相关原则文件路径，避免子 Agent 丢失上下文规范。

## 原则索引（Principles）

每条原则只写触发时机与核心偏向；命中时再读取 `../principle-<name>/SKILL.md` 全文。

**设计（Design）**

- **Weigh Complexity**（`../principle-weigh-complexity/SKILL.md`）：评估代码或模块是否复杂、在多个方案间取舍、评审改动或决定是否重构时。以零上下文读者阻力为准，按危害与改动频次权衡复杂性。
- **Keep Modules Deep**（`../principle-keep-modules-deep/SKILL.md`）：设计或评审函数签名、类与包接口、API/CLI 契约、组件 Props，或怀疑拆分过细产生浅包装时。用“隐藏的复杂性 vs 接口成本”审视抽象深度，保证高频路径极简且不制造虚假抽象。
- **Duplicate Before Abstract**（`../principle-duplicate-before-abstract/SKILL.md`）：准备抽公共函数、抽象基类或通用配置层时。在真实用法稳定前，优先接受少量重复。
- **Isolate Volatile Policy**（`../principle-isolate-volatile-policy/SKILL.md`）：设计通用核心机制、接入第三方 SDK、底层 I/O 或编写通用工具模块时。保持通用机制纯净，把易变或专用逻辑向上推到业务层或向下沉到具体实现。
- **Decompose by Change**（`../principle-decompose-by-change/SKILL.md`）：划分模块职责、拆分膨胀文件、排查信息泄漏或设计错误处理位置时。按知识封装与独立变化划界，避免时序分解，错误处理收口到外层。
- **Delete and Rewrite**（`../principle-delete-and-rewrite/SKILL.md`）：淘汰旧行为，或同一问题连续补丁叠加导致复杂度失控时。优先删除与有边界重写，不留兼容包袱。

**元原则（Meta）**

- **Encode in Structure**（`../principle-encode-in-structure/SKILL.md`）：反复纠正同一类低级错误，或准备往文档/提示词里加新规矩时。优先用架构、类型、Lint 或测试拦截，散文放最后。

## 原子技能路由（Skills）

遇到对应专项需求时，读取 `../<name>/SKILL.md` 并执行：

- 明确验收行为、技术方案与必要的 ADR → `design`
- 发现、定义、扩展或复核系统性质及其证据 → `property-catalog`
- 核对现状，编写测试，实现功能、修复缺陷或重构 → `implement`
- 验收行为与架构，检查文档之间及文档与代码的一致性 → `verify`
- 清理死代码、多余包装层或做减法重构 → `deletion-audit`
- 连续修补越修越乱，评估是否推倒重写 → `rewrite-triage`
- 复盘刚结束的踩坑对话、修补或修剪 dstack → `reflect`
- 从外部博客、书籍或开源项目吸收精华并沉淀新原则 → `distill`

## 日常开发

按剧本自动选择步骤。小功能、修复和重构用 `implement` → `verify`。需求有歧义或跨模块设计先用 `design`。核心状态机或分布式保证有变化时，在实现前用 `property-catalog`。仅设计、研究或审查时止于请求范围。

动手前在 design 或 implement 核对相关文档与现状，同一范围只查一次。交付前由 verify 从实际改动反查文档，即使没有规格也检查相关说明与示例。

## 任务剧本（Playbooks）

按当前任务类型打开 `playbooks/<name>.md` 执行；任务过大或无法直接归类时，先拆分阶段并明确每阶段的验证方式再推进：

- 新功能开发 → `playbooks/feature.md`
- 结构重构（零行为变化） → `playbooks/refactor.md`
- 缺陷排查与修复 → `playbooks/bug-fix.md`
- 新增或修改 dstack 技能/原则 → `playbooks/authoring-a-skill.md`
