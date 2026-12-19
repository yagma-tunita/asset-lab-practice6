#!/usr/bin/env bash
# 实践六 asset-lab 门禁流水线（本地/CI 通用）
# 说明：CI 环境应安装 dsh 并配置 DEEPSEEK_API_KEY；无 dsh 的本地环境使用 offline_skill_audit.py
# 复核同一判定规则。headless 退出码只表示运行完成，设计结论以 reports/gate.json 为准。
set -uo pipefail

python tools/check_skills.py assets/04-skills || exit $?
python tools/check_contracts.py assets/02-oas || exit $?
python tools/check_layers.py assets/01-code/src/main/java com.locker || exit $?

if command -v dsh >/dev/null 2>&1; then
  echo "[verify] running dsh headless skills"
  dsh --profile headless "读取 AGENTS.md，依次运行 completeness-check、correctness-check、consistency-check、effectiveness-check，把结果写入 reports/skills/*.json" || echo "[verify] dsh exit code non-zero; design conclusion is read from gate.json, not headless exit code"
else
  echo "[verify] dsh not found; using offline deterministic skill audit (same SKILL.md rules)"
  python tools/offline_skill_audit.py --root . --out reports/skills || true
fi

python tools/aggregate_gate.py --dir reports/skills --out reports/gate.json --version v1.0.0
python tools/check_gate.py reports/gate.json
gate_rc=$?
if [ "$gate_rc" -ne 0 ]; then
  echo "[verify] gate blocked (Blocker>0); Release is forbidden"
  exit "$gate_rc"
fi

python tools/generate_manifest.py --version v1.0.0
python tools/check_assets.py . || exit $?
echo "[verify] PASS: gate blockers=0 and assets self-check OK"
