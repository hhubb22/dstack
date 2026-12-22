# 0.6.18 蒸馏取舍

按[原路线](https://chatgpt.com/space/page_7248ece6505481919362c8cebd090c8f)对照 0.6.17。此表供维护者追溯取舍，执行时按技能索引读取。未新增原则或独立技能。

| 项 | 主题 | 处理与落点 |
| --- | --- | --- |
| 1 | 返工归因 | 沿用 [reflect](../skills/reflect/SKILL.md) 的首次偏差分析，区分原要求与事后新增。 |
| 2 | 评判标准变化 | 沿用 [verify](../skills/verify/SKILL.md) 的旧样本复核，避免把尺度变化算成改进。 |
| 3 | 自动评分与工具调用 | 沿用 verify 的留出样本及 reflect 的工具分步排查。 |
| 4 | 可复现比较 | reflect 补齐比较条件，重放证据归 verify。 |
| 5 | 评审偏差与多次尝试 | 沿用 verify 的顺序复核、误放误拒和尝试次数。 |
| 6 | 任务评分器 | verify 增加空操作、越权、虚报及不同合法路径的校验。课程难度门槛不作回归标准。 |
| 7 | 自主行动 | [入口](../skills/dstack-mode/SKILL.md) 补充自主处理与询问的分界。 |
| 8 | 用户纠正 | 入口限制暂停范围，沿用 [requirements](../skills/requirements/SKILL.md) 对受影响假设的重审。 |
| 9 | 分工 | 入口按耦合度选择分工，reflect 按任务类型比较成本与遗漏。 |
| 10 | 指令选择 | reflect 区分可见、读取和执行，按需移除单条规则复测。 |
| 11 | 产品取舍 | [Discovery](../skills/dstack-mode/playbooks/discovery.md) 允许保留现状，[prototype](../skills/prototype/SKILL.md) 区分代办价值与独立使用。 |
| 12 | 选学案例和工具 | 复用第 3、6、7 项。具体工具接口、记忆存储与通知机制留在项目。 |
| 13 | 范围与交接 | [feature](../skills/dstack-mode/playbooks/feature.md) 优先验证关键依赖，缩减可选范围，保留复现入口。 |
| 14 | 独立验收 | verify 区分提示前后、实际结果和原因推测。 |
| 15 | 故障传播与恢复 | [性质调查](../skills/property-catalog/references/discovery.md) 定义剩余能力，[故障注入](../skills/test-design/references/test-doubles.md) 构造罕见条件，verify 查跨层预算。 |
| 16 | 发布与恢复 | 新增按需[交付剧本](../skills/dstack-mode/playbooks/delivery.md)。具体阈值、命令与版本矩阵归项目。 |

跨项目保留需要判断的部分。固定时限、故障窗口和副作用次数一旦由项目契约确定，优先写成项目回归测试。本轮没有运行模型对照实验。
