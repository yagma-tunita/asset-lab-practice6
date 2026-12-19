---
name: completeness-check
description: "当需要检查 SRS 的 FR/NFR/BR 需求是否在 MDS 模块、ASD 约束、OAS 接口与知识图谱中有归属、覆盖和追溯关系，或检查必备章节是否齐全时使用；读取基线资产并输出统一 JSON 缺口报告。"
---

# 完备性校验（completeness-check）

## 角色与适用范围

本技能用于设计资产进入门禁前的“需求—模块—约束—接口—图谱”覆盖检查。它回答三个问题：每条需求是否有负责模块、是否有关联约束或接口、必备设计文档章节是否齐全。适用于实践六 asset-lab 及按复用指南替换变量后的新项目；不用于验证运行时性能或判断实现代码正确性（分别由其他技能/测试负责）。

## 参数化

执行前按新项目替换以下变量，不要保留 locker 示例路径：

| 变量 | 默认值 | 说明 |
|---|---|---|
| `ROOT` | `.` | 资产包根目录 |
| `SRS_PATH` | `docs/baseline/SRS.md` | 需求规格基线 |
| `RTM_PATH` | `docs/baseline/RTM.csv` | 需求追溯矩阵 |
| `MDS_PATH` | `docs/baseline/MDS_modules.csv` | 模块清单 |
| `ASD_PATH` | `docs/baseline/ASD_rules.csv` | 约束规则清单 |
| `OAS_DIR` | `assets/02-oas` | OAS 契约目录 |
| `KG_PATH` | `assets/03-kg/graph.json` | 知识图谱 |
| `MODULE_PREFIX` | `M-` | 模块编号前缀（新项目可改为 `M-NEW-`） |
| `REQ_PATTERN` | `^(FR|NFR|BR)-[0-9]{3}$` | 需求编号正则 |

## 输入

- `docs/baseline/SRS.md`：包含功能需求 FR、非功能需求 NFR、业务规则 BR 及章节结构；
- `docs/baseline/RTM.csv`：每行至少含 `req_id,type,module_id,constraint_ids,interface_ids,source`；
- `docs/baseline/MDS_modules.csv`：每行至少含 `module_id,kg_id,name,scope,responsibility,source`；
- `docs/baseline/ASD_rules.csv`：每行至少含 `rule_id,level,scope,category,rule,check_method,source`；
- `assets/02-oas/*.yaml`：OAS 3.0.3 契约，`paths` 非空，且含 tags/x-mod-id；
- `assets/03-kg/graph.json`：节点 `nodes[]`（Component/Interface/Constraint）与边 `edges[]`，节点可含 `rtm[]`；
- 可选：`docs/asset-inventory.md` 与各层 README/索引。

## 步骤

1. **读取与存在性检查**：按参数化路径读取 SRS、RTM、MDS、ASD、OAS 目录、graph.json；任一必需文件不存在、为空或 YAML/JSON 解析失败时，立即记录 `blockers=1` 的 READ-xxx finding，并停止声称通过。
2. **提取需求基线**：从 SRS 中按 `REQ_PATTERN` 提取全部 FR/NFR/BR 编号，去重并排序；若某类需求数量为 0，记为 Major（需求基线为空）。
3. **检查需求归属**：
   - 每个需求必须在 RTM 中存在一行；缺失记为 Major；
   - RTM 的 `module_id` 必须是 `global` 或 MDS 中存在的模块；FR 的模块不能是 `global`；不合法记为 Major；
   - 统计每个模块的 RTM 覆盖数，输出到 evidence/报告摘要（不单独产生 finding）。
4. **检查约束覆盖**：拆分 RTM 的 `constraint_ids`（分号分隔），每个 ID 必须能在 ASD 或 graph.json 的 Constraint 节点中找到；缺失记为 Major；若需求为关键安全/金额类（`type=FR` 且含 `支付/金额/权限/安全` 关键词）且无任何约束，记为 Blocker。
5. **检查接口覆盖**：拆分 RTM 的 `interface_ids`，每个 ID 必须能在 graph.json 的 Interface 节点中找到；缺失记为 Major。对于 graph.json 中 `exposure=external`（或未标注 exposure，默认 external）的接口，若 RTM 有该接口但 `assets/02-oas` 没有对应契约覆盖，记为 Minor，并建议补充 OAS 或在复用指南中声明。对于 `exposure=internal` 的内部接口（如支付/日志/用户认证中不对外暴露的接口），在知识图谱与 RTM 中登记即可，不要求 OAS，不产生 finding；若需要在外部暴露，应将其 exposure 改为 external 并补充 OAS 后重新运行门禁。
6. **检查章节与索引完整性**：SRS 必须包含“功能需求/非功能需求/业务规则”章节；MDS/ASD/DTS 表头字段齐全；每份 OAS 必须含 `paths` 且非空；若缺失记为 Major；文件编码/空文件问题记为 Blocker（读取失败）。
7. **生成 findings**：每条 finding 必须含 `id`（COMP-xxx）、`severity`（Blocker/Major/Minor）、`artifact`（需求/文件/模块 ID）、`evidence`（具体缺失证据）、`suggestion`（可执行修复建议）；按严重度排序。
8. **输出与复核**：写入 `reports/skills/completeness-check.json`；统计 blockers/major/minor 数量，确保与 findings 条数一致；不得修改被检查资产。

## 输出

统一输出 JSON，字段固定为 `skill/blockers/major/minor/findings`；写文件 `reports/skills/completeness-check.json`：

```json
{
  "skill": "completeness-check",
  "blockers": 0,
  "major": 0,
  "minor": 1,
  "findings": [
    {
      "id": "COMP-001",
      "severity": "Minor",
      "artifact": "IF-ORDER-EXT-X",
      "evidence": "graph.json 中该接口 exposure=external，但 assets/02-oas 缺少对应路径契约",
      "suggestion": "在对应 OAS 文件中补充路径与方法，或将该接口改为 internal 并在复用指南声明边界"
    }
  ]
}
```

读不到必需文件时必须输出 `blockers: 1`，例如：

```json
{
  "skill": "completeness-check",
  "blockers": 1,
  "major": 0,
  "minor": 0,
  "findings": [
    {"id": "COMP-READ-001", "severity": "Blocker", "artifact": "docs/baseline/SRS.md", "evidence": "文件不存在或无法读取", "suggestion": "补齐基线文件后重新运行，禁止静默通过"}
  ]
}
```

## 判定

- **Blocker**：需求基线/必需输入不可读取；或关键安全、权限、金额需求无模块/无约束/无接口且无法追溯；或出现会导致门禁失效的结构缺失。Blockers>0 时门禁必须阻断。
- **Major**：一般需求无 RTM 行、无模块归属、约束 ID 不在 ASD/图谱中、接口 ID 不在图谱中、OAS paths 为空、章节/表头缺失；Major 需修复或由 ADR 明确接受。
- **Minor**：非核心服务（如未纳入三份 OAS 的支付 API）边界说明、命名不一致、索引/说明可优化；Minor 不阻断发布，但必须记录在 `reports/gate.json` 与自评报告。
- **通过条件**：`blockers == 0`；所有 findings 的 artifact/evidence/suggestion 非空；输出 JSON 可被 `tools/aggregate_gate.py` 解析。
- **失败保护**：文件读不到、解析异常、字段缺失或数量与 findings 不一致时，必须返回 `blockers>=1`，禁止返回全 0 静默通过。
