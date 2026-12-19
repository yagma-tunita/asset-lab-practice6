---
name: consistency-check
description: 检查 MDS/DTS/OAS/代码的模块、依赖、接口是否一致，输出孤岛/非法依赖/契约偏差
---

# 一致性校验

## 输入
- MDS modules.csv、DTS edges.csv
- api/oas/*.yaml
- code/src/main/java（可选）

## 步骤
1. 每个 MDS 模块是否在 DTS 中出现（无拓扑孤岛）。
2. DTS 每条边的端点是否在 MDS；是否有本地/API 循环。
3. OAS tag/x-mod-id 是否映射到 MDS 模块。
4. 代码包/Controller 路径是否与 OAS/MDS 对应。
5. 输出 findings：模块、边、接口、代码位置。

## 输出
写 reports/skills/consistency-check.json；必须包含 skill、blockers、major、minor、findings 字段。

## 判定
- 非法依赖/循环：Blocker/Major。
- 孤岛/标签缺失：Major。
- 命名不一致：Minor。
