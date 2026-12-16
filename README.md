# dstack

`dstack` 是一个面向编码代理的插件与技能集合，目前包含 1 个统一路由入口、4 份任务剧本、7 条工程原则和 10 个专项技能。所有规则均以标准 Markdown 与 `SKILL.md` 形式维护，不绑定特定工具或模型。

## 目录结构

```text
dstack/
├── plugin.json                     # 插件元数据清单
├── README.md                       # 项目说明
└── skills/
    ├── dstack-mode/
    │   ├── SKILL.md                # 总入口与索引路由
    │   └── playbooks/*.md          # 按任务类型划分的执行剧本
    ├── principle-*/SKILL.md        # 按需加载的工程原则
    └── <skill>/                    # 独立调用的专项技能（SKILL.md 及配套资料/脚本）
```

## 内容清单

### 入口与任务剧本

- [`dstack-mode`](skills/dstack-mode/SKILL.md)：统一路由入口。定义通用协作纪律，并根据任务类型匹配剧本、按需加载原则或转入专项技能。

| 剧本 | 用途 |
| :--- | :--- |
| [`feature.md`](skills/dstack-mode/playbooks/feature.md) | 新功能开发：确认影响面、对比对齐方案、检查边界隔离并做合入前复杂度自检 |
| [`refactor.md`](skills/dstack-mode/playbooks/refactor.md) | 结构重构：锁定行为锚点、明确复杂度目标、先减后加并单波迁移 |
| [`bug-fix.md`](skills/dstack-mode/playbooks/bug-fix.md) | 缺陷排查与修复：先复现再定位根因，连续修复受阻时触发止损 |
| [`authoring-a-skill.md`](skills/dstack-mode/playbooks/authoring-a-skill.md) | 技能维护：本仓库新增或修改原则、技能与剧本时的格式与索引规范 |

### 工程原则

原则文件不默认全量加载，由 `dstack-mode` 在命中对应场景时按需读取，也可在对话中单独点名调用。

| 原则 | 分类 | 适用场景 |
| :--- | :--- | :--- |
| [`principle-weigh-complexity`](skills/principle-weigh-complexity/SKILL.md) | 设计 | 评估代码或模块复杂度、比较设计方案、评审改动或决定是否重构 |
| [`principle-keep-modules-deep`](skills/principle-keep-modules-deep/SKILL.md) | 设计 | 设计或评审函数签名、模块/API/CLI 接口与组件 Props，防范浅包装与虚假抽象 |
| [`principle-duplicate-before-abstract`](skills/principle-duplicate-before-abstract/SKILL.md) | 设计 | 准备抽取公共函数、抽象接口或通用配置层前，控制过早抽象 |
| [`principle-isolate-volatile-policy`](skills/principle-isolate-volatile-policy/SKILL.md) | 设计 | 设计通用核心机制、接入第三方 SDK、外部 API、底层 I/O 或编写通用工具模块 |
| [`principle-decompose-by-change`](skills/principle-decompose-by-change/SKILL.md) | 设计 | 划分模块职责、拆分膨胀文件、消除信息泄漏与时序分解，及确定校验与错误处理位置 |
| [`principle-delete-and-rewrite`](skills/principle-delete-and-rewrite/SKILL.md) | 设计 | 淘汰旧功能、清理兼容代码，或处理连续修补失控的模块 |
| [`principle-encode-in-structure`](skills/principle-encode-in-structure/SKILL.md) | 元原则 | 决定将约束落到架构、类型、Lint、测试还是文档规则中 |

### 专项技能

| 技能 | 用途 |
| :--- | :--- |
| [`write-product-spec`](skills/write-product-spec/SKILL.md) | 重要功能需求不清时，定义可验收的编号行为 |
| [`write-tech-spec`](skills/write-tech-spec/SKILL.md) | 跨模块或接口设计时，记录实现取舍和必要的 ADR |
| [`property-catalog`](skills/property-catalog/SKILL.md) | 盘点系统保证或变更触及关键性质时，调查证据、反例和遗漏 |
| [`build-workload`](skills/build-workload/SKILL.md) | 需要可重复验证时，把行为、性质或反例转成可执行检查 |
| [`verify-changes`](skills/verify-changes/SKILL.md) | 交付或审查时，逐项比对规格与执行证据 |
| [`deletion-audit`](skills/deletion-audit/SKILL.md) | 扫描指定代码库或模块中的死代码、冗余包装层与边界泄漏，输出分级清单并经确认后分批删除 |
| [`rewrite-triage`](skills/rewrite-triage/SKILL.md) | 对连续修补失控的代码检验隐含前提、剥离历史包袱、划定最小重写边界并评估重写方案 |
| [`reflect`](skills/reflect/SKILL.md) | 复盘会话中的反复纠正与失误，输出项目代码检查建议或 `dstack` 规则修订提案 |
| [`distill`](skills/distill/SKILL.md) | 拆解外部文章、书籍或开源项目，对照现有索引输出原则新增、合并或舍弃提案 |
| [`picos`](skills/picos/SKILL.md) | 操作和排障 PICOS/Pica8 交换机，涵盖设备查询、配置变更、故障取证、模板只读检索与交换机 bug 定位 |

## 按风险选择开发步骤

明确的小改动直接用验收例和现有测试。重要功能先写 PRODUCT.md 说明行为，再用 TECH.md 记录实现与验证计划。长期影响其他功能的决策才单列 ADR。已有文档沿用原位置和编号。

涉及并发、恢复、持久化或反复出现的缺陷时，用 property-catalog 研究受影响的保证。新系统可以先从规格定义性质，已有系统可以直接从事故或代码入手。首次系统盘点才默认展开全部调查。每条性质用稳定 slug 连接证据和检查。架构限制优先交给类型或 Redd，行为按需选择 PBT、集成或端到端测试。测试先行时先用反例验证检查有效，再实现并复跑。

例如“检查任务完成事件重放会不会重复通知”，可以直接从 [性质示例](skills/property-catalog/references/example.md) 开始。先确认通知的计数位置，再构造提交后重放的历史。验收时单独报告触发次数与断言结果。

设计参考 [Warp 的规格工作流](https://github.com/warpdotdev/common-skills/tree/main/.agents/skills)、[Antithesis Research](https://github.com/antithesishq/antithesis-skills/tree/HEAD/antithesis-research) 和 [Antithesis Plugin](https://github.com/antithesishq/antithesis-plugin)。本地编目与测试设计可独立使用。实际运行平台任务时再核对项目集成和所需权限。

## 安装与使用

### 安装

仓库根目录即为标准插件目录（包含 `plugin.json` 与 `skills/`）：

- **插件方式**：将仓库克隆至目标工具的插件目录，例如：

  ```bash
  git clone https://github.com/hhubb22/dstack.git <plugins-dir>/dstack
  ```

- **单技能方式**：在仅支持 `SKILL.md` 目录扫描的工具中，可将 `skills/` 下的子目录链接或复制至对应技能目录。同一技能不要同时出现在多个会被扫描的路径中，以免重复加载。

### 使用

- **常规任务**：在指令中显式指定使用 `dstack-mode`（例如：“使用 `dstack-mode` 规划并实现该功能”）。代理会先读取总入口索引，再按需加载对应剧本与命中的原则文件。
- **专项调用**：可直接按名称触发任意单条原则或专项技能，例如使用 `deletion-audit` 审计冗余代码、使用 `rewrite-triage` 评估重写、使用 `reflect` 复盘会话、使用 `distill` 整理外部资料，或使用 `picos` 操作与排障 PICOS/Pica8 交换机。

### 维护

新增、修改或删除技能与原则时，遵循 [`authoring-a-skill.md`](skills/dstack-mode/playbooks/authoring-a-skill.md)，并同步更新 [`skills/dstack-mode/SKILL.md`](skills/dstack-mode/SKILL.md) 索引表与本文件。
