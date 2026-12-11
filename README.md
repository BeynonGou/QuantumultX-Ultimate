# QuantumultX-Ultimate
个人 Quantumult X 模块化网络配置中心

## 状态
初始模块版本；通过静态检查，尚未进行 iPhone Wi-Fi 真机验收。此仓库不是机场替代配置，不提供完整配置、节点或 DNS。保留手机中已正常联网的原配置。

- 19 个独立规则模块，699 条经公开来源确认的规则（含可选 LAN）。
- 策略由 iPhone 自己管理；19 个应用/LAN 策略和 [12 个进阶策略模板](Profiles/09-optional-node-groups.txt)，原生 proxy/direct 保底。
- 上游脚本、解析器、重写、图标采用链接引用；未知授权不镜像。
- GitHub Actions 仅审计，不自动下载覆盖稳定规则。

## 开始
阅读 [安装说明](Docs/INSTALL.md)，先使用 [原生策略分流片段](Profiles/01-filter-native.txt) 单项测试，随后再添加 [本地策略组](Profiles/02-policy.txt)。不要整体导入任何片段。

| 资源 | 入口 |
|---|---|
| 规则 | [Rules](Rules)、[规则清单](Rules/modules.json) |
| 解析器 | [Parser](Parser)、[接入片段](Profiles/04-parser.txt) |
| 重写 | [Rewrite](Rewrite)、[接入片段](Profiles/06-rewrite.txt) |
| 脚本 | [Scripts](Scripts)、[接入片段](Profiles/07-tasks.txt) |
| 图标 | [Icons](Icons) |
| 安装与回滚 | [Docs/INSTALL.md](Docs/INSTALL.md) |
| 来源及授权 | [Docs/SOURCES.md](Docs/SOURCES.md) |
| 测试 | [Tests](Tests) |

原始资源链接都从 GitHub raw 读取。第三方动态链接变化时，CI 报警并要求人工审查，不把发现更新等同于安全更新。
