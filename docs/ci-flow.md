# headless + CI 校验流水线

## 流程图

```mermaid
flowchart LR
  A[push / pull request] --> B[checkout]
  B --> C[dsh --profile headless 运行四技能]
  C --> D[reports/skills/*.json]
  D --> E[aggregate_gate.py]
  E --> F[reports/gate.json]
  F --> G{check_gate.py}
  G -- Blocker > 0 --> H[失败：阻断合并/发布]
  G -- Blocker = 0 --> I[check_assets.py]
  I --> J[generate_manifest.py]
  J --> K[Release 附件 / 通过]
```

## 说明
- 技能负责“找问题”，聚合器负责“统一门禁”，check_gate 负责“退出码”。
- headless 只负责运行；设计结论以 gate.json 为准。
- Release 只在 gate 通过后创建。
