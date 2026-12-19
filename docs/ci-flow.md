# headless + CI 校验流水线（asset-lab v1.0.0）

## 1. 设计目标

把“技能发现设计问题”变成可阻断、可复现、可追溯的工程门禁：

- **技能层**负责找问题：四个 `SKILL.md` 输出统一 JSON 到 `reports/skills/`；
- **聚合层**负责统一口径：`aggregate_gate.py` 汇总 blockers/major/minor 与 findings 为 `reports/gate.json`；
- **门禁层**负责退出码：`check_gate.py` 在 `Blocker>0` 时退出 1，阻止合并/发布；
- **资产层**负责可发布性：`generate_manifest.py` + `check_assets.py` 校验五层资产、复用指南、CI 与清单；
- **Release** 仅在门禁通过（Blocker=0）且资产自检 0 错误后创建。

## 2. 流程图

```mermaid
flowchart LR
  A[push / pull_request / workflow_dispatch] --> B[checkout 仓库]
  B --> C[setup Node 24 + Python 3.11]
  C --> D[pip install pyyaml; npm install -g @deepseek-ai/dsh@0.3.0-rc.4]
  D --> E[check_skills.py 四技能结构检查]
  E --> F[headless 运行四技能: completeness / correctness / consistency / effectiveness]
  F --> G[reports/skills/*.json]
  G --> H[aggregate_gate.py]
  H --> I[reports/gate.json]
  I --> J{check_gate.py}
  J -- Blocker > 0 --> K[失败：阻断合并 / 禁止 Release]
  J -- Blocker = 0 --> L[generate_manifest.py --version vX.Y.Z]
  L --> M[check_assets.py 五层资产与指南自检]
  M -- 错误 > 0 --> K
  M -- 错误 = 0 --> N[upload-artifact: gate.json / manifest / reports]
  N --> O[Release 附件 asset-pack-vX.Y.Z.zip]
```

> 说明：上图与 `ci/verify.sh`、`.github/workflows/design-gate.yml` 保持一致。Mermaid 在 GitHub 中渲染；ASCII 版本见下。

```text
push/PR ──▶ checkout ──▶ node22/python3.11 ──▶ check_skills
   └─▶ headless 运行四技能 ──▶ reports/skills/*.json
         └─▶ aggregate_gate.py ──▶ reports/gate.json
               └─▶ check_gate.py ──▶ (blockers>0) 失败阻断
                                   └─(blockers=0) generate_manifest.py
                                         └─▶ check_assets.py ──▶ (errors>0) 失败
                                                                   └─(0 error) ─▶ artifacts / Release zip
```

## 3. 阶段、输入、输出与失败条件

| 阶段 | 输入 | 命令/动作 | 输出 | 失败条件与处理 |
|---|---|---|---|---|
| 1 结构检查 | `assets/04-skills/*/SKILL.md` | `python tools/check_skills.py assets/04-skills` | 4 技能 0 错误 0 警告的终端输出 | 缺 frontmatter/name 不一致/缺章节 → 退出 1，修正技能 |
| 2 契约与代码结构（可选辅助） | `assets/02-oas`、`assets/01-code` | `python tools/check_contracts.py`、`python tools/check_layers.py` | OAS/分层错误计数 | 错误>0 → 修正后重跑，作为资产质量前置检查 |
| 3 headless 运行四技能 | `AGENTS.md`、`assets/`、`docs/` | `dsh --profile headless "读取 AGENTS.md，依次运行 ... 写入 reports/skills/*.json"` | `reports/skills/*.json` | headless 退出码只表示运行状态，**设计结论以 gate.json 为准**；无 DSH 凭据的本地环境使用 `tools/offline_skill_audit.py` 复核同一规则 |
| 4 聚合门禁 | `reports/skills/*.json` | `python tools/aggregate_gate.py --dir reports/skills --out reports/gate.json --version v1.0.0` | `reports/gate.json` | 缺任一技能 JSON 自动记 Blocker 并列入 `missing_skills` |
| 5 门禁退出码 | `reports/gate.json` | `python tools/check_gate.py reports/gate.json` | print blockers/major/minor；退出码 | `blockers>0` → 退出 1，阻断流水线，禁止发布 |
| 6 生成清单 | gate 通过后的资产 | `python tools/generate_manifest.py --version vX.Y.Z` | `release/manifest.json`（版本、文件数、SHA256、bytes） | 手工修改 manifest 或未重建 → `check_assets`/哈希不一致，重跑生成 |
| 7 资产自检 | 五层资产、docs、ci、manifest | `python tools/check_assets.py .` | 自检报告（错误/警告/自评分） | 错误>0 → 退出 1；警告>0 → 修正；自评价 100 |
| 8 归档/Release | gate 0、manifest、zip | `zip -r release/asset-pack-vX.Y.Z.zip assets docs ci .github/workflows` | 发布附件与 `reports/verification-log.md` | 缺文件/含密钥/Blocker>0 → 禁止发布 |

## 4. headless 退出码与设计结论

- `dsh --profile headless` 的退出码只表示本次运行是否完成，**不能直接等价于“设计通过”**；
- 门禁结论以 `reports/gate.json` 的 `blockers/major/minor/findings` 为准，`check_gate.py` 才能给出可阻断流水线的退出码；
- 故障时先看 findings 的 `artifact/evidence/suggestion` 修复资产，不要修改 `check_gate.py` 或只改 gate.json 绕过；
- Major 需修复或由 ADR 明确接受，Minor 不阻断但需在自评中记录。

## 5. 密钥与安全

- GitHub Actions 通过 Secrets 注入：`DEEPSEEK_API_KEY: ${{ secrets.DEEPSEEK_API_KEY }}`；
- YAML/脚本/资产中**禁止**出现真实 API Key、Token、Cookie、个人隐私与本地绝对路径；
- 工作流使用最小权限 `permissions: contents: read`；仓库已设为 public，tag v1.0.0 已推送；未创建 GitHub Release 页面；
- `ci/verify.sh` 不打印环境变量内容，不把 Key 写入 `reports/`。

## 6. 本地复现命令

```bash
cd asset-lab
python tools/check_skills.py assets/04-skills
python tools/check_contracts.py assets/02-oas
python tools/check_layers.py assets/01-code/src/main/java com.locker
# 有 DSH 与 API Key 时：
# dsh --profile headless "读取 AGENTS.md，依次运行 completeness-check、correctness-check、consistency-check、effectiveness-check，把结果写入 reports/skills/*.json"
# 无 DSH 凭据时（本地复核同一规则）：
python tools/offline_skill_audit.py --root . --out reports/skills
python tools/aggregate_gate.py --dir reports/skills --out reports/gate.json --version v1.0.0
python tools/check_gate.py reports/gate.json
python tools/generate_manifest.py --version v1.0.0
python tools/check_assets.py .
```

## 7. 与 workflow 的对应

`.github/workflows/design-gate.yml` 包含：checkout → setup-node 24 → setup-python 3.11 → pip install pyyaml → npm install -g @deepseek-ai/dsh@0.3.0-rc.4 → `bash ci/verify.sh`（env 注入 Secrets）→ upload-artifact（gate.json、manifest、skills 报告）。`ci/verify.sh` 在检测到 `dsh` 时运行 headless；本机已安装 dsh 0.3.0-rc.4 并实测 headless 路径 exit 0；无 dsh 的本地环境使用离线审计器，保持与 SKILL.md 判定规则一致。

**GitHub Actions 在线实测结果：** public 仓库 `yagma-tunita/asset-lab-practice6` 的 `design-gate` 运行 run `50451712822`（commit `bf71c51`）结论 **success**：Node 24 安装 dsh@0.3.0-rc.4 成功，`bash ci/verify.sh` 走 headless 路径，gate `blockers=0 major=0 minor=0`，manifest 42 files，`check_assets` 自评 100，artifact 上传成功。首次运行 run `50451599375` 因 Node 22 + 未锁定 dsh 版本导致 npm ETARGET 失败，已修复并复测。证据见 `reports/github-actions/`。

