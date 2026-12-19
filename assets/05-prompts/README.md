# 05-prompts 提示词模板层

- 版本：v1.0
- 模板清单：

| 文件 | 用途 | 关联资产/工具 |
|---|---|---|
| `01-tlcd.md` | 生成三层约束（C-ARCH/C-MOD/C-CODE） | SRS、ADR、ASD、`docs/tlcd/constraints.csv` |
| `02-oas.md` | 生成 OAS 3.0.3 契约 | MDS、图谱、`tools/check_contracts.py` |
| `03-generate.md` | 约束驱动的四层代码生成 | TLCD、OAS、`tools/check_layers.py` |
| `04-tune.md` | 用量/压缩分析与提示词调优 | `reports/usage-log.csv`、`reports/usage-analysis.md` |

## 参数化替换表

| 变量 | 示例值 | 替换规则 |
|---|---|---|
| 项目名 | `快递柜`/locker | 替换为新项目名称 |
| 服务清单 | OrderService、CellService、NotificationService | 替换为 MDS 中实际服务/模块 |
| 基线路径 | `docs/baseline/`、`srs/快递柜SRS.md` | 替换为新项目基线文件路径 |
| 契约目录 | `api/oas/` 或 `assets/02-oas/` | 替换为项目契约路径 |
| 输出报告 | `reports/usage-log.csv` 等 | 替换为新项目报告路径 |

## 复用边界与限制

- 可直接复用：四类提示词的结构、约束 ID 引用要求、分层顺序（domain→infrastructure→application→presentation）、检查工具调用步骤。
- 必须替换/核对：服务名、路径、模块 ID、字段名、状态枚举、工具路径；不得保留 locker/order 示例值。
- 限制：提示词模板依赖 `tools/check_contracts.py` 与 `tools/check_layers.py`；运行 03/04 模板需要模型凭据与 usage 日志，本地无 DSH 环境时仅做静态检查。
