# tools 工具说明

| 文件 | 用途 | 常用命令 |
|---|---|---|
| check_skills.py | 校验四个 SKILL.md 的 frontmatter/name/description/输入/步骤/输出/判定/blockers | `python tools/check_skills.py assets/04-skills` |
| check_contracts.py | 校验 OAS 3.0.3 顶层字段、tags.x-mod-id、x-api-id、2xx/4xx、统一 Error | `python tools/check_contracts.py assets/02-oas` |
| check_layers.py | 校验 Java 四层包名与依赖方向，禁止 Controller 直连 Repository/SQL | `python tools/check_layers.py assets/01-code/src/main/java com.locker` |
| offline_skill_audit.py | 无 DSH 凭据时按四个 SKILL.md 判定规则离线复核并写 reports/skills/*.json | `python tools/offline_skill_audit.py --root . --out reports/skills` |
| aggregate_gate.py | 聚合四份技能 JSON 为 reports/gate.json | `python tools/aggregate_gate.py --dir reports/skills --out reports/gate.json` |
| check_gate.py | 读取 gate.json；Blocker>0 退出 1 | `python tools/check_gate.py reports/gate.json` |
| generate_manifest.py | 生成 release/manifest.json（版本、文件数、SHA256） | `python tools/generate_manifest.py --version v1.0.0` |
| check_assets.py | 检查五层资产、技能、指南、CI、manifest 并自评 | `python tools/check_assets.py .` |

说明：`offline_skill_audit.py` 是本地离线复核工具，不替代 CI 中的 `dsh --profile headless`；`ci/verify.sh` 在检测到 dsh 时优先运行 headless。
