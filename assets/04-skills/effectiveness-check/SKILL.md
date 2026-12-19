---
name: effectiveness-check
description: "当需要检查 ASD/TLCD 约束是否可执行、可判定，识别模糊词、缺失操作词/check_method/source 或无法自动验证的规则时使用；输出统一 JSON 报告。"
---

# 有效性校验（effectiveness-check）

## 角色与适用范围

本技能评估“约束是否真的能被检查”：每条规则必须有明确 ID、操作词（必须/禁止/允许/只能）、检查方法（check_method）和来源（source），且不得使用无法判定的模糊词。它不评价架构决策本身是否正确（correctness-check 负责），也不检查模块依赖结构（consistency-check 负责）。

## 参数化

| 变量 | 默认值 | 说明 |
|---|---|---|
| `ROOT` | `.` | 资产包根目录 |
| `ASD_PATH` | `docs/baseline/ASD_rules.csv` | ASD 规则文件 |
| `TLCD_PATH` | `docs/tlcd/constraints.csv` | TLCD 约束文件（如存在则同时检查） |
| `REQUIRED_FIELDS` | `rule_id,level,scope,category,rule,check_method,source` | 必填列 |
| `VAGUE_WORDS` | `建议,尽量,一般情况,酌情,适当,尽可能` | 模糊词黑名单 |
| `CRITICAL_SCOPES` | `M-PAY,global` | 涉及金额/安全的关键作用域，模糊或不可判定时升级为 Blocker |

## 输入

- `docs/baseline/ASD_rules.csv`：必须含 `rule_id,level,scope,category,rule,check_method,source`；
- `docs/tlcd/constraints.csv`（可选）：含 `constraint_id,level,service,category,rule,check_method,source`；
- 可选：`docs/baseline/SRS.md` 用于确认金额/安全/权限关键词。

## 步骤

1. **读取与表头校验**：读取 ASD（以及存在的 TLCD）；文件不存在或无法解析时输出 `blockers=1`（EFF-READ-xxx），禁止静默通过；列缺失则记为 Major。
2. **逐条完整性检查**：对每一行检查 `rule_id`、`rule`、`check_method`、`source` 均非空；缺失 `rule_id` 记为 Major；缺失 `check_method`/`source` 记为 Major；规则为空记为 Major。
3. **操作词检查**：`rule` 必须包含 `必须/禁止/允许/只能` 中至少一个可判定操作词；不含操作词（如仅陈述“高可用”“性能良好”）记为 Major；若同时属于关键范围则记为 Blocker。
4. **模糊词扫描**：扫描 `VAGUE_WORDS`（建议、尽量、一般情况、酌情、适当、尽可能）及近义表述（如“酌情处理”“适当调整”）；命中后即使有 check_method 也记为 Major；若该规则涉及金额、支付、权限、安全（scope=M-PAY、rule_id 以 C-ARCH-003/C-CODE-004 开头、或 rule 含金额/支付/安全/权限关键词），升级为 Blocker。
5. **可判定性评估**：`check_method` 不能只是“人工确认/评审”而不给判定标准；必须包含可操作依据（正则、静态扫描、CodeGraph/ArchUnit、单元测试、重放测试、SQL 审计等可复查手段）；过于笼统的 check_method（如“人工检查”且无标准）记为 Major；无法自动或人工判定的安全/金额规则记为 Blocker。
6. **一致性补充**：ASD 与 TLCD 中出现相同 constraint_id 时，检查 rule/check_method/source 是否一致；不一致记为 Major；TLCD 多出的规则记为 Minor（提示回写 ASD）。
7. **输出 findings**：每条含 `id`（EFF-xxx）、severity、artifact（规则 ID）、evidence（原文/缺失项）、suggestion（具体改写建议或补充的 check_method）；写入 `reports/skills/effectiveness-check.json`。

## 输出

```json
{
  "skill": "effectiveness-check",
  "blockers": 0,
  "major": 0,
  "minor": 0,
  "findings": []
}
```

示例 finding：

```json
{
  "skill": "effectiveness-check",
  "blockers": 1,
  "major": 0,
  "minor": 0,
  "findings": [
    {"id": "EFF-001", "severity": "Blocker", "artifact": "C-ARCH-003", "evidence": "金额规则使用模糊词“尽量”且 check_method 为空，无法判定", "suggestion": "改写为“所有金额计算必须使用 BigDecimal，禁止 double/float”，check_method 填“静态扫描金额字段与算术运算类型”"}
  ]
}
```

## 判定

- **Blocker**：涉及金额、支付、安全、权限的规则使用模糊词/无 check_method/不可判定；必需输入不可读取；规则自相矛盾导致无法执行。
- **Major**：一般规则含模糊词、缺操作词、缺 check_method/source、check_method 笼统、ASD 与 TLCD 不一致。
- **Minor**：同义命名、字段顺序、TLCD 独有提示等不影响判定的改进。
- **通过条件**：`blockers == 0`；每条规则可追溯到 source，check_method 明确，无模糊词；findings 字段完整且数量与统计一致。
- **失败保护**：文件读不到/解析失败/表头缺失时必须 `blockers>=1`。
