# 五层资产清单（asset-lab v1.0.0）

> 生成日期：2026-12-19。统计以当前工作区为准；`check_assets.py` 自检为 0 错误、0 警告、自评 100。

## 1. 五层资产

| 层 | 目录 | 内容 | 版本 | 复用边界 |
|---|---|---|---|---|
| 代码 | `assets/01-code` | 四层 Java 骨架：10 个 Java 文件（presentation 3、application 4、domain 2、infrastructure 1）＋ README 索引；分层单向依赖 | v1.0 | 替换 `com.locker` 包名/模块/字段；保留分层方向与 Controller→application 约束；不含生产级容器与数据库实现 |
| 契约 | `assets/02-oas` | 3 份 OAS 3.0.3：order.yaml（2 operations）、cell.yaml（2）、notification.yaml（1）＋ README；统一 Error schema、tags.x-mod-id、operation.x-api-id | v1.0 | 替换路径/字段/错误码/服务器 URL；仅对外核心服务提供 OAS，payment/log/user 内部接口在 graph.json 标记 exposure=internal（不要求 OAS）；新增字段必须 optional |
| 图谱 | `assets/03-kg` | `graph.json`：24 节点（6 Component、8 Interface、10 Constraint）/23 边；belongs_to/depends_on/subscribes/constrains 关系＋ README | kg-1.0 | 替换 CMP-/IF-/C- 编号、scope、路径、rtm；需与 DTS 边保持一致 |
| 技能 | `assets/04-skills` | 4 个技能：completeness-check、correctness-check、consistency-check、effectiveness-check；每个含 SKILL.md（frontmatter + 输入/步骤/输出/判定 + 参数化 + 失败保护）＋ README | v1.0 | 替换参数化路径/模块前缀/需求正则/包名；保留统一 JSON 输出协议与 blockers 失败保护 |
| 提示词 | `assets/05-prompts` | 4 个模板：01-tlcd.md、02-oas.md、03-generate.md、04-tune.md＋ README（参数化表） | v1.0 | 替换项目名/服务名/路径/模块变量；不得保留 locker/order 示例值 |

## 2. 辅佐资产与证据

| 类别 | 路径 | 内容/用途 |
|---|---|---|
| 需求基线 | `docs/baseline/SRS.md` | 10 个 FR、6 个 NFR（含 NFR-006 记录性目标）、2 个 BR，章节与编号可追溯 |
| 追溯矩阵 | `docs/baseline/RTM.csv` | 20 条需求行，映射 module/constraint/interface/source |
| 模块清单 | `docs/baseline/MDS_modules.csv` | 6 个模块：M-USER、M-CELL、M-ORDER、M-PAY、M-NOTIFY、M-LOG |
| 约束与拓扑 | `docs/baseline/ASD_rules.csv`、`DTS_edges.csv` | 10 条可判定约束；10 条模块依赖/订阅边（无环） |
| ADR/TLCD | `docs/adr/ADR-001.md`、`docs/tlcd/constraints.csv` | 5 组决策 D1～D5，10 条 TLCD 约束与 ASD 对齐 |
| 工具链 | `tools/` | check_skills、check_contracts、check_layers、offline_skill_audit、aggregate_gate、check_gate、generate_manifest、check_assets |
| CI/门禁 | `docs/ci-flow.md`、`ci/verify.sh`、`.github/workflows/design-gate.yml` | 结构检查→四技能→gate→manifest→check_assets；Secrets 注入 Key |
| 指南 | `docs/reuse-guide.md` | 七节完整＋参数化总表＋限制＋走查记录 |
| 报告/证据 | `reports/skills/*.json`、`reports/gate.json`、`reports/injection-test.md`、`reports/verification-log.md` | 四技能 JSON、门禁结论、注入缺陷测试、命令验证记录 |
| Release | `release/manifest.json`、`release/README.md`、`release/asset-pack-v1.0.0.zip` | 版本、42 个文件哈希、发布说明、发布附件 |
| 自评 | `docs/self-assessment.md` | 评分维度、证据、扣分点、自评 100 |
