# 提示词：三层约束（TLCD）

请读取 AGENTS.md、docs/baseline/SRS.md、docs/adr/ADR-001.md、docs/baseline/MDS_modules.csv、ASD_rules.csv、DTS_edges.csv，为 OrderService、CellService、NotificationService 生成约束清单。

要求：
1. 每个服务都写三组：职责约束、接口约束、依赖约束；用 category=职责/接口/依赖 标注。
2. 每条约束给 constraint_id、level（C-ARCH/C-MOD/C-CODE）、service、rule、check_method、source。
3. 规则使用“必须/禁止/允许/只能”；每条都能被脚本、CodeGraph 或人工判定，禁止使用模糊词。
4. 全局约束（分层、金额、日志、通知异步）用 C-ARCH；模块约束用 C-MOD；代码规范用 C-CODE。
5. 输出 docs/tlcd/constraints.csv，并列出无法判定、需要人工确认的条款；与 docs/baseline/ASD_rules.csv 保持同 ID 同文本。
6. 参数化替换：将本模板中的服务名、模块 ID、路径、需求编号替换为新项目变量，不要保留 locker/order 示例值。
