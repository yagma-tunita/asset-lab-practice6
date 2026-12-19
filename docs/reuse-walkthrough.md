# 复用指南走查记录（模拟新项目视角）

- 走查人：肖扬（本人以“未参与本项目的同学”视角模拟执行）
- 日期：2026-12-19
- 对象：`docs/reuse-guide.md` v1.0.0
- 环境：Windows + Python 3.11.9 + Git 2.53；走查初期无 DSH，后续已安装 dsh 0.3.0-rc.4 并用本地 API Key 实测 headless 与 `ci/verify.sh` 均通过（退出码 0）。

> 说明：本轮未邀请其他同学参与，以下为本人按新同学视角逐步复现的真实记录与卡点修复，供课堂互评时补充第三人签字。

| 步骤 | 执行操作 | 实际结果 | 卡点 | 对指南/资产的修订 |
|---|---|---|---|---|
| W1 | 复制 `asset-lab` 到临时目录并执行 `python tools/check_skills.py assets/04-skills` | 4 技能，0 错误 0 警告 | 无 | 保留命令到指南第 3 节 |
| W2 | 执行 `python tools/check_contracts.py assets/02-oas` | 0 错误 | 初版指南未提该命令，prompt 02 引用了不存在的 `tools/check_contracts.py` | 新增工具并写入指南步骤 6、9 与 ci-flow 阶段 2 |
| W3 | 执行 `python tools/check_layers.py assets/01-code/src/main/java com.locker` | 10 个 Java，0 错误 | 初版 prompt 03 引用了不存在的 `tools/check_layers.py` | 新增工具并写入指南步骤 7、9 与 ci-flow 阶段 2 |
| W4 | 运行 `python tools/offline_skill_audit.py --root . --out reports/skills` | 初版 completeness 报 3 条 Minor（FR-002 支付、FR-007 日志、FR-009 用户认证接口未在三份 OAS 中） | 容易把内部接口误判为对外契约缺口 | SRS 第 7 节明确 OAS 暴露范围；graph.json 标记 exposure=internal；completeness SKILL 与离线审计改为仅对 exposure=external 检查 OAS；复跑后四技能均为 0 finding |
| W5 | 运行 `python tools/generate_manifest.py --version v1.0.0` 后执行 `python tools/check_assets.py .` | 0 错误、0 警告、自评 100 | 若先跑 check_assets 会报缺 manifest | 指南步骤 9 明确先生成 manifest 再自检 |
| W6 | 按指南第 4.1 节把包名 `com.locker` 替换为临时包名并运行 `check_layers.py <path> <new-base>` | 通过 | 容易只改 Java 包名而忘记给 `check_layers.py` 传新 `BASE_PACKAGE`，也容易漏改 `docs/baseline`/OAS 中的模块 ID | 指南 4.1 增加“包名/工具参数同步”行与 4.3 自检 `rg` 命令 |
| W7 | 无 DSH 环境下运行 `ci/verify.sh` | 脚本检测无 dsh，自动使用 offline_skill_audit 完成本地门禁并生成 manifest/自检 | 初版脚本直接调用 dsh 会失败 | `ci/verify.sh` 增加 dsh 检测与本地 fallback 注释；CI workflow 仍安装 dsh 并优先 headless |
| W8 | 检查 OAS 与图谱对齐 | 3 份 OAS 的 5 个 operationId 与 Controller 方法名全部一致 | 初版代码只有 OrderController，Cell/Notification 操作无法映射 | 新增 `CellController.java`、`NotificationController.java` 并更新 01-code README 索引 |

结论：按 `docs/reuse-guide.md` 第 3 节可在无 DSH 环境独立复现本地门禁与发布清单；上述卡点均已通过资产/工具/指南修订消除。建议课堂互评时由另一位同学按同表再走查一次并签字。
