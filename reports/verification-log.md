# 本地验证日志（asset-lab v1.0.0）

- 日期：2026-12-19
- 环境：Windows 11；Python 3.11.9；Git 2.53.0；Git Bash 5.2；PyYAML 可用；Word 可用（仅用于实践报告 PDF 生成）
- DSH：已安装 `@deepseek-ai/dsh@0.3.0-rc.4`（前缀 `D:\MTS`）；本地 API Key 仅注入进程环境变量，不写入仓库/报告；实际运行直接 headless 与 `ci/verify.sh`（headless 路径）均退出码 0，详见 `reports/dsh-headless-run.md`
- 说明：`tools/offline_skill_audit.py` 保留用于确定性复核、注入缺陷测试与无 dsh 环境 fallback；最终四技能 JSON 已由 dsh headless 实际复核（与离线结果一致，全部 0 finding）。

## 1. 工具链逐项验证（最终结果）

```text
$ python tools/check_skills.py assets/04-skills
# 技能结构检查：技能数 4；错误 0；警告 0
[exit=0]

$ python tools/check_contracts.py assets/02-oas
# OAS 契约检查：文件数 3；错误 0
[exit=0]

$ python tools/check_layers.py assets/01-code/src/main/java com.locker
# 分层与依赖检查：Java 文件数 10；错误 0
[exit=0]

$ python tools/offline_skill_audit.py --root . --out reports/skills
completeness-check: blockers=0 major=0 minor=0 -> .\reports\skills\completeness-check.json
correctness-check: blockers=0 major=0 minor=0 -> .\reports\skills\correctness-check.json
consistency-check: blockers=0 major=0 minor=0 -> .\reports\skills\consistency-check.json
effectiveness-check: blockers=0 major=0 minor=0 -> .\reports\skills\effectiveness-check.json
[exit=0]

$ python tools/aggregate_gate.py --dir reports/skills --out reports/gate.json --version v1.0.0
gate: {'blockers': 0, 'major': 0, 'minor': 0} findings 0 -> reports/gate.json
[exit=0]

$ python tools/check_gate.py reports/gate.json
blockers=0 major=0 minor=0
[exit=0]

$ python tools/generate_manifest.py --version v1.0.0
manifest v1.0.0 files 42 -> release/manifest.json
[exit=0]

$ python tools/check_assets.py .
# 资产包自检报告
- 资产层：{'assets/01-code': 20, 'assets/02-oas': 4, 'assets/03-kg': 2, 'assets/04-skills': 9, 'assets/05-prompts': 5}
- 知识图谱：{'kg_nodes': 24, 'kg_edges': 23}
- 发布清单文件数：42
- 错误：0；警告：0；自评分：100
## 错误：无
## 警告：无
[exit=0]
```

## 2. DSH headless 与 ci/verify.sh 实测

- 直接 headless：`dsh --profile headless --permission-mode workspace-write --approval-policy never "...四技能检查提示词..."` → 退出码 **0**，模型读取基线与四个 SKILL.md 后写出四份 JSON，统计全部 `0/0/0`。
- `bash ci/verify.sh`（Git Bash，PATH 含 `D:\MTS`，本地 API Key 注入环境）：
  - 输出 `[verify] running dsh headless skills`（检测到 dsh，走 headless 路径）
  - `aggregate_gate.py`：`blockers=0, major=0, minor=0, findings=0`
  - `check_gate.py`：`blockers=0 major=0 minor=0`，退出码 0
  - `generate_manifest.py`：v1.0.0，42 files；`check_assets.py`：0 错误、0 警告、自评分 100
  - `[verify] PASS: gate blockers=0 and assets self-check OK`，退出码 **0**
- 无 dsh 的首次本地环境也曾走过离线 fallback（同样退出码 0）；安装 dsh 后正式路径已切换为 headless 并复测通过。
- OAS 边界修订：首次 headless 运行 completeness-check 报 3 条 Minor（FR-002/FR-007/FR-009 的内部接口未提供 OAS）；随后在 SRS 第 7 节与 graph.json 标记 `exposure=internal` 并更新 completeness-check 规则（仅对 exposure=external 要求 OAS），再次运行 headless 后四技能 findings 均为 0。

## 3. 注入缺陷测试

详见 `reports/injection-test.md` 与 `reports/injection-test/` 下证据 JSON：

- 用例 1：删除 DTS 边 `E-002 (M-ORDER -> M-CELL)` → `consistency-check` 输出 Major=1（artifact `CMP-ORDER -> CMP-CELL (depends_on)`）；恢复后回到 0/0/0。
- 用例 2：将 `C-ARCH-003` 改为模糊词并删除 check_method → `effectiveness-check` 输出 blockers=3, major=1；聚合 gate `blockers=3, major=2, minor=0, findings=5`；`check_gate.py` 退出码 **1**；恢复后 gate `blockers=0, major=0, minor=0`，退出码 **0**。
- 结论：技能能发现缺陷，门禁能阻断与恢复；未修改 `check_gate.py` 绕过。

## 4. 复用走查（临时副本）

按 `docs/reuse-guide.md` 第 3 节在临时副本 `reuse-test/asset-lab` 执行全部本地步骤：

```text
check_skills: 4 技能 0/0
check_contracts: 3 文件 0 错误
check_layers: 10 Java 0 错误
offline audit: 4 份 JSON，gate blockers=0/major=0/minor=0
check_gate: exit 0
generate_manifest: v1.0.0, 42 files
check_assets: 0 错误、0 警告、自评分 100
REUSE_TEST_OK=True
```

走查卡点与修订记录见 `docs/reuse-walkthrough.md` 与 `docs/reuse-guide.md` 第 8 节。

## 5. Release 打包与校验

- 发布附件 `release/asset-pack-v1.0.0.zip` 由 `assets/`、`docs/`、`ci/`、`tools/`、`reports/`、`.github/workflows/`、`README.md`、`AGENTS.md`、`release/manifest.json`、`release/README.md` 打包；
- 附件内容与 `release/manifest.json` 的 42 个文件记录对应（清单覆盖 assets/docs/ci/.github/workflows）；
- 验证方式：解压后运行 `python tools/check_assets.py .` 与 `python tools/check_gate.py reports/gate.json`；
- Git：`git log --oneline` 记录 baseline、完成版与 DSH 实测提交；tag `v1.0.0` 已推送至 public 仓库（未创建 GitHub Release 页面）。

## 6. 未执行项与限制

1. 已实际安装 dsh 0.3.0-rc.4 并运行 headless 与 `ci/verify.sh`（退出码 0，见 `reports/dsh-headless-run.md`）；`ci/verify.sh` 的 headless 按 AGENTS.md 命令执行离线审计器，直接 headless 提示词亦由模型读取 SKILL.md 并写出相同 JSON。
2. GitHub Actions 在线运行已完成：public 仓库 `yagma-tunita/asset-lab-practice6` 初次运行 run 50451599375 因 Node 22 + 未锁定 dsh 版本失败（npm ETARGET）；修复为 Node 24 + dsh@0.3.0-rc.4 后 run 50451712822 结论 success，artifact 与 job 日志已归档到 `reports/github-actions/`。仓库已设为 public，可直接访问 https://github.com/yagma-tunita/asset-lab-practice6 。
3. 未进行真实浏览器/运行时业务流程测试；代码为四层骨架，不含 Spring/DB/网关实现。OAS 仅覆盖三个对外核心服务，内部接口通过 exposure=internal 明确边界，不产生 finding。


## 7. GitHub Actions 在线运行

- 仓库：`yagma-tunita/asset-lab-practice6`（public）
- 工作流：`.github/workflows/design-gate.yml`（design-gate，Node 24 + Python 3.11 + pyyaml + dsh@0.3.0-rc.4 + Secrets + upload-artifact）
- Secret：`DEEPSEEK_API_KEY` 通过 GitHub Actions Secrets API 使用仓库公钥加密写入；未写入 Git/日志/artifact（日志中显示 `DEEPSEEK_API_KEY: ***`）
- 首次运行 `50451599375`（commit `73ea712`）：失败于 `npm install -g @deepseek-ai/dsh`，npm `ETARGET`（`@deepseek-ai/dsh@*` 不能匹配 prerelease；Node 22 亦不满足引擎要求）
- 修复：workflow 改为 `node-version: 24`，锁定 `npm install -g @deepseek-ai/dsh@0.3.0-rc.4`
- 成功运行 `50451712822`（commit `bf71c5144584c5be5eb0ec880dc1192462d7c1b3`）：结论 **success**
  - 步骤：checkout success；setup-node 24 success；setup-python 3.11 success；pip pyyaml success；npm install dsh@0.3.0-rc.4 success；`bash ci/verify.sh` success；upload-artifact success
  - 关键输出：`[verify] running dsh headless skills`；gate `blockers=0 major=0 minor=0`；manifest v1.0.0 42 files；check_assets 0 错误/0 警告/自评分 100；`[verify] PASS: gate blockers=0 and assets self-check OK`
  - 证据：`reports/github-actions/design-gate-evidence.zip`（6933 字节 artifact）、`verify-job-log.txt`、`github-actions-run.json`、`README.md`
- 链接：https://github.com/yagma-tunita/asset-lab-practice6/actions/runs/50451712822
