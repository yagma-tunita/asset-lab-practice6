---
name: consistency-check
description: "当需要检查 MDS、DTS、OAS、知识图谱与四层 Java 代码之间的模块、依赖、接口和命名是否一致，或定位孤岛、非法依赖、循环与契约偏差时使用；输出统一 JSON 报告。"
---

# 一致性校验（consistency-check）

## 角色与适用范围

本技能关注“同一项目在不同资产层是否说同一件事”：MDS 模块是否出现在 DTS 与知识图谱中，DTS 是否有非法依赖/循环，OAS 的 `x-mod-id`/`x-api-id` 是否映射到模块，代码包与分层依赖是否与 OAS/MDS 对应。不检查业务规则是否可判定（effectiveness-check）或需求覆盖（completeness-check）。

## 参数化

| 变量 | 默认值 | 说明 |
|---|---|---|
| `ROOT` | `.` | 资产包根目录 |
| `MDS_PATH` | `docs/baseline/MDS_modules.csv` | 模块清单 |
| `DTS_PATH` | `docs/baseline/DTS_edges.csv` | 模块依赖/订阅边表 |
| `OAS_DIR` | `assets/02-oas` | OAS 契约目录 |
| `KG_PATH` | `assets/03-kg/graph.json` | 知识图谱 |
| `CODE_DIR` | `assets/01-code/src/main/java` | Java 代码根目录 |
| `BASE_PACKAGE` | `com.locker` | 新项目替换为 `com.<org>.<project>` |
| `LAYER_PACKAGES` | `application,domain,infrastructure,presentation` | 分层包名 |

## 输入

- `docs/baseline/MDS_modules.csv`（module_id、kg_id、name、scope、responsibility、source）；
- `docs/baseline/DTS_edges.csv`（edge_id、from_module、to_module、type、source）；
- `assets/02-oas/*.yaml`（tags/x-mod-id、x-api-id、paths、components）；
- `assets/03-kg/graph.json`（nodes、edges）；
- `assets/01-code/src/main/java/**/*.java`（可选但存在时必须检查）。

## 步骤

1. **读取与基础解析**：读取 MDS、DTS、OAS、代码；任一必需基线文件无法读取或 JSON/YAML 解析失败时，返回 `blockers=1` 并记录 CONS-READ-xxx。
2. **模块与孤岛检查**：MDS 的每个 `module_id` 必须在 DTS 中至少作为 `from_module` 或 `to_module` 出现一次；未出现记为 Major（拓扑孤岛）；DTS 的每一行端点必须属于 MDS，否则记为 Major/Blocker。
3. **依赖与循环检查**：用 DTS 的 `from_module -> to_module` 构建有向图；使用 DFS 检测环，发现环记为 Blocker；出现自环或同一对模块重复边时记为 Major/Minor；检查依赖方向是否违反 ADR（如基础设施依赖表现层）。对本资产包，允许依赖方向为 ORDER→USER/CELL/PAY、NOTIFY→ORDER/CELL/PAY、LOG→*，其余非法方向记为 Blocker。
4. **知识图谱与 DTS 对齐**：利用 MDS 的 `kg_id` 映射，将 graph.json 中类型为 Component 的 `depends_on`/`subscribes` 边与 DTS 对比；图谱存在而 DTS 缺失的边记为 Major（例如删除 E-002 会导致 ORDER→CELL 缺失，必须报出）；DTS 存在而图谱缺失的同类边记为 Minor。
5. **OAS 映射检查**：每份 OAS 的 `tags[].x-mod-id` 必须在 MDS 中存在；每个 operation 必须有 `x-api-id` 且全局唯一；路径不能为空；若缺失标签/映射记为 Major，`x-api-id` 重复记为 Blocker；检查 OAS 路径与 `operationId` 是否能在代码 Controller 中找到对应方法，已有 Controller 的方法名与 `operationId` 不一致记为 Major；不要求所有模块都实现 Controller（资产包允许骨架不完整），缺失 Controller 仅记 Minor。
6. **代码分层与包一致性检查**：遍历 Java 文件，解析 `package` 与 `import`；`presentation` 只能依赖 `application`（以及 JDK/框架），禁止 import `domain`/`infrastructure`；`application` 不得 import `infrastructure`/`presentation`；`infrastructure` 只能依赖 `domain`；发现非法 import 记为 Blocker/Major；Java 包路径必须与 `BASE_PACKAGE` 对应，否则记为 Major。
7. **输出 findings**：每条含 `id`（CONS-xxx）、severity、artifact（模块/边/接口/文件）、evidence、suggestion；写入 `reports/skills/consistency-check.json`。

## 输出

```json
{
  "skill": "consistency-check",
  "blockers": 0,
  "major": 0,
  "minor": 0,
  "findings": []
}
```

示例 finding（注入缺陷时）：

```json
{
  "skill": "consistency-check",
  "blockers": 0,
  "major": 1,
  "minor": 0,
  "findings": [
    {"id": "CONS-001", "severity": "Major", "artifact": "E-002 (M-ORDER -> M-CELL)", "evidence": "graph.json 存在 CMP-ORDER depends_on CMP-CELL，但 DTS_edges.csv 缺少对应边", "suggestion": "恢复 E-002 或同步删除图谱/重跑门禁"}
  ]
}
```

## 判定

- **Blocker**：DTS/依赖循环、端点不存在、OAS x-api-id 重复、代码跨层非法依赖（特别是 Controller 直连 Repository/基础设施反向依赖）、必需输入不可读。
- **Major**：模块孤岛、DTS 与图谱缺失关键边、OAS 模块标签缺失、Controller 方法名与 operationId 不一致、包路径与 BASE_PACKAGE 不符。
- **Minor**：骨架模块未实现 Controller、说明/索引命名不一致、非关键重复边。
- **通过条件**：`blockers == 0`；模块/边/接口/代码映射一致；findings 字段完整；输出可聚合到 gate.json。
- **失败保护**：解析失败或文件缺失必须返回 `blockers>=1`，禁止以“文件不存在”当作空数据静默通过。
