# 03-kg 知识图谱资产层

- 版本：`kg-1.0`（生成日期 2026-11-11）
- 文件：`graph.json`
- 规模：24 个节点、23 条边
- 节点类型：Component（6 个）、Interface（8 个）、Constraint（10 个）
- 关系类型：belongs_to（8）、depends_on（3）、subscribes（7）、constrains（5）

## 索引与追溯

| 节点类型 | 关键 ID | 作用 |
|---|---|---|
| Component | CMP-USER、CMP-CELL、CMP-ORDER、CMP-PAY、CMP-NOTIFY、CMP-LOG | 模块职责、能力与禁止项，rtm 指向 SRS 需求 |
| Interface | IF-USER-AUTH、IF-ORDER-PICKUP/DROPOFF、IF-CELL-STATUS/OPEN、IF-PAY-QUOTE/CHARGE、IF-LOG-QUERY | 接口归属与路径，供 OAS/代码对齐 |
| Constraint | C-ARCH-001～003、C-MOD-001～003、C-CODE-001～004 | 架构/模块/代码约束，constrains 边指向模块 |

## 版本说明

- kg-1.0：从 SRS/RTM/MDS/ASD 与 ADR-001 建立初始图谱；节点 `rtm` 与 `source` 字段可用于需求追溯。
- 变更规则：新增模块/接口/约束必须先更新 graph.json，再更新 OAS/MDS/ASD/RTM 与 manifest；不得只改图谱不改其他层。

## 复用边界

- 可直接复用：节点/边 schema、Component/Interface/Constraint 分层、rtm 追溯字段、depends_on/subscribes/constrains 关系类型。
- 必须替换：CMP-/IF-/C- 编号前缀与领域名称（例如 `CMP-ORDER` → 新领域模块）、scope（order/cell/notify…）、rtm 需求编号、路径与 source。
- 限制：本图谱是静态设计资产，不等价于运行时调用链；graph.json 中的边需与 DTS 保持一致（可由 consistency-check 验证）。
