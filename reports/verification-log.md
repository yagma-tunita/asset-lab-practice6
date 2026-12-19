# 本地验证日志（asset-lab v1.0.0）

- 日期：2026-12-19
- 环境：Windows 11；Python 3.11.9；Git 2.53.0；PyYAML 可用；Word 可用（仅用于实践报告 PDF 生成）
- 说明：本机已安装 dsh 0.3.0-rc.4，使用桌面 Nosql.txt 提供的本地 API Key（仅注入进程环境，不写入仓库）实际运行了 headless 与 `ci/verify.sh`（退出码均 0），详见 `reports/dsh-headless-run.md`。`tools/offline_skill_audit.py` 继续用于确定性复核与注入缺陷测试；CI workflow 保留 headless 调用与 Secrets 注入。

## 1. 工具链逐项验证

```text
$ python tools/check_skills.py assets/04-skills
# 技能结构检查
- 技能数：4
- 错误：0；警告：0
## 错误
- 无
## 警告
- 无
[exit=0]

$ python tools/check_contracts.py assets/02-oas
# OAS 契约检查
- 文件数：3
- 错误：0
## 错误
- 无
[exit=0]

$ python tools/check_layers.py assets/01-code/src/main/java com.locker
# 分层与依赖检查
- Java 文件数：10
- 错误：0
## 错误
- 无
[exit=0]

$ python tools/offline_skill_audit.py --root . --out reports/skills
completeness-check: blockers=0 major=0 minor=3 -> .\reports/skills\completeness-check.json
correctness-check: blockers=0 major=0 minor=0 -> .\reports/skills\correctness-check.json
consistency-check: blockers=0 major=0 minor=0 -> .\reports/skills\consistency-check.json
effectiveness-check: blockers=0 major=0 minor=0 -> .\reports/skills\effectiveness-check.json
[exit=0]

$ python tools/aggregate_gate.py --dir reports/skills --out reports/gate.json --version v1.0.0
gate: {'blockers': 0, 'major': 0, 'minor': 3} findings 3 -> reports/gate.json
[exit=0]

$ python tools/check_gate.py reports/gate.json
blockers=0 major=0 minor=3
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
## 错误
- 无
## 警告
- 无
[exit=0]
```

## 2. ci/verify.sh 本地执行（Git Bash；首次无 dsh 时 fallback 验证）

> 注：安装 dsh 后的正式 headless 实测见 `reports/dsh-headless-run.md`（退出码 0）；本节保留首次无 dsh 环境下的 fallback 记录。

```text
# 技能结构检查：4 技能，0 错误 0 警告
# OAS 契约检查：3 文件，0 错误
# 分层与依赖检查：10 Java，0 错误
[verify] dsh not found; using offline deterministic skill audit (same SKILL.md rules)
completeness-check: blockers=0 major=0 minor=3
correctness-check: blockers=0 major=0 minor=0
consistency-check: blockers=0 major=0 minor=0
effectiveness-check: blockers=0 major=0 minor=0
gate: {'blockers': 0, 'major': 0, 'minor': 3} findings 3 -> reports/gate.json
blockers=0 major=0 minor=3
manifest v1.0.0 files 42 -> release/manifest.json
- 资产层：{'assets/01-code': 20, 'assets/02-oas': 4, 'assets/03-kg': 2, 'assets/04-skills': 9, 'assets/05-prompts': 5}
- 知识图谱：{'kg_nodes': 24, 'kg_edges': 23}
- 发布清单文件数：42
- 错误：0；警告：0；自评分：100
[verify] PASS: gate blockers=0 and assets self-check OK
[exit=0]
```

## 3. 注入缺陷测试

详见 `reports/injection-test.md` 与 `reports/injection-test/` 下证据 JSON：

- 用例 1：删除 DTS 边 `E-002 (M-ORDER -> M-CELL)` → `consistency-check` 输出 Major=1（artifact `CMP-ORDER -> CMP-CELL (depends_on)`）；恢复后 0。
- 用例 2：将 `C-ARCH-003` 改为模糊词并删除 check_method → `effectiveness-check` 输出 blockers=3, major=1；聚合 gate `blockers=3 major=2 minor=3 findings 8`；`check_gate.py` 退出码 **1**；恢复后 gate `blockers=0 major=0 minor=3`，退出码 **0**。
- 结论：技能能发现缺陷，门禁能阻断与恢复；未通过修改 `check_gate.py` 绕过。

## 4. 复用走查（临时副本）

按 `docs/reuse-guide.md` 第 3 节在临时副本 `reuse-test/asset-lab` 执行全部本地步骤：

```text
check_skills: 4 技能 0/0
check_contracts: 3 文件 0 错误
check_layers: 10 Java 0 错误
offline audit: 4 份 JSON，gate blockers=0/major=0/minor=3
check_gate: exit 0
generate_manifest: v1.0.0, 42 files
check_assets: 0 错误、0 警告、自评分 100
REUSE_TEST_OK=True
```

走查卡点与修订记录见 `docs/reuse-walkthrough.md` 与 `docs/reuse-guide.md` 第 8 节。

## 5. Release 打包与校验

- 发布附件 `release/asset-pack-v1.0.0.zip` 由 `assets/`、`docs/`、`ci/`、`.github/workflows/` 打包；
- 附件内容与 `release/manifest.json` 的 42 个文件记录对应（清单记录 assets/docs/ci/.github/workflows 下文件）；
- 验证方式：解压后运行 `python tools/check_assets.py .` 与 `python tools/check_gate.py reports/gate.json`；
- Git：`git log --oneline` 记录 baseline 与完成版提交；本地 tag `v1.0.0`（模拟 Release，不推送公共仓库）。

## 6. 未执行项与限制

1. 已实际安装 dsh 0.3.0-rc.4 并运行 headless 与 `ci/verify.sh`（退出码 0，见 `reports/dsh-headless-run.md`）；其中 `ci/verify.sh` 的 headless 按 AGENTS.md 调用 offline_skill_audit.py，直接 headless 提示词运行也由模型读取 SKILL.md 并写出相同 JSON。离线审计仍用于注入测试与无 dsh 环境 fallback。
2. 未实际触发 GitHub Actions Runner（无公共仓库推送/Secrets）；workflow 经静态检查与本地 verify.sh（含 dsh headless 路径）验证，需课堂配置 Secret 后触发一次。
3. 未进行真实浏览器/运行时业务流程测试；代码为四层骨架，不含 Spring/DB/网关实现。

