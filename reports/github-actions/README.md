# GitHub Actions 在线运行证据

- 仓库：`yagma-tunita/asset-lab-practice6`（private）
- 仓库地址：https://github.com/yagma-tunita/asset-lab-practice6
- 工作流：`.github/workflows/design-gate.yml`（design-gate）
- 首次运行（失败记录）：run `50451599375`，commit `73ea712`；失败步骤为 `npm install -g @deepseek-ai/dsh`，原因：未锁定版本导致 npm `ETARGET`（`@deepseek-ai/dsh@*` 不能匹配 prerelease 版本），且 Node 22 不满足 dsh 的引擎要求。
- 修复：workflow 改用 `node-version: 24`，并锁定 `npm install -g @deepseek-ai/dsh@0.3.0-rc.4`。
- 成功运行：run `50451712822`，commit `bf71c5144584c5be5eb0ec880dc1192462d7c1b3`（push 触发的 `design-gate`），结论 **success**。
  - 运行页面：https://github.com/yagma-tunita/asset-lab-practice6/actions/runs/50451712822
  - Job：`verify`（ID `155671144070`）结论 success
  - 步骤：checkout success；setup-node 24 success；setup-python 3.11 success；pip pyyaml success；npm install dsh@0.3.0-rc.4 success；`bash ci/verify.sh` success；upload-artifact success
  - 关键日志：`[verify] running dsh headless skills`；gate `blockers=0 major=0 minor=0`；manifest v1.0.0 42 files；check_assets 0 错误/0 警告/自评分 100；`[verify] PASS: gate blockers=0 and assets self-check OK`
- 证据文件：
  - `design-gate-evidence.zip`（GitHub 上传的 artifact：reports/gate.json、reports/skills/*.json、reports/verification-log.md、release/manifest.json）
  - `verify-job-log.txt`（verify job 日志；GitHub 自动对 Secret 做掩码，日志中 `DEEPSEEK_API_KEY: ***` 无明文）
  - `github-actions-run.json`（运行元数据摘要：run_id/head_sha/conclusion 等）
- Secret：通过 GitHub Actions Secrets API 使用仓库公钥加密写入 `DEEPSEEK_API_KEY`；未写入仓库文件、日志或 artifact。

> 说明：仓库保持 private（未公开到公共仓库）；如需教师查看，可在 GitHub 仓库设置中添加 collaborator 或按课程要求改为 public。
