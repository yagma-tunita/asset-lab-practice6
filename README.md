# asset-lab：实践六实验工作区

本工作区用于“技能开发与设计资产归档”实践（2 学时）。

## 目录
- assets/01-code：四层 Java 代码
- assets/02-oas：OAS 3.0.3 契约
- assets/03-kg：知识图谱
- assets/04-skills：四个质量校验技能
- assets/05-prompts：提示词模板
- docs/reuse-guide.md、asset-inventory.md、ci-flow.md
- ci/verify.sh、.github/workflows/design-gate.yml
- tools/：技能检查、门禁聚合、清单、资产自检
- release/：发布清单与说明

## 快速运行
    python tools/check_skills.py assets/04-skills
    python tools/check_assets.py .
