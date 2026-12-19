# DSH headless 实跑记录

- 日期：2026-12-19
- dsh 版本：`0.3.0-rc.4`（npm 全局安装，`npm install -g @deepseek-ai/dsh@0.3.0-rc.4`，安装前缀 `D:\MTS`）
- 模型凭据：从本机 `C:\Users\22462\Desktop\Nosql.txt` 读取并仅注入进程环境变量 `DEEPSEEK_API_KEY`，**未写入仓库、脚本或本记录**
- 运行环境：Windows 11；Python 3.11.9；Git Bash 5.2（ci/verify.sh）

## 运行 1：直接调用 headless 运行四技能

```bash
# 在 PowerShell 中将本地 API Key 注入 $env:DEEPSEEK_API_KEY（不打印内容）
dsh --profile headless --permission-mode workspace-write --approval-policy never "<要求读取 AGENTS.md、docs/baseline、ADR、TLCD、OAS、graph.json、Java 与四个 SKILL.md，并写入 reports/skills/*.json 的提示词>"
```

- 退出码：**0**
- 模型输出摘要：模型读取基线与四个 SKILL.md，检查后写入四份 JSON；报告统计：
  - completeness-check：blockers=0, major=0, minor=3（IF-PAY-QUOTE/IF-PAY-CHARGE、IF-LOG-QUERY、IF-USER-AUTH 未覆盖于三份 OAS）
  - correctness-check：0/0/0
  - consistency-check：0/0/0
  - effectiveness-check：0/0/0
- 结果与 `tools/offline_skill_audit.py` 的确定性复核一致；仅修改 `reports/skills/*.json`。

## 运行 2：ci/verify.sh 检测到 dsh 后走 headless 路径

```bash
export DEEPSEEK_API_KEY="$(cat /c/Users/22462/Desktop/Nosql.txt | tr -d '\r\n')"   # 仅进程环境，不写入文件
export PATH="/d/MTS:$PATH"
cd /c/Users/22462/Desktop/out/asset-lab
bash ci/verify.sh
```

- 退出码：**0**
- 关键输出：
  - `check_skills.py`：4 技能，0 错误，0 警告
  - `check_contracts.py`：3 文件，0 错误
  - `check_layers.py`：10 Java，0 错误
  - `[verify] running dsh headless skills`（检测到 dsh，走 headless 路径）
  - dsh 按 AGENTS.md 命令运行离线审计器并写出 `reports/skills/*.json`，统计同运行 1
  - `aggregate_gate.py`：blockers=0, major=0, minor=3, findings=3
  - `check_gate.py`：blockers=0 major=0 minor=3，退出码 0
  - `generate_manifest.py`：v1.0.0，42 files
  - `check_assets.py`：0 错误、0 警告、自评分 100
  - `[verify] PASS: gate blockers=0 and assets self-check OK`

## 结论

dsh 已实际安装并完成 headless 路径验证；本地 API Key 只用于进程环境，不出现在 Git、manifest、zip 或报告中。GitHub Actions Runner 仍未实际触发（需在课程仓库配置 Secret 后触发一次）。
