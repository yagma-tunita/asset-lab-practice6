# Release 发布说明：asset-lab v1.0.0

- 版本：`v1.0.0`
- 日期：2026-12-19
- 课程：软件设计与体系结构｜实践六：技能开发与设计资产归档
- 学生：肖扬（软件2412班，202421332045）｜指导教师：尤志宁

## 发布内容

- 五层资产：`assets/01-code`（10 Java + README）、`assets/02-oas`（3 份 OAS 3.0.3 + README）、`assets/03-kg`（24 节点/23 边 + README）、`assets/04-skills`（4 个完整技能 + README）、`assets/05-prompts`（4 个模板 + README）
- 文档与基线：`docs/baseline/`（SRS/RTM/MDS/ASD/DTS）、`docs/adr/ADR-001.md`、`docs/tlcd/constraints.csv`、`docs/asset-inventory.md`、`docs/ci-flow.md`、`docs/reuse-guide.md`、`docs/reuse-walkthrough.md`（走查记录见 reuse-guide 第 8 节）、`docs/self-assessment.md`
- 报告：`reports/skills/{completeness,correctness,consistency,effectiveness}-check.json`、`reports/gate.json`、`reports/injection-test.md`、`reports/verification-log.md`
- 工具与 CI：`tools/` 8 个脚本、`ci/verify.sh`、`.github/workflows/design-gate.yml`
- 发布清单：`release/manifest.json`（由 `tools/generate_manifest.py --version v1.0.0` 生成，共 42 个文件）
- 附件：`release/asset-pack-v1.0.0.zip`（包含 assets、docs、ci、tools、reports、.github/workflows、README/AGENTS 及 release/manifest.json、release/README.md）

## 门禁结果

- `tools/check_skills.py assets/04-skills`：4 技能，0 错误、0 警告
- `tools/check_contracts.py assets/02-oas`：3 份，0 错误
- `tools/check_layers.py assets/01-code/src/main/java com.locker`：10 个 Java 文件，0 错误
- 四技能 JSON：`reports/gate.json` 汇总 `blockers=0, major=0, minor=0, findings=0`（OAS 内部接口按 exposure=internal 边界处理）
- `tools/check_gate.py reports/gate.json`：退出码 0
- `tools/check_assets.py .`：0 错误、0 警告、自评分 100
- 注入缺陷测试：见 `reports/injection-test.md`（DTS 删边→Major；金额规则模糊化→Blocker=1，check_gate 退出 1；恢复后 0）

## 附件与校验

- 附件 `asset-pack-v1.0.0.zip` 含五层资产、docs、ci、tools、reports、workflow 与 release 清单说明；`release/manifest.json` 记录每个文件 SHA256 与字节数。
- 校验方式：解压后执行 `python tools/check_assets.py .` 与 `python tools/check_gate.py reports/gate.json`。
- 安全：仓库/资产/脚本不含 API Key、Token、个人隐私或本地绝对路径；CI Key 通过 GitHub Secrets 注入。

## 变更（相对基线）

1. 四技能由模板补全为可执行规范：frontmatter、输入/步骤/输出/判定、参数化表、JSON schema、读失败 blockers=1、失败保护。
2. 补充基线 `docs/baseline/`（SRS/RTM/MDS/ASD/DTS）、`docs/adr/ADR-001.md`、`docs/tlcd/constraints.csv`，使技能输入可追溯、可运行。
3. 新增工具 `tools/check_contracts.py`、`tools/check_layers.py`、`tools/offline_skill_audit.py`，并补充 01-code/02-oas/03-kg/04-skills/05-prompts 层 README/索引与复用边界。
4. 代码层补充 `CellController`、`NotificationController`，与 OAS operationId 对齐；四层依赖检查通过。
5. 生成四份技能 JSON、`reports/gate.json`、注入缺陷记录、验证日志与自评；manifest 与 zip 发布附件。
6. 完善 `docs/ci-flow.md`、`ci/verify.sh`、workflow（Secrets、artifacts、permissions）；复用指南七节与参数化总表、走查记录补全。
7. 安装 dsh 0.3.0-rc.4 并实际运行 headless 四技能检查（退出码 0），验证 `ci/verify.sh` 在检测到 dsh 时走 headless 路径；推送 public GitHub 仓库并通过 GitHub Actions 在线运行成功（run 50451712822，Node 24 + dsh@0.3.0-rc.4）。
8. 明确 OAS 暴露范围：SRS 第 7 节与 graph.json 标记内部接口 exposure=internal，completeness-check 仅对 exposure=external 接口要求 OAS，最终四技能 findings=0，gate 0/0/0。

## 已知限制

- 已在本机安装 dsh 0.3.0-rc.4 并通过本地 API Key（不写入仓库）实际运行 `dsh --profile headless` 与 `ci/verify.sh`，退出码均为 0；GitHub Actions 在线运行 run `50451712822`（public 仓库 `yagma-tunita/asset-lab-practice6`，commit `bf71c51`）结论 **success**，证据见 `reports/github-actions/`。
- OAS 仅覆盖 order/cell/notification 三份对外核心契约；payment/log/user 内部接口已在图谱/RTM 登记并在 graph.json 标记 exposure=internal（见复用指南第 4.2/7 节），不产生 finding；若需对外暴露须补 OAS 并改 exposure=external。
- 代码为四层骨架，不含生产级 Spring/DB/网关实现；仓库已设为 public（含 tag v1.0.0），未创建 GitHub Release 页面。
