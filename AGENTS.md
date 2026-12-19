# asset-lab 工作区约定

## 项目信息
- 课程：软件设计与体系结构
- 实验批次：2026-秋
- 工作区：asset-lab

## 本实践目标
把四组质量校验封装为技能，整理五层设计资产，设计 headless+CI 门禁，完成 Release 发布演练与自评。

## 资产规则
- 五层：01-code、02-oas、03-kg、04-skills、05-prompts；每层有索引与版本说明。
- 技能：四个 SKILL.md；目录只暴露名称/描述，正文按需加载。
- 门禁：四个技能输出 reports/skills/*.json；聚合为 gate.json；Blocker>0 阻断。
- 发布：release/manifest.json 记录版本、文件、SHA256；GitHub Release 附件用资产包。

## 命令
    python tools/check_skills.py assets/04-skills
    python tools/check_contracts.py assets/02-oas
    python tools/check_layers.py assets/01-code/src/main/java com.locker
    python tools/offline_skill_audit.py --root . --out reports/skills
    python tools/aggregate_gate.py --dir reports/skills --out reports/gate.json --version v1.0.0
    python tools/check_gate.py reports/gate.json
    python tools/generate_manifest.py --version v1.0.0
    python tools/check_assets.py .

## 禁止
- 禁止把技能正文复制进 AGENTS.md。
- 禁止只改 manifest 不改资产，或反之。
- 禁止在 blockers>0 时发布 Release。
