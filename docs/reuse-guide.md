# 设计资产复用指南

## 1. 适用场景
适用于采用分层架构、OAS 契约、知识图谱与 DSH 技能的 Java/Spring 项目；不适用于无明确需求基线的探索型项目。

## 2. 五层资产
- 代码：四层骨架（presentation/application/domain/infrastructure）。
- 契约：OAS 3.0.3，x-mod-id/x-api-id 与模块/图谱对齐。
- 知识图谱：Component/Interface/Constraint，RTM 可追溯。
- 技能：四个质量校验 SKILL.md。
- 提示词：TLCD/OAS/生成/调优模板。

## 3. 复用步骤
1. 复制 assets/ 到新项目，替换项目名与模块 ID。
2. 先改 SRS/图谱，再改 OAS，最后改代码。
3. 按新项目参数化技能中的路径/模块名。
4. 运行四技能与 check_assets，Blocker=0 再发布。
5. 生成 manifest 与 Release。

## 4. 参数化
列出每个资产层需要替换的变量：项目名、包名、模块 ID、接口前缀、SRS 编号；禁止保留 locker/order 示例值。

## 5. 版本
语义化版本 vX.Y.Z；破坏性变更升主版本；manifest 记录版本与哈希。

## 6. 门禁
四个技能 JSON → gate.json → check_gate；Blocker>0 阻断；Major 需 ADR 接受；CI 失败不得发布。

## 7. 限制
技能是提示词封装，不是形式化证明；CodeGraph/静态检查有覆盖边界；跨语言需补 grammar/规则；资产需随项目演进维护。
