# 提示词：约束驱动的分层生成

按四层生成代码，顺序：domain → infrastructure → application → presentation。

要求：
1. 先读 AGENTS.md、docs/tlcd/constraints.csv、api/oas/*.yaml，并引用你使用的约束 ID。
2. 每层生成后停一下，列出使用的约束与契约，不要一次性生成全部再解释。
3. presentation 只依赖 application；infrastructure 只依赖 domain；application 不依赖 infrastructure/presentation。
4. Controller 不出现 Repository/SQL；Service 不直接发短信；金额用 BigDecimal；日志只追加。
5. 生成后用 tools/check_layers.py 检查，再跑一次 javac（若环境有 JDK）。
6. 记录本轮会话用量与压缩情况到 reports/usage-log.csv。
