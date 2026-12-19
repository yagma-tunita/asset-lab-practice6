#!/usr/bin/env bash
set -euo pipefail
python tools/check_skills.py assets/04-skills
dsh --profile headless "读取 AGENTS.md，依次运行 completeness-check、correctness-check、consistency-check、effectiveness-check，把结果写入 reports/skills/*.json"
python tools/aggregate_gate.py --dir reports/skills --out reports/gate.json
python tools/check_gate.py reports/gate.json
python tools/check_assets.py .
