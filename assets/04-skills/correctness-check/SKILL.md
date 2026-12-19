---
name: correctness-check
description: "当需要验证 ASD 规则、MDS 模块边界、OAS 契约是否忠实于 ADR 决策、是否存在无源规则或与决策冲突时使用；读取 ADR 与设计资产并输出统一 JSON 偏差报告。"
---

# 正确性校验（correctness-check）

## 角色与适用范围

本技能检查“设计是否按 ADR 决策落地”：每条 ASD/TLCD 规则应有决策来源，OAS 与 MDS 的路径、模块边界、错误码和约束参数不能与 ADR 相反。它不替代代码单元测试，也不评价业务需求是否完整（由 completeness-check 负责）。

## 参数化

| 变量 | 默认值 | 说明 |
|---|---|---|
| `ROOT` | `.` | 资产包根目录 |
| `ADR_DIR` | `docs/adr` | ADR 目录，文件名 `ADR-*.md` |
| `ASD_PATH` | `docs/baseline/ASD_rules.csv` | 约束规则清单 |
| `MDS_PATH` | `docs/baseline/MDS_modules.csv` | 模块清单 |
| `OAS_DIR` | `assets/02-oas` | OAS 契约目录 |
| `TLCD_PATH` | `docs/tlcd/constraints.csv` | 可选，TLCD 约束清单 |
| `API_PREFIX` | `/api/` | 新项目可替换为 `/api/{new-domain}/` 或企业前缀 |

## 输入

- `docs/adr/ADR-*.md`：至少包含背景、决策（D1/D2/…）、后果与追溯；
- `docs/baseline/ASD_rules.csv`：含 rule_id、level、scope、category、rule、check_method、source；
- `docs/baseline/MDS_modules.csv`：含 module_id、kg_id、name、scope、responsibility、source；
- `assets/02-oas/*.yaml`：OpenAPI 3.0.3 契约；
- 可选 `docs/tlcd/constraints.csv`（若存在需与 ASD 决策一致）。

## 步骤

1. **读取 ADR 与解析决策**：读取全部 `ADR-*.md`，提取决策条款（逐条 D1/D2/… 或“决策”章节要点），收集决策关键词（如分层单向依赖、事件总线异步、BigDecimal、日志只追加、三重错误码、24 小时取件码、回调幂等）。
2. **检查规则溯源**：逐行读取 ASD/TLCD；`source` 必须指向存在的 ADR 编号（如 `ADR-001`）或 SRS 基线；来源为空或指向不存在的 ADR/SRS 时记为 Major（无源规则）。
3. **检查冲突**：规则文本不得与 ADR 决策相反（例如 ADR 要求异步却写同步调用、要求 BigDecimal 却允许 double、要求单向依赖却允许 Controller 直连 Repository、允许修改日志等），发现时记为 Blocker；规则参数丢失（版本、时限、金额精度、错误码格式）记为 Major。
4. **检查 OAS 与 ADR/OAS 规范一致**：每份 OAS 的 `tags[].x-mod-id` 必须存在于 MDS 的 `module_id`（或映射表）；路径必须以 `API_PREFIX` 开头；至少包含 200 与一个 4xx 响应；错误响应引用统一 `Error` schema；缺失或偏离记为 Major；契约与 ADR 相反（如删除错误码、改变错误响应结构）记为 Blocker。
5. **检查 MDS 边界**：MDS 每个模块必须声明 responsibility 与非空 scope；模块职责不得与 ADR 中的禁止项冲突（例如通知模块负责同步发短信、订单模块直接管格口表）；冲突记为 Major/Blocker。
6. **检查 TLCD 一致性**：若存在 `docs/tlcd/constraints.csv`，其 constraint_id 集合应与 ASD rules 对齐；TLCD 新增但 ASD 缺失的冲突项记为 Major，并在 suggestion 指明回写 ASD。
7. **输出 findings**：每条含 `id`（CORR-xxx）、severity、artifact、evidence、suggestion；按 Blocker→Major→Minor 排序后写 `reports/skills/correctness-check.json`。

## 输出

```json
{
  "skill": "correctness-check",
  "blockers": 0,
  "major": 0,
  "minor": 0,
  "findings": []
}
```

若发现偏差，findings 必须给出可复核证据，例如：

```json
{
  "skill": "correctness-check",
  "blockers": 1,
  "major": 1,
  "minor": 0,
  "findings": [
    {"id": "CORR-001", "severity": "Blocker", "artifact": "C-ARCH-002", "evidence": "ADR-001 D2 要求通知异步，但 ASD 规则允许 Service 同步调用短信网关", "suggestion": "将规则改为必须通过事件总线异步发送，并补充 check_method"},
    {"id": "CORR-002", "severity": "Major", "artifact": "C-MOD-999", "evidence": "rule source 为空，无法追溯到 ADR/SRS", "suggestion": "补充 ADR-001 决策编号或删除无源规则"}
  ]
}
```

读不到 ADR/ASD/OAS 等必需文件时必须输出 `blockers: 1`，禁止静默通过。

## 判定

- **Blocker**：规则与 ADR 决策相反；关键约束（通知异步、金额精度、分层/模块边界、日志只追加）被违反；必需输入不可读取。
- **Major**：无源规则、ADR/SRS 引用失效、OAS 路径前缀/错误响应/模块标签缺失、MDS 边界职责缺失、参数丢失。
- **Minor**：措辞可优化、说明文档索引缺失不影响判定。
- **通过条件**：`blockers == 0`；每条规则来源可追溯；OAS 与 MDS 均通过结构与边界检查；findings 字段完整。
- **失败保护**：任何解析异常或必需输入缺失返回 `blockers>=1`。
