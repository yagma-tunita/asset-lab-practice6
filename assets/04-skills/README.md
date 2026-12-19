# 四个质量校验技能

| 技能 | 作用 | 输出 |
|---|---|---|
| completeness-check | 需求覆盖/章节完整 | reports/skills/completeness-check.json |
| correctness-check | ADR→ASD/OAS 忠实度 | reports/skills/correctness-check.json |
| consistency-check | MDS/DTS/OAS/代码一致 | reports/skills/consistency-check.json |
| effectiveness-check | 约束可判定 | reports/skills/effectiveness-check.json |

聚合：python tools/aggregate_gate.py --dir reports/skills --out reports/gate.json
