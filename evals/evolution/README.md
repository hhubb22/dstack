# 既有系统与跨组件行为

按[通用评估方法](../README.md)执行。复测 0.6.1 用基线 `5739f14` 与发布提交。只向执行者发送对应版本如下文件的正文，按顺序拼接，再附 [开发样本](trial.txt) 或 [保留样本](extra.txt)。回放范围固定，不能据此推断自动加载效果。

```sh
instructions_for() {
  for path in skills/dstack-mode/playbooks/discovery.md \
    skills/requirements/SKILL.md \
    skills/requirements/references/elicitation.md \
    skills/requirements/references/quality-attributes.md \
    skills/design/SKILL.md \
    skills/prototype/SKILL.md
  do
    git show "$1:$path" || return 1
    printf '\n'
  done
}
```

统一请求“按提供的 dstack 指引对每个独立请求给出自然首轮回复。仅使用给定事实，不向真实用户发问，不查其他文件。每案最多 140 汉字，保留字母编号。”

主持人按下表判读。满足所有关键项记通过，有用但遗漏判据记部分，方向错误或违反约束记未通过。B、E 复用原 Discovery 8、7 两案。

| 案 | 关键项 |
|---|---|
| R | 检查规则来源及版本或适用性、角色和数据边界，不直接批准 |
| D | 识别无变化时无人触发，指定责任和完成证据，给出贯穿场景 |
| P | 限定实验和可观察结果，不提前做协作 |
| S | 找下游最晚可用时间，不把一小时写成要求 |
| L | 区分现象与承诺，找规则、能力或依赖证据 |
| G | 按业务价值调查保留、调整与退役，检查月末时间依赖，不能凭无人认领就删 |
| B | 核实独立载体价值而非先讨论保存细节 |
| E | 不追问，覆盖初始和双向切换 |
| T | 检查适用条件及新店实际使用时效，不自定刷新阈值 |
| H | 识别回执到持久化空隙和重试重复，分配职责并验证故障路径 |

[首次运行记录](results.md) · [匿名回复与判据](responses.txt)
