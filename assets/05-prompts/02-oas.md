# 提示词：OpenAPI 契约

为 OrderService、CellService、NotificationService 编写 OAS 3.0.3 契约，分别输出 assets/02-oas/order.yaml、assets/02-oas/cell.yaml、assets/02-oas/notification.yaml。

要求：
1. 固定八个顶层字段：openapi、info、servers、tags、paths、components、security、externalDocs；components 下必须有 parameters 与 responses。
2. 每个文件用 tags 标注 x-mod-id；每个 operation 标注 x-api-id（全局唯一）。
3. 路径统一 /api/{module}/v1/...；每个 operation 有 summary、operationId、parameters/requestBody、200（或 202）与至少一个 4xx 响应。
4. 统一 Error schema（code/message）；错误码采用系统码+模块码+场景码。
5. 响应字段向后兼容：新增字段必须 optional，禁止修改已有字段类型或删除字段。
6. 输出后运行 python tools/check_contracts.py assets/02-oas，按报告修正至 0 错误。
7. 参数化替换：替换模块名、路径前缀、字段名、服务器 URL；不得保留示例业务值。
