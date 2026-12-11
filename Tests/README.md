# 检查
从仓库根目录运行：
- `python3 Tests/validate.py`：规则语法、模块计数、重复键、跨模块后缀重叠、策略引用、默认禁用、凭据指标。
- `node --check Scripts/NetworkCheck.js && node Tests/test_network.js`：JS 语法及模拟成功/失败。
- `python3 Tests/validate.py --online`：上游链接、有效内容及哈希。上游修改后报错，审核后才能更新清单。
以上不模拟 Quantumult X 实际隧道或真实 Wi-Fi。仍需按安装教程逐项验收。
