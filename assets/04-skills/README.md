# 04-skills 技能资产层

- 版本：v1.0
- 四个技能（每个目录一个 SKILL.md，frontmatter 仅暴露 name/description，正文按需加载）：

| 技能 | 检查对象 | 输出路径 | 典型阻断 |
|---|---|---|---|
| completeness-check | SRS ↔ RTM/MDS/ASD/OAS/图谱覆盖与章节完整 | `reports/skills/completeness-check.json` | 关键需求无模块/约束/接口、输入缺失 |
| correctness-check | ADR → ASD/MDS/OAS/TLCD 忠实度与可追溯 | `reports/skills/correctness-check.json` | 规则与 ADR 相反、无源规则导致关键偏差 |
| consistency-check | MDS/DTS/OAS/图谱/代码一致性 | `reports/skills/consistency-check.json` | 循环/非法依赖、契约标签缺失、跨层依赖 |
| effectiveness-check | 约束可执行/可判定性 | `reports/skills/effectiveness-check.json` | 金额/安全规则模糊、无 check_method、输入不可读 |

## 输出契约

四份 JSON 固定字段：`skill`、`blockers`、`major`、`minor`、`findings[]`，每个 finding 必填 `id`、`severity`、`artifact`、`evidence`、`suggestion`。任何技能读不到必需文件时必须返回 `blockers>=1`，禁止静默通过。

## 调用策略与参数化

- 目录只暴露名称/描述，正文按需加载；不要把技能正文复制进 AGENTS.md。
- 本地/离线验证：`python tools/offline_skill_audit.py --root . --out reports/skills`（用于无 DSH 凭据的环境复核同一判定规则）。
- DSH headless/CI 调用：`dsh --profile headless "读取 AGENTS.md，依次运行 completeness-check、correctness-check、consistency-check、effectiveness-check，把结果写入 reports/skills/*.json"`。
- 新项目需按各 SKILL.md 的“参数化”表替换 `ROOT/SRS_PATH/RTM_PATH/MDS_PATH/ASD_PATH/DTS_PATH/OAS_DIR/KG_PATH/CODE_DIR/BASE_PACKAGE`，不要保留 locker 示例值。

## 版本与复用边界

- v1.0：四个技能均含 frontmatter、输入/步骤/输出/判定、JSON schema 与失败保护；可复用判定规则与输出协议。
- 必须替换：参数化路径、模块前缀、需求编号正则、代码包名；不得直接沿用 locker 示例 ID 作为新项目 ID。
