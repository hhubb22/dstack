# PICOS 命令参考

依据：2026-09-28 核对的官方 PICOS-Campus 4.7 文档及 S5440L 开发镜像模板实测。不同系列、ASIC 与开发镜像的命令可能不同；语法以当前设备使用的模板和 CLI 帮助为准，功能语义结合匹配版本文档。表中“命令族”需要补齐实际参数。

## 执行与模式

| 入口 | 用法 |
|---|---|
| Linux → PICOS | `cli`；单次执行 `cli -c "show version"` |
| 同次执行多条 CLI | `cli -c "show version; show interface brief"` |
| PICOS → 配置模式 | `configure` |
| 配置模式执行操作命令 | `run show interface brief` |
| PICOS 中执行 Shell | 当前帮助支持时用 `bash "uname -m"` |
| Shell 查询版本 | `version`，先确认命令存在 |

`cli -e` 只处理连接 rtrmgr 失败，不是通用超时或多命令事务保证。认证失败时使用用户提供的备选凭据或澄清，避免重复尝试。沿用主机密钥校验；发生密钥变化时核对原因，不直接删除记录绕过。

输出可能含 banner、提示符、CRLF 和分页。保留原始输出后再规范化，不依赖固定列宽。需要时用 `set cli screen-length <n>` 等会话参数，先通过帮助确认其含义。失败后先观察当前状态，再决定是否重试，尤其不能盲目重试写入。

批量读取只组合已确认的命令；遇到中途失败，检查后续命令是否实际执行，修正失败项后补齐缺失结果。管道接脱敏或保存工具时保留 SSH/CLI 的失败状态，不能把 `tee` 成功当成查询成功。交互式配置每步等待提示符，不假设一次发送的多行均已执行；较长配置可用已支持的 `load merge`，仍需核对候选差异。

默认使用系统 OpenSSH 及已有连接，不为普通查询探测或安装 Paramiko。模板查询和运行状态分批输出，按目标端口/节点缩小范围；简单查询不要求持久化完整配置。敏感运行输出在展示或保存前脱敏，“保留原始输出”不要求保存未脱敏密钥。

历史实测：S5440L-48P、`9.8.7-main-ctc-dev/0e0be40de7` 上，批量读取 54 个端口无分页；无效单条命令返回 1；批量 `show version` 出现 Hardware ID/License 字段遗漏，而交互式完整。这是特定版本的观测，遇到同类症状应对比执行路径，不能认定所有版本都如此。

同版本于 2026-09-28 实测：未配置 MACsec 时操作命令树没有 `show macsec`，提交配置后出现；模板存在不等于模块命令当前可用。命令缺失时核对配置/模块状态，不据此直接判定功能不支持，也不为查询而自动启用协议。

来源：[CLI Configuration](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549954012/CLI+Configuration)、[Shell 批量执行](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549953932/Configure+L2+L3+from+Linux+Shell)、[CLI 会话参数](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549953992/Set+CLI)。

## 查询设备模板

使用 [picos_templates.py](../scripts/picos_templates.py)，只依赖 Python 3 标准库和系统 OpenSSH。远程模式通过 stdin 运行读取程序，不安装软件、不落盘、不读取运行配置、不执行生成的命令。复用已认证的 SSH master 或密钥；工具使用 BatchMode，认证失败就回到已有登录方式，不在脚本或参数中存密码。

从本技能目录运行，`admin@switch` 替换成目标地址或 SSH 别名；有连接复用时追加 `--control-path`：

```bash
# 不知道模板名时定位一次；同时匹配文件名和内容，跟随平台符号链接
python3 scripts/picos_templates.py --ssh admin@switch --find macsec

# 已知文件则直接查询；多个 file/query 可合并为一次远程调用
python3 scripts/picos_templates.py --ssh admin@switch \
  --file macsec.tp --file macsec.cmds \
  --query replay-protect --query 'show macsec interface'
```

默认从 `cli -h` 和现有 CLI 进程的 `-t` 获取目录；也可明确指定 `--root`。本地模板快照可用 `--root` 而不加 `--ssh`，使用前自行确认快照对应的镜像。每次查询读取当前文件并返回实际路径与 SHA256，不沿用隐藏缓存。

返回 JSON 中的 `path` 是检索路径，**不是可以直接执行的配置命令**。`declarations` 保留实例标记 `@`、类型和默认值，`properties` 保留帮助、枚举、范围、必需字段、可见性与模块依赖，均附文件行号；配置节点的祖先也会返回，避免漏掉实例参数和上层约束。后台 XRL/脚本绑定省略，不作为 CLI 命令执行。

操作节点的 `has_backend_command` 为 false 时是无后台命令的分组入口；true 表示模板绑定了程序，但仍需满足模块和参数条件；null 表示没有足够信息或定义冲突，不能猜测可执行性。

工具只合并所选文件，不能证明完整配置或跨文件依赖已齐全，也不替代运行时校验。`matched` 表示找到了静态定义，不表示功能当前可用；按任务补齐相关文件或用 CLI 帮助核对，然后进入正常配置事务。查询命中单个叶子时，不把它当成完整可提交配置。

输出超过默认 20000 字符会返回 `refine_query`，不输出被截断的约束；缩小查询即可。找不到路径返回 `no_match`；未支持的结构、预处理指令、损坏链接或读取失败返回 `error`，按报错位置读原文，不把不完整解析当成成功。默认远程总时限 20 秒。退出码：0 为正常结果，2 为错误，3 为需缩小查询或无匹配。

## 常用读取

以下使用操作模式语法；在配置模式下加 `run`。按问题选取，不一次执行整张表。`?` 和 Tab 用于交互式发现参数；不要拼接未经校验的用户输入到 Shell/CLI 字符串。

| 用途 | 命令 |
|---|---|
| 身份与运行配置 | `show version`；`show running-config` |
| 时间、运行时长 | `show system date`；`show system uptime` |
| 资源与进程 | `show system cpu-usage`；`show system memory-usage`；`show system processes brief` |
| 系统与启动 | `show system os`；`show system boot-messages`；`show system core-dumps` |
| 硬件健康 | `show system temperature`；`show system fan`；`show system rpsu` |
| 会话与连接 | `show system users`；`show system connections` |
| 端口概览与详情 | `show interface brief`；`show interface gigabit-ethernet <interface>` |
| 面板映射 | `show interface port-index-mapping` |
| 光模块 | `show interface diagnostics optics` 命令族 |
| 三层接口 | `show l3-interface` 命令族 |
| VLAN | `show vlans` |
| 拓扑与二层状态 | `show lldp neighbor` 命令族（模块可用时）；`show spanning-tree`；MSTP 端口状态用 `show spanning-tree mstp interface cist`（目标版本支持时） |
| 地址解析 | `show arp`、`show neighbors` 命令族 |
| 路由和转发表 | `show route`、`show route forward-route`、`show route forward-host` 命令族 |
| 动态路由 | `show bgp neighbor`、`show bgp route`、`show ospf neighbor` 命令族 |
| 已配置的镜像 | `show analyzer` |

MAC/FDB、LACP、CoPP、MLAG、VXLAN/EVPN 按设备帮助发现具体入口与过滤条件。端口名、VRF、计数口径和表项含义取自设备，避免套用其他 NOS 的语法或把控制面表当成 ASIC 表。

来源：[系统信息](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549954884/Displaying+System+Information)、[接口](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549966875/Interface+Configuration+Commands)、[二层](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549968101/Layer+2+Switching+Configuration+Commands)、[三层](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549926635/Layer+3+Routing+Configuration+Commands)、[网络管理](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549937911/Network+Management+and+Monitoring+Commands)。

## 配置事务

配置模式的 `show` 查看候选配置，`show all` 包含默认值，`show | display set` 便于逐项核对；实际运行配置用 `run show running-config`。先识别其他会话和已有候选修改，避免一起提交或丢弃。

上述 S5440L 开发版本不接受裸 `show | compare`；可读取相关候选子树与运行配置比较，不能套用其他 NOS 的差异语法。存在其他配置会话不等于一定有待提交改动，以候选内容为准。

1. 保留相关运行配置与状态，明确本次预期变化和恢复路径。
2. 串行执行本次 `set`/`delete`，核对候选结果，再运行 `commit check`。
3. 检查通过后提交。可能影响远程可达性时，在确认设备支持后优先使用 `commit confirmed <seconds>`，预留足够验证时间。
4. 在确认窗口内验证管理路径及目标状态/业务，通过后执行普通 `commit` 确认。不要将临时提交与确认提交无验证地串在一起。
5. 失败时先读取实际状态，再按原方案恢复。未提交改动可用 `exit discard`，它不能撤销已提交改动；不应丢弃他人候选配置。

官方 `commit confirmed` 默认 **600 秒**，显式参数也是秒。`commit check` 只检查配置，不证明真实转发正确。

| 命令及上下文 | 作用 |
|---|---|
| 配置模式 `save <file>` | 导出配置；文档默认保存到对应用户家目录 |
| 配置模式 `load merge <file>` | 合并配置，检查候选结果后提交 |
| 配置模式 `load override <file>` | 整体替换配置，核对完整影响范围 |
| 操作模式 `show system rollback list` | 查看实际可用历史记录 |
| 配置模式 `show \| compare rollback <n>` | 查看与指定历史配置的差异 |
| 配置模式 `rollback <n>`，随后 `commit` | 加载并应用历史配置；先确认目标记录 |

配置回退不是镜像回退。`rollback default` 会恢复默认配置，不能用作普通故障恢复。不要将 `load merge` 和 `load override` 当作可盲目互换的重试策略。

来源：[配置显示](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549953752/Displaying+the+Current+Configuration)、[display set](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549953772/Display+Setting+Configuration)、[commit check](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549953872/Commit+Check)、[commit confirmed](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549953852/Commit+Confirmed)、[exit discard](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549953892/Commit+Failed+and+Exit+Discard)、[保存/加载](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549953832/Saving+and+Loading+Configuration+Files)、[历史回退](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549953792/Rolling+Back+a+Configuration)。

## 已有结构化接口时

NETCONF 可先协商 capabilities，再读取实际 schema；文档中的 YANG 路径为 `/pica/etc/common/data-models`，列出的操作有 `get`、`get-config`、`get-schema`、`edit-config`。RESTCONF 和 gRPC agent 的文档默认状态是关闭；gNMI 文档说明的是 dial-in telemetry，不能由此推断任意配置写入能力。

按用户目标和已有服务选择接口，不为普通查询自动启用新服务。旧 NETCONF 示例中的修改 ncclient 源码、关闭主机密钥验证和状态覆盖限制，不作为当前通用要求。先做最小读取测试，写入依据目标 schema 与实际能力。

来源：[NETCONF](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549964513/Configuring+NETCONF)、[RESTCONF](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549939030/set+protocols+restconf)、[gRPC](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549939850/set+protocols+grpc+enable)。
