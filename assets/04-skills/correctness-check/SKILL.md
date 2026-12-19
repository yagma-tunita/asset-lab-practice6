---
name: correctness-check
description: 检查 ASD/MDS/OAS 是否忠实于 ADR 决策，标记无源规则与内容偏差
---

# 正确性校验

## 输入
- docs/adr/ADR-*.md
- ASD rules.csv、MDS modules.csv、api/oas/*.yaml

## 步骤
1. 提取 ADR 的决策结论（风格、技术栈、边界、参数）。
2. 逐条检查 ASD 规则能否追溯到 ADR；无源规则标记。
3. 检查 OAS 的路径/字段/错误码是否与 ADR 约束一致。
4. 检查 MDS 的模块职责是否与 ADR/ASD 的边界一致。

## 输出
写 reports/skills/correctness-check.json；必须包含 skill、blockers、major、minor、findings 字段。

## 判定
- ASD 规则与 ADR 相反：Blocker。
- 无源规则、版本/QoS 等参数丢失：Major。
- 措辞模糊：Minor。
