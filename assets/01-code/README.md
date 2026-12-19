# 01-code 代码资产层

- 版本：v1.0
- 内容：四层 Java 参考骨架（10 个 Java 文件）＋ 本索引/版本/复用边界
- 目录：`src/main/java/com/locker/{presentation,application,domain,infrastructure}`

## 文件索引

| 层 | 文件 | 作用 | 对应契约/图谱 |
|---|---|---|---|
| presentation | `OrderController.java` | 订单取件/投递入口，仅调用 `OrderService` | `/api/order/v1/pickup`、`/api/order/v1/dropoff`；IF-ORDER-PICKUP/DROPOFF |
| presentation | `CellController.java` | 格口状态/开锁入口，仅调用 `CellService` | `/api/cell/v1/{code}/status`、`/open`；IF-CELL-STATUS/OPEN |
| presentation | `NotificationController.java` | 通知入口，仅调用 `NotificationService` | `/api/notification/v1/send`；IF-NOTIFY 对应操作 |
| application | `OrderService.java` | 订单编排接口 | M-ORDER / CMP-ORDER |
| application | `OrderServiceImpl.java` | 取件/投递编排实现（示例骨架） | M-ORDER；依赖 CellService/NotificationService 接口 |
| application | `CellService.java` | 格口状态/开锁服务接口 | M-CELL；IF-CELL-STATUS/OPEN |
| application | `NotificationService.java` | 通知事件端口接口（实现应异步适配） | M-NOTIFY；C-ARCH-002 |
| domain | `LockerCell.java` | 格口实体（code/state） | CMP-CELL |
| domain | `PickupOrder.java` | 订单实体（orderId/lockerCode） | CMP-ORDER |
| infrastructure | `InMemoryLockerRepository.java` | 内存格口仓库示例（仅依赖 domain） | CMP-CELL；C-MOD-002 |

## 版本说明

- v1.0：初始四层骨架，可编译（javac）；代码只保留分层与接口边界示例，不包含 Spring 容器、数据库与真实硬件驱动。
- 代码语义与约束的边界：`OrderServiceImpl` 中通知端口调用仅用于演示调用方向，真实项目应将 `NotificationService` 适配为事件发布/异步消费实现，以满足 C-ARCH-002。
- 校验：`python tools/check_layers.py assets/01-code/src/main/java com.locker` 0 错误；`python tools/check_contracts.py assets/02-oas` 0 错误；OAS operationId 与 Controller 方法名已对齐。

## 复用边界

- 可直接复用：包分层顺序、类名/接口命名、三个 Controller 只依赖 application 服务接口的写法、domain 实体结构。
- 必须替换：`com.locker` 包名与目录、模块 ID、业务字段、Controller 路径与操作名（对应新 OAS 的 operationId）。
- 禁止直接复用：示例里的 "user"/"pickup success" 占位逻辑、示例状态字符串常量应替换为新项目状态枚举；不得把 Controller 直接连到 Repository。
