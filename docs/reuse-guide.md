# 设计资产复用指南（asset-lab v1.0.0）

> 适用对象：准备在新的 Java/Spring 项目中复用本资产包的架构师、开发与测试人员。  
> 本指南按“可执行”标准编写：照第 3 节步骤操作即可得到可运行的门禁结果；第 4 节给出逐项替换表，禁止使用“按需修改”式模糊表述。

## 1. 适用场景

**适用：**
- 采用分层架构（Controller/Service/Domain/Repository）、OpenAPI 3.0.3 契约、知识图谱/RTM 追溯和 AI 辅助开发的 Java/Spring 业务系统；
- 已有或准备建立 SRS 基线、ADR 决策记录、模块清单（MDS）、约束清单（ASD）、依赖拓扑（DTS）与 TLCD 的项目；
- 需要通过“技能找问题 → 统一门禁 → 资产清单 → Release”闭环保证设计一致性的团队。

**不适用：**
- 没有需求基线与 ADR 的探索型/一次性脚本项目；
- 不采用 OAS 契约、不区分模块边界的单体脚本；
- 需要直接用本包替代生产级实现与安全测试的场景（本包代码只是四层骨架，见第 7 节限制）。

## 2. 五层资产

| 层 | 目录 | 内容与规模 | 版本 | 复用方式 |
|---|---|---|---|---|
| 01-code | `assets/01-code/` | 四层 Java 骨架：10 个 Java 文件（domain/application/infrastructure/presentation）＋ README 索引 | v1.0 | 替换包名、模块与字段；保留分层依赖方向 |
| 02-oas | `assets/02-oas/` | 3 份 OAS 3.0.3：order.yaml、cell.yaml、notification.yaml＋ README | v1.0 | 替换路径/字段/错误码，保持 x-mod-id 与 x-api-id 对齐 |
| 03-kg | `assets/03-kg/` | graph.json：24 节点（6 Component、8 Interface、10 Constraint）/ 23 边＋ README | kg-1.0 | 替换节点编号、RTM、scope 与路径 |
| 04-skills | `assets/04-skills/` | 4 个技能：completeness/correctness/consistency/effectiveness-check，各含 SKILL.md＋ README | v1.0 | 替换参数化表变量；保留 JSON 输出协议 |
| 05-prompts | `assets/05-prompts/` | 4 个提示词模板：TLCD、OAS、生成、调优＋ README | v1.0 | 替换项目名/服务/路径/模块变量 |

**辅佐资产（随包提供，便于门禁执行）：**
- `docs/baseline/`：SRS.md、RTM.csv、MDS_modules.csv、ASD_rules.csv、DTS_edges.csv；
- `docs/adr/ADR-001.md`：分层、事件异步、金额精度、模块边界等决策；
- `docs/tlcd/constraints.csv`：TLCD 三层约束清单；
- `tools/`：check_skills.py、check_contracts.py、check_layers.py、offline_skill_audit.py、aggregate_gate.py、check_gate.py、generate_manifest.py、check_assets.py；
- `docs/ci-flow.md`、`ci/verify.sh`、`.github/workflows/design-gate.yml`：门禁与 CI 流程；
- `docs/asset-inventory.md`、`docs/self-assessment.md`、`reports/`、`release/`：清单、自评与发布证据。

## 3. 复用步骤

1. **复制基线**：将整个 `asset-lab` 目录复制到新项目工作区（不要只复制 assets 而丢掉 docs/tools；门禁依赖完整目录）。初始化 Git：`git init && git add -A && git commit -m "baseline"`。
2. **替换项目变量**：按第 4 节顺序替换项目名、包名、模块 ID、接口前缀、需求编号；先改文档基线，再改资产，最后改代码。建议使用 `rg`/IDE 全局替换并逐项核对。
3. **更新需求与 RTM**：在 `docs/baseline/SRS.md` 中改编需求条目与编号，更新 `RTM.csv` 的 module_id/constraint_ids/interface_ids/source；确保新编号与第 4 节规则一致。
4. **更新 ADR/ASD/TLCD/MDS/DTS**：在 `docs/adr/ADR-001.md` 记录本项目决策；同步修改 `MDS_modules.csv`、`ASD_rules.csv`、`DTS_edges.csv`、`docs/tlcd/constraints.csv`；DTS 不允许循环，且需覆盖知识图谱 Component 的 depends_on/subscribes 边。
5. **更新知识图谱**：修改 `assets/03-kg/graph.json` 的 Component/Interface/Constraint 节点、rtm、scope、path 与 edges，保证节点编号与 MDS 的 `kg_id` 映射一致。
6. **更新 OAS 契约**：按新模块/路径修改 `assets/02-oas/*.yaml`，保持 OpenAPI 3.0.3 顶层八字段、tags.x-mod-id、operation.x-api-id、统一 Error schema；运行 `python tools/check_contracts.py assets/02-oas`，必须 0 错误。
7. **更新代码骨架**：把 `assets/01-code/src/main/java/com/locker` 改为新包路径；应用层只依赖接口，Controller 不导入 Repository/domain/infrastructure；运行 `python tools/check_layers.py assets/01-code/src/main/java <新包名>`，必须 0 错误。
8. **参数化技能与提示词**：按 `assets/04-skills/*/SKILL.md` 的“参数化”表与 `assets/05-prompts/README.md` 替换路径/模块/服务/前缀；更新 `AGENTS.md` 项目信息但不复制技能正文。
9. **运行本地门禁**：
   ```bash
   python tools/check_skills.py assets/04-skills
   python tools/check_contracts.py assets/02-oas
   python tools/check_layers.py assets/01-code/src/main/java com.locker
   python tools/offline_skill_audit.py --root . --out reports/skills
   python tools/aggregate_gate.py --dir reports/skills --out reports/gate.json
   python tools/check_gate.py reports/gate.json      # 必须退出码 0
   python tools/generate_manifest.py --version v1.0.0
   python tools/check_assets.py .                    # 0 错误、0 警告、自评 100
   ```
   有 DSH/API Key 时，可将第 4 条命令替换为 `dsh --profile headless "读取 AGENTS.md，依次运行四个技能，把结果写入 reports/skills/*.json"`；`ci/verify.sh` 在检测到 dsh 时优先使用 headless。
10. **更新清单与发布**：把新项目统计写入 `docs/asset-inventory.md` 与 `docs/self-assessment.md`；按 `release/README.md` 更新版本与变更；重新运行 `generate_manifest.py` 并打包 zip。
11. **执行 Release 检查清单**：确认 gate.json `blockers==0`、manifest 文件数与包一致、zip 含 assets/docs/ci、无密钥/本地路径/隐私；再打 tag `v1.0.0`（演练环境可只打本地 tag）。
12. **回归与留痕**：把注入缺陷测试、命令输出、`check_assets` 自评结果、截图/日志保存到 `reports/`；任何 Major 必须给出修复或 ADR 接受说明。

## 4. 参数化

### 4.1 必须替换的变量总表

| 变量 | 本包示例 | 新项目替换方式 | 涉及文件 |
|---|---|---|---|
| 项目名 | 快递柜 / locker | 改为新项目名称（如“实验室预约 / labbooking”） | SRS、README、docs、prompts、注释 |
| Java 包名 | `com.locker` | 改为 `com.<公司/学校>.<项目>`（全小写，点分） | `assets/01-code/src/main/java/com/locker`、所有 Java package/import、`tools/check_layers.py` 调用参数 |
| 模块 ID 前缀 | `M-USER/M-CELL/M-ORDER/M-PAY/M-NOTIFY/M-LOG` | 改为 `M-<PROJECT>-<MODULE>`，同步改写 MDS、OAS x-mod-id、ASD scope、DTS、RTM | MDS_modules.csv、OAS tags、ASD/DTS/RTM |
| 模块 ID 映射 | `kg_id = CMP-*` | 改为 `CMP-<PROJECT>-*`；保持 MDS.kg_id ↔ graph.nodes.id 一致 | MDS_modules.csv、graph.json、edges |
| 接口前缀 | `/api/order/v1/`、`/api/cell/v1/`、`/api/notification/v1/` | 改为 `/api/{new-module}/v1/`（或企业统一前缀）；同步 OAS、graph.json path、代码 Controller/Route | OAS、graph.json、Java controller |
| 接口编号 | `IF-ORDER-PICKUP`、`IF-CELL-OPEN` 等 | 改为 `IF-<PROJECT>-<ACTION>`；同步 graph、RTM、文档 | graph.json、RTM.csv、README |
| API 编号 | `OAS-ORDER-001` 等 | 改为 `OAS-<MODULE>-<NNN>`，全局唯一 | OAS x-api-id |
| 需求编号 | `FR-001`、`NFR-004`、`BR-009` | 改为 `FR-1xx`/`NFR-1xx`/`BR-1xx`；更新 `REQ_PATTERN`（如 `^(FR|NFR|BR)-[0-9]{3}$` 若仍三位可保留） | SRS、RTM、graph rtm、skill 参数化 |
| 约束编号 | `C-ARCH-001`、`C-MOD-001`、`C-CODE-001` | 改为 `C-ARCH-1xx` 等；同步 ASD/TLCD/graph/skills | ASD_rules.csv、constraints.csv、graph.json |
| 服务名 | OrderService、CellService、NotificationService | 改为新服务/模块名（MDS 与代码一致） | SRS、OAS info/tags、Java 类名、prompts |
| 业务字段/状态 | `pickupCode`、`lockerCode`、`IDLE/OCCUPIED` | 按新领域模型改名并同步 OAS、Java、graph、测试 | OAS schemas、Java、graph |
| 工具引用路径 | `tools/check_contracts.py`、`docs/baseline/` | 如更换目录需同步 ci/verify.sh、AGENTS.md、prompts | ci、prompts、docs |

### 4.2 不能直接复用的项目特定内容

- **领域规则**：取件码 `^[0-9]{6}$`、24 小时有效、支付回调幂等、格口状态枚举等是快递柜业务值，必须按新业务重写，不得原样保留；
- **示例占位逻辑**：`OrderServiceImpl` 中的 `"user"`、`"pickup success"`、内存仓库 `InMemoryLockerRepository` 仅演示分层，不得直接当生产实现；
- **示例地址/密钥**：OAS `servers` 的 `https://api.example.com`、`externalDocs` 的示例 URL 必须替换；仓库中禁止出现真实密钥、Token、个人信息与绝对路径；
- **安全/金额类约束不可删减**：若新项目涉及金额、权限、日志审计，必须保留等价的 C-ARCH/C-MOD 约束并给出 check_method；
- **OAS 边界**：本包只对三个对外核心服务提供 OAS（order/cell/notification）；支付接口 IF-PAY-QUOTE/IF-PAY-CHARGE、日志接口 IF-LOG-QUERY、用户认证接口 IF-USER-AUTH 属于内部接口，已在知识图谱/RTM 中登记并在 `graph.json` 标记 `exposure=internal`，completeness-check 不对其要求 OAS、不产生 finding。若新项目需要对外暴露这些 API，必须补充对应 OAS（如 `payment.yaml`、`log.yaml`），并将 graph.json 对应接口改为 `exposure=external` 后重新运行门禁。

### 4.3 参数化后的自检

```bash
rg -n "locker|OrderService|CellService|NotificationService|快递柜|/api/order" assets docs
```

若仍命中，逐项确认是保留的示例说明还是漏改；漏改属于 Major，需修复后再发布。

## 5. 版本

- 资产包使用语义化版本 `vX.Y.Z`：主版本（X）用于不兼容的 API/模块/约束变更；次版本（Y）用于新增兼容资产或约束；补丁（Z）用于文字修订/哈希更新。
- 每次版本变更必须同步：`release/manifest.json`（`--version vX.Y.Z`）、`release/README.md`、`docs/asset-inventory.md`、`docs/self-assessment.md`、Git tag。
- `release/manifest.json` 记录 version、file_count、每个文件的 sha256 与 bytes；不得手改 manifest，必须由 `python tools/generate_manifest.py --version vX.Y.Z` 生成。
- 历史发布归档：保留上一版 zip/manifest 与变更说明；破坏性变更前在 ADR 中记录迁移方案。

## 6. 门禁

- **技能层**：四个技能分别输出 `reports/skills/{completeness,correctness,consistency,effectiveness}-check.json`；统一字段 `skill/blockers/major/minor/findings`，finding 必填 `id/severity/artifact/evidence/suggestion`。
- **聚合层**：`python tools/aggregate_gate.py --dir reports/skills --out reports/gate.json` 汇总 blockers/major/minor 与 findings，缺失技能自动记 Blocker。
- **门禁判定**：`python tools/check_gate.py reports/gate.json`；`Blocker>0` 退出码 1 并阻断合并/发布；`Blocker=0` 退出码 0；**Major 需 ADR 接受或修复，不得忽略**；Minor 记录但不阻断。
- **资产自检**：gate 通过后运行 `generate_manifest.py` 与 `check_assets.py .`，要求 0 错误、0 警告、自评分 100（自评分只用于本地自检，不能替代 gate 结论）。
- **CI**：`ci/verify.sh` 顺序为结构检查 → headless/离线四技能 → 聚合 → check_gate → manifest → check_assets；`.github/workflows/design-gate.yml` 使用 GitHub Secrets 注入 `DEEPSEEK_API_KEY`，禁止把 Key 写入 YAML/仓库。
- **headless 退出码 ≠ 设计结论**：headless 只表示运行完成；设计是否通过必须读取 `reports/gate.json` 的 blockers/major/minor，Release 仅在 blocker=0 后创建。
- **失败处置**：门禁失败时查看 findings 的 artifact/evidence/suggestion，修资产后重跑；不要修改 `check_gate.py` 规避失败，不要删除失败记录。

## 7. 限制

1. 四个技能是提示词封装 + 离线审计器的规则复核，不是形式化证明；不能覆盖未定义的检查项、自然语言歧义与运行时行为。
2. `tools/offline_skill_audit.py` 是本地确定性规则副本（用于注入测试与无 DSH 时 fallback）；本轮已安装 dsh 0.3.0-rc.4 并用本地 API Key 实际运行 headless 与 `ci/verify.sh`，结果与离线复核一致；真实 CI 仍以 DSH headless 运行 SKILL.md 为准，两者判定口径需随 SKILL.md 变更同步维护。
3. 代码资产是四层参考骨架，不含 Spring Boot 启动类、数据库迁移、事务、真实支付/短信网关与安全加固；生产复用必须补齐实现、单元/集成测试与安全评审。
4. OAS 仅覆盖 order/cell/notification 三个对外核心服务；payment/log/user 内部接口已通过 `graph.json` 的 `exposure=internal` 明确为非对外契约边界，completeness-check 按 exposure 判定后不产生 finding；若需对外服务必须补充契约并将 exposure 改为 external。
5. 知识图谱与 RTM 是静态追溯资产，不自动等价于运行时调用链；跨语言/多仓库项目需扩展 grammar、路径映射与独立扫描。
6. 技能与工具已在真实 GitHub Actions Runner 与模型凭据下实测：private 仓库 `yagma-tunita/asset-lab-practice6` 的 run `50451712822` 结论 success（Node 24、dsh@0.3.0-rc.4、Secrets 注入 Key）；证据归档于 `reports/github-actions/`（artifact、job 日志、运行摘要）。首次在线运行因 Node 22 + 未锁定 dsh 版本失败，已修复并复测。
7. 复用后必须重新生成 manifest 与 zip，任何手改 manifest 或跳过 `check_assets` 的操作都会导致发布包不可复现。

## 8. 新项目走查记录（复现记录）

> 说明：本轮由本人按“新同学视角”在临时目录执行走查，未邀请其他同学；走查记录用于暴露指南卡点并已回写修订。

| 步骤 | 操作 | 结果/卡点 | 已处理 |
|---|---|---|---|
| W1 | 复制 asset-lab 到临时目录，执行 `python tools/check_skills.py assets/04-skills` | 4 技能 0 错误 0 警告 | 保留命令到第 3 节 |
| W2 | 执行 `python tools/check_contracts.py assets/02-oas` | 初版指南未列出该命令，发现 prompt 02 引用了不存在的工具 | 已补充 `tools/check_contracts.py` 并写入第 3 节 |
| W3 | 执行 `python tools/check_layers.py assets/01-code/src/main/java com.locker` | 初版指南未列出该命令，发现 prompt 03 引用了不存在的工具 | 已补充 `tools/check_layers.py` 并写入第 3 节 |
| W4 | 执行 `python tools/offline_skill_audit.py --root . --out reports/skills` | 初版发现 FR-002/FR-007/FR-009 接口未在三份 OAS 中，产生 3 条 Minor；复核后确认它们是内部接口 | 在 SRS 第 7 节与 graph.json 将内部接口标记 `exposure=internal`，更新 completeness-check 规则仅对 exposure=external 要求 OAS；复跑后四技能 findings 均为 0 |
| W5 | 执行 `python tools/generate_manifest.py --version v1.0.0` 后 `python tools/check_assets.py .` | 生成 0 错误 0 警告 自评 100 | 写入第 3、6 节顺序 |
| W6 | 按第 4.1 节替换包名 `com.locker`→临时包名并运行 check_layers | 初版容易只改 Java 忘记同步 `check_layers.py` 参数 | 第 3/4 节明确同步调用参数与目录 |
| W7 | 按第 3 节运行 `ci/verify.sh`（无 DSH 环境） | 已增加离线 fallback，但有 DSH 时优先 headless | 第 6 节与 ci-flow 说明 |

详细独立走查记录见 `docs/reuse-walkthrough.md`。走查结论：按本指南第 3 节可在无 DSH 环境完成本地门禁与清单生成；有 DSH 时替换为 headless 命令；主要卡点（缺少两个检查工具、OAS 支付/日志边界、manifest 需先生成）均已修复并在相应章节明确。
