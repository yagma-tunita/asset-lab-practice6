---
name: completeness-check
description: 检查 SRS 需求是否在 MDS/ASD/OAS 中有归属与覆盖，输出缺口清单
---

# 完备性校验

## 输入
- srs/ 或 docs/baseline/ 下的 SRS/RTM
- MDS modules.csv、ASD rules.csv、api/oas/*.yaml
- 可选：reports/asset-inventory.md

## 步骤
1. 读取 SRS 的全部 FR/NFR/BR 编号。
2. 对每个需求检查：是否有负责模块（MDS）、是否有约束（ASD）、是否有接口（OAS）。
3. 检查 ASD/MDS/DTS/OAS 的必备章节是否齐全且非空。
4. 输出 findings：需求 ID、缺失类型、证据、建议。

## 输出
写 reports/skills/completeness-check.json：

    {
      "skill": "completeness-check",
      "blockers": 0,
      "major": 0,
      "minor": 0,
      "findings": [
        {"id": "COMP-001", "severity": "Major", "artifact": "FR-007", "evidence": "MDS 无日志模块", "suggestion": "补模块或说明归属"}
      ]
    }

## 判定
- 需求无模块、无接口、无约束：Major；关键安全/金额需求缺失：Blocker。
- 缺章节：Major；命名不一致：Minor。
- 无法读取文件时 blockers=1，禁止静默通过。
