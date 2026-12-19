---
name: effectiveness-check
description: 检查 ASD/TLCD 约束是否可执行、可判定，标记模糊词与缺失 check_method
---

# 有效性校验

## 输入
- ASD rules.csv、TLCD constraints.csv（如有）

## 步骤
1. 每条规则是否有 ID、操作词（必须/禁止/允许/只能）、check_method、source。
2. 扫描模糊词：建议、尽量、一般情况、酌情、适当、尽可能。
3. 判断 check_method 是否真的能自动/人工判定；不能判定的给改写建议。
4. 输出 findings：规则 ID、问题、改写建议。

## 输出
写 reports/skills/effectiveness-check.json；必须包含 skill、blockers、major、minor、findings 字段。

## 判定
- 模糊词/无 check_method：Major。
- 规则不可判定且影响安全/金额：Blocker。
- 措辞可优化：Minor。
