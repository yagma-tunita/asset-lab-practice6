# asset-lab：实践六实验工作区（已完成版 v1.0.0）

本工作区用于“技能开发与设计资产归档”实践（2 学时），现已完成四技能封装、技能测试、headless+CI 门禁、五层资产整理、复用指南、Release 发布与自评。

- 学生：肖扬（软件2412班，202421332045）
- 指导教师：尤志宁
- 课程：软件设计与体系结构
- 日期：2026-12-19

## 目录

- `assets/01-code`：四层 Java 代码（10 个 Java + README）
- `assets/02-oas`：OAS 3.0.3 契约（3 份 + README）
- `assets/03-kg`：知识图谱 graph.json（24 节点/23 边 + README）
- `assets/04-skills`：四个质量校验技能（完整 SKILL.md + README）
- `assets/05-prompts`：提示词模板（4 个 + README）
- `docs/baseline`：SRS/RTM/MDS/ASD/DTS 基线
- `docs/adr`、`docs/tlcd`：ADR-001 决策与 TLCD 约束
- `docs/reuse-guide.md`、`docs/asset-inventory.md`、`docs/ci-flow.md`、`docs/self-assessment.md`
- `ci/verify.sh`、`.github/workflows/design-gate.yml`
- `tools/`：技能检查、契约/分层检查、离线审计、门禁聚合、manifest、资产自检
- `reports/`：四技能 JSON、gate.json、注入缺陷测试、验证日志
- `release/`：manifest.json、README.md、asset-pack-v1.0.0.zip

## 快速运行

```bash
python tools/check_skills.py assets/04-skills
python tools/check_contracts.py assets/02-oas
python tools/check_layers.py assets/01-code/src/main/java com.locker
python tools/offline_skill_audit.py --root . --out reports/skills
python tools/aggregate_gate.py --dir reports/skills --out reports/gate.json
python tools/check_gate.py reports/gate.json
python tools/generate_manifest.py --version v1.0.0
python tools/check_assets.py .
```

有 `dsh` 与 `DEEPSEEK_API_KEY` 时，可用 `dsh --profile headless ...` 或直接执行 `bash ci/verify.sh`。详见 `docs/ci-flow.md`、`docs/reuse-guide.md`。
