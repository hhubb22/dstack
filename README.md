# dstack

个人可生长的工程原则与 Agent 工作流插件（技能集合）。借鉴 `pstack` 的“单入口路由器 + 按需叶子原则 + 剧本 + 复盘闭环”骨架，以 tef《写易于删除的代码》为首批种子原则，随你的阅读与实战经验持续生长。

## 目录结构

```text
dstack/
├── plugin.json                                     # 插件清单
├── README.md                                       # 本说明（仅供人读）
└── skills/
    ├── dstack-mode/                                # 总入口路由器
    │   ├── SKILL.md                                # 原则索引 + 技能路由 + 剧本索引
    │   └── playbooks/
    │       ├── feature.md                          # 新功能开发剧本
    │       ├── refactor.md                         # 结构重构剧本（零行为变化）
    │       ├── bug-fix.md                          # 缺陷排查与止损剧本
    │       └── authoring-a-skill.md                # 新增/修改技能的极简规范
    ├── principle-duplicate-before-abstract/        # 原则：先重复，再抽象
    ├── principle-isolate-volatile-policy/          # 原则：隔离稳定机制与易变策略
    ├── principle-decompose-by-change/              # 原则：按变化边界拆分
    ├── principle-delete-and-rewrite/               # 原则：减法优先，敢删敢重写
    ├── principle-encode-in-structure/              # 元原则：能用代码约束就不写散文
    ├── deletion-audit/                             # 原子技能：代码大扫除 / 减法审计
    ├── rewrite-triage/                             # 原子技能：补丁失控止损与重写评估
    ├── reflect/                                    # 原子技能：向内复盘踩坑与修剪维护
    └── distill/                                    # 原子技能：向外精炼博客/书籍/项目沉淀原则
```

## 日常怎么用

- **常规干活**：直接说 `用 dstack-mode ...`（例如：“用 dstack-mode 帮我重构这个导出模块”）。Agent 会先看索引，只打开本次命中的那 1~2 条原则文件，并在回复末尾说明“哪条原则改变了哪个决策”。
- **中途精准纠偏**：看 AI 写飘了，直接甩原则名或技能名即可：
  - “用 `principle-duplicate-before-abstract` 审一下，这几个封装层是不是没必要？”
  - “修了两轮越修越乱了，停下来跑一次 `rewrite-triage`。”
  - “跑一下 `deletion-audit`，看看这块有哪些死代码和多余包装可以删。”
- **持续积累自己的新原则**：
  - 读到一篇好博客/书摘/开源项目：把内容发给 AI，说“用 `distill` 帮我拆解这篇，并看看有哪些值得沉淀进 `dstack` 的原则”。
  - 刚踩完一个痛坑：说“用 `reflect` 复盘这次对话，看看有没有值得沉淀进 `dstack` 或该变成项目检查的教训”。
  - 定期剪枝：每隔一两个月用 `reflect` 检视一次 `skills/principle-*`，删掉长期用不到或没真正改变过决策的原则。

## 跨 Harness 移植

本插件刻意不写任何单一工具专属的工具名或模型名。如果你同时使用 Claude Code、Cursor、Codex 或其他支持 `agentskills.io` 的工具，可以将整个 `dstack/skills/` 作为独立 Git 仓库管理，按需软链接或安装到对应工具的插件/技能目录（注意不要在同一工具会同时扫描的两个目录里重复安装）。
