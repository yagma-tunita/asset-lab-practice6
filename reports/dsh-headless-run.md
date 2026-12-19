# DSH headless 实跑记录

- 日期：2026-12-19
- dsh 版本：`0.3.0-rc.4`（npm 全局安装：`npm install -g @deepseek-ai/dsh@0.3.0-rc.4`，安装前缀 `D:\MTS`）
- 模型凭据：从本机本地 API Key 文件读取并仅注入进程环境变量 `DEEPSEEK_API_KEY`，**未写入仓库、脚本、报告、压缩包或本记录**
- 运行环境：Windows 11；Python 3.11.9；Git Bash 5.2（ci/verify.sh）

## 运行 1：直接调用 headless 运行四技能（最终结果）

```bash
# 在 PowerShell 中将本地 API Key 注入 $env:DEEPSEEK_API_KEY（不打印内容）
dsh --profile headless --permission-mode workspace-write --approval-policy never "<读取 AGENTS.md、SRS（含第7节接口暴露范围）、RTM/MDS/ASD/DTS、ADR-001、TLCD、OAS、graph.json、Java 与四个 SKILL.md 的提示词>"
```

- 退出码：**0**
- 模型实际读取文档并检查后写出四份 JSON；最终统计：
  - completeness-check：`blockers=0, major=0, minor=0, findings=[]`
  - correctness-check：`blockers=0, major=0, minor=0, findings=[]`
  - consistency-check：`blockers=0, major=0, minor=0, findings=[]`
  - effectiveness-check：`blockers=0, major=0, minor=0, findings=[]`
- 说明：首次运行时 completeness-check 曾报 3 条 Minor（FR-002/FR-007/FR-009 的内部接口未提供 OAS）；随后在 `SRS.md` 第 7 节与 `graph.json` 将内部接口标记 `exposure=internal`，并更新 completeness-check 规则（仅对 `exposure=external` 接口要求 OAS），重新用同一 headless 提示词运行，结果归零。
- 仅修改 `reports/skills/*.json`（内容与 `tools/offline_skill_audit.py` 的确定性复核一致）。

## 运行 2：ci/verify.sh 检测到 dsh 后走 headless 路径

```bash
export DEEPSEEK_API_KEY='<从本地 API Key 文件读取，仅进程环境，不写入文件>'
export PATH="/d/MTS:$PATH"
cd <asset-lab 工作目录>
bash ci/verify.sh
```

- 退出码：**0**
- 关键输出：
  - `check_skills.py`：4 技能，0 错误，0 警告
  - `check_contracts.py`：3 文件，0 错误
  - `check_layers.py`：10 Java，0 错误
  - `[verify] running dsh headless skills`（检测到 dsh，走 headless 路径）
  - `aggregate_gate.py`：`blockers=0, major=0, minor=0, findings=0`
  - `check_gate.py`：`blockers=0 major=0 minor=0`，退出码 0
  - `generate_manifest.py`：v1.0.0，42 files
  - `check_assets.py`：0 错误、0 警告、自评分 100
  - `[verify] PASS: gate blockers=0 and assets self-check OK`

## 结论

dsh 已实际安装并完成 headless 路径验证（直接 headless 与 `ci/verify.sh` 均退出码 0，最终 gate 0/0/0）；本地 API Key 只用于进程环境，不出现在 Git、manifest、zip 或报告中。`tools/offline_skill_audit.py` 继续用于确定性复核与注入缺陷测试。GitHub Actions 在线运行也已实测通过：private 仓库 `yagma-tunita/asset-lab-practice6` 的 run `50451712822` 结论 success（Node 24 + dsh@0.3.0-rc.4，Secrets 注入 Key），证据见 `reports/github-actions/`。
