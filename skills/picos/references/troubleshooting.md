# PICOS 排障与恢复

按现象选取下列路径；不是每次都跑全套。命令依据官方 PICOS-Campus 4.7 文档，方法建议还需结合目标平台。内容包括症状取证、日志/core、debug/抓包、MACsec/XPN 和安装升级。

## 从现象选择证据

链路相关任务按影响范围检查现有拓扑和转发条件，例如物理状态、VLAN/LAG、STP 或路由；不把它们作为每次必跑的清单。物理 Up 不等于目标路径可转发，测试成功也需排除流量绕行。需要隔离实验时，根据现有用途和授权范围选择方案，避免为单个功能测试破坏环路保护或无关业务。

| 现象 | 优先取证 | 要区分的问题 |
|---|---|---|
| 端口不 Up、flap | 两端端口、速率/FEC、光模块、事件时间 | 介质/协商、配置、平台驱动 |
| 同 VLAN 不通 | VLAN、tag/untag、MAC/FDB、STP/LACP、两端收发计数增量 | 哪一跳收到、学到哪里、在哪一阶段丢弃 |
| 路由不通 | VRF、ARP/ND、协议邻居、选路、下一跳与转发表 | 协议路由、内核状态、ASIC 落地是否一致 |
| CPU 高、CLI 慢 | 有限时长多次 CPU 采样、PID、日志、CoPP/上送计数 | 用户态、内核/软中断、报文上送、资源压力 |
| 崩溃、进程重启 | core、last_death、启动日志、进程时间、故障版本 | 事件先后、死亡模块、复现条件 |
| 提交失败/状态不符 | 原配置、候选差异、完整错误、模块日志 | 配置校验、事务、进程响应、落地同步 |

记录端口/VRF、时间与时区、近期变化，双端问题尽量对齐两端时间线。比较计数增量而非孤立累计值；清计数、重启或重跑之前先保留证据。单次高 CPU、命令不支持或日志中的一个错误词不足以确定根因。

## 日志和 core

| 证据 | 入口 |
|---|---|
| RAM 日志 | `/tmp/log/messages` |
| 持久日志 | `/var/log/messages` |
| 崩溃前记录 | `/var/log/last_death` |
| core 文件 | `/pica/core`；CLI `file list /pica/core` 或 `show system core-dumps` |
| CLI 读文件 | `file show /var/log/last_death`；按帮助使用 `\| match`、`\| count` |
| 交互式实时日志 | `syslog monitor on`；结束后按当前帮助关闭 |
| 支持报告 | `show tech_support`；从输出末尾取得真实报告路径，再用 SCP 取回 |

Shell 下按需有限采样，例如 `top -b -n 3 -d 1`、`tail -n 200 /tmp/log/messages`、`ls -lh /pica/core`。先核实工具、文件和权限；文件缺失要记录为证据缺口，不静默跳过后宣称检查通过。

重点关注与现象相关的模块；L2/L3 示例包括 `xorp_rtrmgr`、`pica_sif`、`pica_lcmgr`，OVS 示例包括 `ovs-vswitchd`、`ovsdb-server`。实际模块、FRR 与监控服务以进程列表和镜像为准。CrossFlow 可以同时存在 L2/L3 与 OVS，不能据此判异常。

`show tech_support` 会采集大量配置、软件及平台状态，运行前核对负载和空间，不作为频繁轮询。报告保存在授权环境，分享前处理凭据等敏感内容；不要自动发给文档里的支持邮箱。

`/tmp` 容量用 `df -h` 实查，不写死旧文档的 50 MB。core 不存在不证明从未崩溃，需结合进程、日志、core 限制和存储判断。分析 core 时匹配故障当时的二进制、库、符号及架构；符号不匹配时不要给出确定的源码行根因。

来源：[系统排障](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549984664/PICOS+System+Troubleshooting)、[崩溃取证](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549984714/Troubleshooting+Switch+Crashes)、[实时日志](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549984895/Displaying+the+Debugging+Message)、[支持报告](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549984612/Using+the+show+tech_support+Command)。

## 有限调试和抓包

先保存原设置，再限定模块、端口、事件与持续时间；结束后恢复原值，而非一律删除设置。官方配置模式语法示例：

```text
set interface traceoptions flag config disable false
set protocols lldp traceoptions flag message-in disable false
set protocols lacp traceoptions interface ge-1/1/1 flag configuration disable false
```

这些是按需选择并核实的示例。`disable false` 表示开启；不同模块的 `traceoption`/`traceoptions` 拼写不同。默认避免全局 `all`、raw-packet 或全 line-card 调试，防止噪声和额外负载掩盖原问题。

抓包前确认接口对应管理口、CPU 可见接口还是镜像口，并设置时限、包数、过滤条件和文件大小上限。CPU 抓包看不到某流量，不证明 ASIC 未转发；需要时结合端口计数、表项、经授权的镜像与外部采集。SDK/ASIC 命令按实际芯片选择，不能把 Broadcom 示例套给 CTC。

来源：[模块调试](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549984564/Monitoring+and+Debugging+L2+L3+protocols)、[CPU 与虚拟接口抓包](https://pica8-fs.atlassian.net/wiki/spaces/PicCampu47/pages/549984746/High+CPU+Utilization)。后者包含旧处置建议，不能自动将管理口降速或 reload 当成默认修复。

## MACsec/XPN 与源码定位

命令语法优先从当前设备的 `macsec.tp`、`macsec.cmds` 推导；功能前提和使用方式查匹配版本的官方配置指南。模板未表达的实现细节再查对应源码，不从 CLI 的整数类型猜 PN 有效位宽或 SDK/XRL 契约。

先验证双端算法、MKA peer、SC/SA/AN 与保护状态，再验证目标链路流量及可用的加解密/丢弃计数。`Secured` 加 ping 成功只证明协商及该配置下的通信通过；确认硬件加密还需 ASIC/PN 计数增量或线上密文证据。仅在故障定位或专项验收需要时深入协议进程、IPC、SDK 调用链。

Pending 且没有 peer 时，优先沿 EAPOL 收发路径检查：有界抓包区分本机发包与对端入包，结合双端物理计数及 STP 状态判断；只有 CPU 出包不能证明已发上线。已经有对端入包后，再检查密钥标识、参数匹配和协商日志。运行日志有密钥或多行 hexdump 时，整段脱敏，不能只删除含 `CAK`/`SAK` 的标题行。

在用户要求的测试范围内，一次只改变一个因素，保留复现前后状态。只用测试凭据；日志、命令输出和报告不回显 CAK/SAK 等密钥。检查调试入口是否记录敏感材料，模块脱敏不代表全部 IPC/SDK 日志都脱敏。

若涉及 PN 跨界、重放、换钥或双代 SA，先确定平台支持与测试目标，再选择测试流量和计数。不把软件单测、模拟 SDK 或返回成功替代实机验证。

诊断入口不可用时，先核对调用方式、权限和平台支持；没有新的文档或现场依据就停止尝试参数变体。达到用户所需的验证层级后收尾；必需证据拿不到时明确未完成的验证及阻塞，不把辅助工具不可用解释为 MACsec 失败或成功。

### S5440L 开发镜像实测提示

以下来自 2026-09-28、`9.8.7-main-ctc-dev/0e0be40de7` 双机实验，仅作同版本排查入口，换镜像后重新核对：

- 已验证读取：`show macsec`、`show macsec interface ge-1/1/1`（其他目标端口替换名称）、`show spanning-tree mstp interface cist`。配置入口为 `protocols macsec connectivity-association` 与 `protocols macsec interface`；模板只提供 GCM-AES-128/256，不能据此承诺 XPN。
- 两条二层互联在一端均为 STP DISCARDING，MKA 为 Pending；隔离为独立三层链路后，四个端口均为 Secured，双向普通及 1400 字节载荷 ping 通过。这支持优先检查拓扑/STP，未证明具体硬件丢弃环节。
- 启用 routed-interface 前需配置 `vlans reserved-vlan`，范围应结合已有 VLAN 选择。实验中的具体 IP、VLAN 范围和密钥不作为默认值。
- `/pica/bin/lcmgr/tools/ctc_shell` 当次报 `Protocol not supported`；直接调用 MACsec capability XRL 返回 Resolve failed。没有取得硬件计数，不能把这次测试记为完整加密或 XPN 验收。

## 安装升级与恢复

仅在用户要求安装/升级时执行。先确认目标机型、架构、ASIC/平台 target、包格式、版本及完整性；核对配置兼容性、可用空间、备份、恢复入口和中断范围。只编译安装包的请求不包含设备安装或重启。

具体安装命令来自匹配版本的官方指南、镜像说明或设备帮助；本参考不提供跨平台通用升级命令。传输后在设备侧核对校验值，再按已授权流程执行。

安装失联或超时时先检查设备与安装状态，不盲目重复安装。完成后重新读取型号/版本、关键进程、配置和目标业务；将镜像成功启动与业务验证分别报告。恢复依赖可用旧镜像/分区及相应配置，`rollback <n>` 只回退配置。
