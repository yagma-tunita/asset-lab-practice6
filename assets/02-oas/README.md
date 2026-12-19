# 02-oas 契约资产层

- 版本：v1.0
- 格式：OpenAPI 3.0.3
- 文件：
  - `order.yaml`（OrderService，x-mod-id `M-ORDER`，OAS-ORDER-001/002）
  - `cell.yaml`（CellService，x-mod-id `M-CELL`，OAS-CELL-001/002）
  - `notification.yaml`（NotificationService，x-mod-id `M-NOTIFY`，OAS-NOTIFY-001）

## 索引与对齐

| 文件 | 路径 | 方法 | x-api-id | 模块 | 说明 |
|---|---|---|---|---|---|
| order.yaml | `/api/order/v1/pickup` | POST | OAS-ORDER-001 | M-ORDER | 取件编排，返回 PickupResult/统一 Error |
| order.yaml | `/api/order/v1/dropoff` | POST | OAS-ORDER-002 | M-ORDER | 投递编排 |
| cell.yaml | `/api/cell/v1/{code}/status` | GET | OAS-CELL-001 | M-CELL | 查询格口状态 |
| cell.yaml | `/api/cell/v1/{code}/open` | POST | OAS-CELL-002 | M-CELL | 开锁指令 |
| notification.yaml | `/api/notification/v1/send` | POST | OAS-NOTIFY-001 | M-NOTIFY | 发送通知（异步语义） |

## 版本与兼容规则

- v1.0：初始三份 OAS；统一 Error schema（code/message），响应字段向后兼容。
- 新增字段必须为 optional；禁止修改已有字段类型或删除字段；破坏性变更升主版本（v2.0.0）。
- 所有 error 响应引用 `#/components/schemas/Error`；x-mod-id 必须存在于 `docs/baseline/MDS_modules.csv`。
- 边界说明：支付模块的 IF-PAY-QUOTE / IF-PAY-CHARGE 已在知识图谱与 RTM 中登记，但本资产包按实践六要求只提供 order/cell/notification 三份 OAS；若新项目需要对外暴露支付 API，请按同一规范补充 `payment.yaml`。

## 复用边界

- 可直接复用：OpenAPI 顶层八字段结构（openapi/info/servers/tags/paths/components/security/externalDocs）、tags.x-mod-id、operation.x-api-id、统一 Error 响应结构。
- 必须替换：业务路径前缀 `/api/{module}/v1/` 中的 module、字段名、正则 `^[0-9]{6}$` 若新业务规则不同需替换、示例 servers URL。
- 不得直接复用：示例业务字段（pickupCode、lockerCode 等）必须按新领域模型重命名，并同步更新图谱与代码。
