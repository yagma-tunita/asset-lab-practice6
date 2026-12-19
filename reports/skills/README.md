# 技能输出目录

四个技能各写一份 JSON：

- completeness-check.json
- correctness-check.json
- consistency-check.json
- effectiveness-check.json

字段：skill、blockers、major、minor、findings[]（id/severity/artifact/evidence/suggestion）。

生成方式：
- CI/DSH：`dsh --profile headless "读取 AGENTS.md，依次运行四个技能，把结果写入 reports/skills/*.json"`；
- 本地无 DSH 凭据：`python tools/offline_skill_audit.py --root . --out reports/skills`（按同一 SKILL.md 规则复核）。

聚合：`python tools/aggregate_gate.py --dir reports/skills --out reports/gate.json --version v1.0.0`；
门禁：`python tools/check_gate.py reports/gate.json`。
