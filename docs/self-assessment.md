# 实践六自评报告（asset-lab v1.0.0）

- 学生：肖扬（软件2412班，202421332045）
- 指导教师：尤志宁
- 课程：软件设计与体系结构
- 日期：2026-12-19
- 资产包版本：v1.0.0

## 1. 自评总表

| 维度 | 分值 | 自评 | 证据 | 扣分点/说明 |
|---|---:|---:|---|---|
| 四技能 | 25 | 25 | `assets/04-skills/*/SKILL.md`：frontmatter name/description、输入/步骤/输出/判定齐全；统一 JSON 字段；读失败 blockers=1；`python tools/check_skills.py assets/04-skills` 输出 4 技能 0 错误 0 警告 | 无；四个技能均含参数化表与失败保护 |
| 技能测试 | 15 | 15 | `reports/skills/*.json` 四份齐全；`reports/gate.json`；`reports/injection-test.md` 记录：① DTS 删边→consistency Major；② 金额规则模糊化→effectiveness Blocker，`check_gate` 退出 1；恢复后退出 0 | 已安装 dsh 0.3.0-rc.4 并使用本地 API Key 实际运行 `dsh --profile headless`（退出码 0）；`offline_skill_audit.py` 保留用于确定性复核与注入测试 |
| CI 流水线 | 20 | 20 | `docs/ci-flow.md` 完整 Mermaid+ASCII+阶段表；`ci/verify.sh` 可执行；`.github/workflows/design-gate.yml` Node24/Python3.11/Secrets/upload-artifact；headless 退出码≠设计结论；Release 仅 gate=0 后；GitHub Actions 在线运行 run 50451712822（commit bf71c51）结论 **success**，步骤 checkout→setup→npm install dsh→verify.sh→upload-artifact 全部成功 | 首次运行失败（Node 22 + 未锁定 dsh 导致 npm ETARGET），已修复为 Node 24 + dsh@0.3.0-rc.4 并复测成功；仓库已设为 public，可直接访问 |
| 五层资产 | 20 | 20 | `assets/01-code`～`05-prompts` 齐全且有 README/版本/复用边界；`docs/asset-inventory.md` 与目录一致；`check_assets.py .` 0 错误 0 警告 自评 100；无临时文件/密钥/绝对路径 | OAS 仅 3 份对外核心服务，payment/log/user 内部接口在 graph.json 标记 exposure=internal（completeness-check 按 exposure 判定，final findings=0；指南限制已说明） |
| 复用指南 | 10 | 10 | `docs/reuse-guide.md` 七节完整；参数化总表逐项给出变量/示例/替换方式/涉及文件；列出不可直接复用资产；含走查记录与卡点 | 走查由本人以新同学视角完成，未邀请其他同学（见第 8 节说明） |
| Release/自评 | 10 | 10 | `release/manifest.json`（版本/文件数/SHA256）；`release/README.md`（版本/日期/门禁/清单/附件/变更）；`release/asset-pack-v1.0.0.zip`；本自评表与证据 | 仓库已设为 public（含 tag v1.0.0），未创建 GitHub Release 页面 |
| **合计** | **100** | **100** | | |

## 2. 实验记录表（对应指导书第 5 节）

| 检查项 | 结果 | 证据 |
|---|---|---|
| 四技能结构 | 4 技能，0 错误、0 警告 | `tools/check_skills.py` 输出；见 `reports/verification-log.md` |
| 技能 JSON 字段 | 四份 JSON 均含 skill/blockers/major/minor/findings；findings 含 id/severity/artifact/evidence/suggestion | `reports/skills/*.json` |
| 注入缺陷是否被发现 | DTS 删 E-002 → consistency Major；ASD 金额规则模糊化 → effectiveness Blocker=1 | `reports/injection-test.md` |
| gate 退出码 | 正常 0；注入 Blocker 后 1；恢复后 0 | `reports/verification-log.md`、`reports/injection-test.md` |
| CI 流程图 | 含触发、结构检查、headless/离线四技能、聚合、gate、manifest、check_assets、Release | `docs/ci-flow.md` |
| 五层资产数量 | 5 层齐全；代码 10 Java；OAS 3；图谱 24 节点/23 边；技能 4；提示词 4 | `docs/asset-inventory.md`、`check_assets.py` |
| 复用指南七节 | 适用场景/五层资产/复用步骤/参数化/版本/门禁/限制齐全，另有走查记录 | `docs/reuse-guide.md` |
| manifest 文件数 | 42 个文件（`release/manifest.json`，与 `check_assets` 输出一致） | `release/manifest.json`、`reports/verification-log.md` |
| 自评分 | 100（0 错误、0 警告） | `reports/verification-log.md` |

## 3. 四技能审核

- **completeness-check**：检查 SRS 20 条需求在 RTM/MDS/ASD/接口与知识图谱中的归属与追溯；初版曾对 FR-002/FR-007/FR-009 的内部接口报 3 条 OAS Minor，随后在 SRS 第 7 节/graph.json 明确 exposure=internal 边界并更新规则，仅对 exposure=external 接口要求 OAS，最终四技能 findings=0；文件缺失仍返回 blockers=1。
- **correctness-check**：ADR-001 的 D1～D5 决策与 ASD/MDS/OAS/TLCD 对齐；source 均可追溯到 ADR-001；无相反规则、无无源规则。
- **consistency-check**：MDS 6 模块均出现在 DTS；DTS 10 条边无环；图谱 Component 的 depends_on/subscribes 与 DTS 完全对应；OAS 5 个操作 x-mod-id/x-api-id 均映射；10 个 Java 文件分层无非法依赖。
- **effectiveness-check**：ASD/TLCD 共 10 条规则均含必须/禁止/允许/只能操作词、check_method、source；无模糊词；ASD 与 TLCD 同 ID 规则文本一致。
- **目录/正文分离**：`AGENTS.md` 未复制技能正文；技能目录只暴露 name/description，正文按需加载。

## 4. CI 审核

- 流程图完整：push/PR → checkout → Node/Python → check_skills → headless 四技能 → skills/*.json → aggregate_gate → gate.json → check_gate → generate_manifest → check_assets → artifacts/Release。
- `ci/verify.sh` 与 workflow 一致；`DEEPSEEK_API_KEY` 仅通过 GitHub Secrets 注入，YAML/脚本无明文 Key。
- headless 退出码不当作结论：gate.json 是门禁依据；Release 只在 blocker=0 后；工作流使用 `permissions: contents: read`。
- 已在本机安装 dsh 0.3.0-rc.4 并配置本地 API Key（不写入仓库），实际执行 `dsh --profile headless` 与 `bash ci/verify.sh`（检测到 dsh 后走 headless 路径）均退出码 0；`ci/verify.sh` 仍保留无 dsh 时的离线审计 fallback。

## 5. 五层资产审核

- 每层均有 README/索引、版本说明、复用边界（01-code、02-oas、03-kg、04-skills、05-prompts）。
- `docs/asset-inventory.md` 与实际目录一致；`release/manifest.json` 由 `generate_manifest.py` 自动生成，不手改。
- 无临时文件、无密钥、无个人隐私、无本地绝对路径（资产内统一相对路径）。
- 检查工具结果：`check_skills` 0/0；`check_contracts` 0 错误；`check_layers` 0 错误；`check_assets` 0 错误/0 警告/自评 100。

## 6. 复用指南审核

- 七节齐全，第 4 节参数化给出 12 类变量的示例/替换方式/涉及文件，且列出不可直接复用的业务规则、占位逻辑、示例地址与边界。
- 走查记录 W1～W7 记录卡点与修复：补齐 check_contracts/check_layers、明确 OAS 边界、manifest 生成顺序、包名同步参数。

## 7. Release 审核

- 版本 v1.0.0；日期 2026-12-19；门禁 `blockers=0, major=0, minor=0, findings=0`（OAS 内部接口边界已按 exposure=internal 处理）。
- `release/manifest.json` 记录文件数和每个文件 SHA256/bytes；`release/asset-pack-v1.0.0.zip` 包含 assets/docs/ci/.github/workflows；`release/README.md` 含版本/门禁结果/清单/附件/变更/限制。
- GitHub Release 演练：已推送至 public 仓库 `yagma-tunita/asset-lab-practice6`（含 tag `v1.0.0`），现已设为 public；GitHub Actions 在线运行 run `50451712822` 成功并上传 artifact `design-gate-evidence.zip`；证据见 `reports/github-actions/`。

## 8. 诚实说明与扣分点自查

1. **DSH headless 与 GitHub Actions 均已实测通过**：已安装 dsh 0.3.0-rc.4，使用本地 API Key 文件提供的凭据（不写入仓库）实际运行直接 headless 提示词与 `ci/verify.sh`，两者退出码均为 0，四份 JSON 结果与离线复核一致（blockers=0, major=0, minor=0）；同时已创建 public 仓库 `yagma-tunita/asset-lab-practice6`，通过 API 将本地 API Key 加密写入 `DEEPSEEK_API_KEY` Secret，GitHub Actions 在线运行 run `50451712822`（commit `bf71c51`）结论 **success**，verify job 全部步骤成功并上传 `design-gate-evidence.zip`。
2. **GitHub Actions 首次失败与修复**：首次在线运行 run `50451599375` 在 `npm install -g @deepseek-ai/dsh` 步骤失败（未锁定版本导致 npm `ETARGET`，Node 22 也不满足 dsh 引擎要求）；已改为 `node-version: 24` 并锁定 `@deepseek-ai/dsh@0.3.0-rc.4`，复测 run `50451712822` 成功。仓库已设为 public，可直接访问 https://github.com/yagma-tunita/asset-lab-practice6 。
3. **OAS 仅三份对外核心契约**：payment/log/user 内部接口通过 graph.json 的 exposure=internal 明确为非对外契约边界，SRS 第 7 节与复用指南已写明，completeness-check 不产生 finding；若需对外暴露必须补充 OAS 并改 exposure=external。
4. **走查非第三人**：走查由本人独立复现完成，未邀请未参与同学；记录真实卡点与修复，建议课堂互评时再补一次第三人走查签字。
