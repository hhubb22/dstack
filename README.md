# dstack

`dstack` 是一个面向编码代理的插件与技能集合，目前包含 1 个统一路由入口、6 份任务剧本、7 条工程原则和 11 个专项技能。所有规则均以标准 Markdown 与 `SKILL.md` 形式维护，不绑定特定工具或模型。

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
| [`discovery.md`](skills/dstack-mode/playbooks/discovery.md) | 目标或范围不清时探索需求，确定下一步或结束探索 |
| [`feature.md`](skills/dstack-mode/playbooks/feature.md) | 新功能开发，明确验收行为和设计取舍 |
| [`refactor.md`](skills/dstack-mode/playbooks/refactor.md) | 结构重构：明确修改阻力，小步保持行为，按需诊断[代码坏味道](skills/dstack-mode/references/code-smells.md)，验证整体设计收益 |
| [`bug-fix.md`](skills/dstack-mode/playbooks/bug-fix.md) | 缺陷排查与修复：先复现再定位根因，连续修复受阻时触发止损 |
| [`delivery.md`](skills/dstack-mode/playbooks/delivery.md) | 发布、迁移与长期运行服务变更，确定停止条件、恢复路径和交付证据 |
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
| [`requirements`](skills/requirements/SKILL.md) | 澄清用户任务、领域规则和质量期望，评审需求 |
| [`prototype`](skills/prototype/SKILL.md) | 用最小原型或实验验证影响取舍的假设 |
| [`design`](skills/design/SKILL.md) | 明确验收行为、接口契约、技术方案与必要的 ADR |
| [`property-catalog`](skills/property-catalog/SKILL.md) | 发现、定义、扩展或复核系统性质及其证据 |
| [`test-design`](skills/test-design/SKILL.md) | 从规格推导用例与判据，设计 PBT，审查分支与变异漏检 |
| [`verify`](skills/verify/SKILL.md) | 从用户入口验收、核对跨层行为与架构，检查文档之间及文档与代码的一致性 |
| [`deletion-audit`](skills/deletion-audit/SKILL.md) | 扫描指定代码库或模块中的死代码、冗余包装层与边界泄漏，输出分级清单并经确认后分批删除 |
| [`rewrite-triage`](skills/rewrite-triage/SKILL.md) | 对连续修补失控的代码检验隐含前提、剥离历史包袱、划定最小重写边界并评估重写方案 |
| [`reflect`](skills/reflect/SKILL.md) | 复盘协作失误，按需评估分工和技能改动，输出项目代码检查建议或 `dstack` 规则修订提案 |
| [`distill`](skills/distill/SKILL.md) | 拆解外部文章、书籍或开源项目，对照现有索引输出原则新增、合并或舍弃提案 |
| [`picos`](skills/picos/SKILL.md) | 操作和排障 PICOS/Pica8 交换机，涵盖设备查询、配置变更、故障取证、模板只读检索与交换机 bug 定位 |

## 剧本与技能的分工

开发顺序、触发条件和完成标准由上表中的剧本统一规定。入口按任务选剧本，专项技能提供可独立使用的方法。例如“支持跨设备接力”先用 Discovery 区分远程操作与执行迁移。交互或可行性存疑时，Discovery 和设计都可调用 `prototype`。局部业务分歧直接用 `requirements`，目标明确后由 `design` 定义契约与技术方案。`property-catalog` 定义系统保证，`test-design` 构造能揭露违例的测试，`verify` 核对执行证据与文档。

行为与文档分别判断。例如重命名 CLI 参数后，测试可能通过，README 的旧命令仍会误导使用者。已批准的规格与实现冲突时，先查偏差来源，保留原始判据。

沿用已有文档布局。需要留档的新项目用 `docs/specs/` 合写需求和设计，`docs/decisions/` 存长期决策，`docs/properties/` 存性质目录与证据。按需创建，通过行为编号、ADR 和性质 slug 关联。小改动无需补齐文档。首次盘点可做完整调查，日常变更只追踪受影响的保证。

例如“检查任务完成事件重放会不会重复通知”，可以直接从 [性质示例](skills/property-catalog/references/example.md) 开始。先确认通知的计数位置，再构造提交后重放的历史。验收时单独报告触发次数与断言结果。

本轮维护记录见 [0.6.18 蒸馏取舍](docs/distillation-0.6.18.md)。

设计参考 [pstack 的任务剧本](https://github.com/cursor/plugins/tree/main/pstack/skills/poteto-mode/playbooks)、[Warp 的规格工作流](https://github.com/warpdotdev/common-skills/tree/main/.agents/skills)、[Antithesis Research](https://github.com/antithesishq/antithesis-skills/tree/HEAD/antithesis-research) 和 [Antithesis Plugin](https://github.com/antithesishq/antithesis-plugin)。本地编目与测试设计可独立使用。实际运行平台任务时再核对项目集成和所需权限。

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

按 [仓库维护说明](AGENTS.md) 使用 dstack 自身开发和验证变更。
