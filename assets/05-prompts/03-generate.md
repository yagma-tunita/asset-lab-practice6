# 提示词：约束驱动的分层生成

按四层生成代码，顺序：domain → infrastructure → application → presentation。

要求：
1. 先读 AGENTS.md、docs/tlcd/constraints.csv、assets/02-oas/*.yaml、docs/baseline/MDS_modules.csv，并引用你使用的约束 ID。
2. 每层生成后停一下，列出使用的约束与契约，不要一次性生成全部再解释。
3. presentation 只依赖 application；infrastructure 只依赖 domain；application 不依赖 infrastructure/presentation。
4. Controller 不出现 Repository/SQL；Service 不直接发短信；金额用 BigDecimal；日志只追加；错误码三段式。
5. 生成后用 python tools/check_layers.py assets/01-code/src/main/java com.locker 检查，再跑一次 javac（若环境有 JDK）。
6. 记录本轮会话用量与压缩情况到 reports/usage-log.csv（如使用 DSH）。
7. 参数化替换：替换包名、模块 ID、服务名、路径与目录，不要保留 locker 示例值。
