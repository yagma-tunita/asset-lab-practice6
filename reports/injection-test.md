# 注入缺陷测试记录

- 测试日期：2026-12-19
- 测试目标：验证 consistency-check 与 effectiveness-check 能发现缺陷、check_gate 能阻断与恢复。

## 用例 1：删除 DTS 边 E-002（M-ORDER -> M-CELL）

操作：备份 `docs/baseline/DTS_edges.csv`，删除 `E-002,M-ORDER,M-CELL,depends_on,...` 一行，运行 `python tools/offline_skill_audit.py --root . --out reports/skills_injection_consistency`。

预期：图谱写有 CMP-ORDER depends_on CMP-CELL，DTS 缺边，consistency-check 报 Major。

实际：consistency-check `blockers=0, major=1, minor=0`；输出如下：

```json
{
  "skill": "consistency-check",
  "blockers": 0,
  "major": 1,
  "minor": 0,
  "findings": [
    {
      "id": "CONS-001",
      "severity": "Major",
      "artifact": "CMP-ORDER -> CMP-CELL (depends_on)",
      "evidence": "知识图谱存在模块关系，但 DTS_edges.csv 缺少对应边",
      "suggestion": "恢复 DTS 边或同步图谱并重跑门禁"
    }
  ]
}
```

结论：注入缺陷被 consistency-check 发现（Major finding，artifact 指向缺失的图谱关系）。


## 用例 2：将金额规则 C-ARCH-003 改为模糊词并删除 check_method

操作：备份 `docs/baseline/ASD_rules.csv`，把 C-ARCH-003 的 rule 改为“所有金额计算建议尽量降低复杂度”、check_method 置空；运行离线四技能 → 聚合 → check_gate。

预期：effectiveness-check 报 Blocker（金额关键规则含模糊词/无 check_method），gate blockers=1，check_gate 退出码 1。

实际：effectiveness-check `blockers=3, major=1, minor=0`；JSON 如下：

```json
{
  "skill": "effectiveness-check",
  "blockers": 3,
  "major": 1,
  "minor": 0,
  "findings": [
    {
      "id": "EFF-001",
      "severity": "Blocker",
      "artifact": "C-ARCH-003",
      "evidence": "规则缺少必须/禁止/允许/只能操作词，无法判定",
      "suggestion": "使用明确操作词改写规则"
    },
    {
      "id": "EFF-002",
      "severity": "Blocker",
      "artifact": "C-ARCH-003",
      "evidence": "规则命中模糊词：建议、尽量；原文：所有金额计算建议尽量降低复杂度",
      "suggestion": "删除模糊词并给出可量化/可检查的判定条件"
    },
    {
      "id": "EFF-003",
      "severity": "Blocker",
      "artifact": "C-ARCH-003",
      "evidence": "缺少 check_method",
      "suggestion": "补充静态扫描/正则/CodeGraph/单元测试等可复查方法"
    },
    {
      "id": "EFF-004",
      "severity": "Major",
      "artifact": "C-ARCH-003",
      "evidence": "ASD 与 TLCD 同名规则内容不一致",
      "suggestion": "同步或重新生成 TLCD"
    }
  ]
}
```

聚合输出：`gate: {'blockers': 3, 'major': 2, 'minor': 0} findings 5 -> reports/gate_injection.json`；check_gate 输出：`blockers=3 major=2 minor=0`；check_gate 退出码：**1**。

结论：注入缺陷触发 Blocker，check_gate 按预期以退出码 1 阻断发布。


## 恢复与复测

已恢复 `DTS_edges.csv` 与 `ASD_rules.csv`，重新运行离线四技能/聚合/check_gate：

- 四技能汇总：`completeness-check: blockers=0 major=0 minor=0 -> .\reports/skills\completeness-check.json；correctness-check: blockers=0 major=0 minor=0 -> .\reports/skills\correctness-check.json；consistency-check: blockers=0 major=0 minor=0 -> .\reports/skills\consistency-check.json；effectiveness-check: blockers=0 major=0 minor=0 -> .\reports/skills\effectiveness-check.json`

- 聚合：`gate: {'blockers': 0, 'major': 0, 'minor': 0} findings 0 -> reports/gate.json`
- check_gate：`blockers=0 major=0 minor=0`（退出码 0）

- 恢复后 `reports/gate.json` 为 blockers=0, major=0, minor=0（OAS 边界已按 exposure=internal 规则处理，四技能均无 finding）。

