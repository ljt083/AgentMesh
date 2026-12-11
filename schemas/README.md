# schemas/ — 协议 JSON Schema 设计稿

| 项目 | 内容 |
| --- | --- |
| 适用协议版本 | `1.0` |
| Schema 草稿版本 | JSON Schema Draft-07 |
| 状态 | 设计稿（未运行校验器） |
| 一致性来源 | `docs/protocol/protocol-spec.md`、`task-lifecycle.md`、`evidence-spec.md` |

## 1. 用途

本目录存放 AgentMesh 五类协议与证据对象的**机器可读结构定义**。它们用于：

1. 固化协议字段与必填约束；
2. 作为后续校验工具化的输入；
3. 让不同 Skill / Adapter 对同一消息结构达成一致理解。

> **重要**：这些文件是设计稿。本阶段不编写运行代码、不运行校验器、不实现自动校验。

## 2. 文件清单

| 文件 | 描述 |
| --- | --- |
| `common.schema.json` | 通用类型定义（ID、时间、角色、风险等级、枚举等） |
| `envelope.schema.json` | 所有协议消息共享的信封 |
| `task.schema.json` | Task Protocol（任务定义） |
| `acknowledgement.schema.json` | Acknowledgement Protocol（回执） |
| `progress.schema.json` | Progress Protocol（进度 / 阻塞） |
| `result.schema.json` | Result Protocol（结果提交） |
| `review.schema.json` | Review Protocol（验收结论） |
| `evidence.schema.json` | 证据对象（见 evidence-spec.md） |

## 3. 组织方式

- 每个协议 Schema 通过 `allOf` 组合 `envelope.schema.json`，再用 `const` 固定 `message_type` 并定义专属 `payload`。
- 通用类型集中在 `common.schema.json`，通过相对路径 `$ref` 引用（如 `common.schema.json#/definitions/TaskId`）。
- `$id` 使用 `urn:agentmesh:...` 命名空间，仅为设计稿标识符，**不代表已部署的在线服务**。

## 4. 版本兼容

- 协议版本为 `MAJOR.MINOR`；Schema 文件与协议版本一一对应。
- MINOR 变更：新增可选字段，保持向后兼容。
- MAJOR 变更：需能力协商；旧 Schema 保留归档，不直接覆盖。
- 未知字段：允许存在（不设 `additionalProperties: false`），但消费方应记录告警。
- 枚举扩展：新增值属 MINOR 变更；消费方遇未知枚举须转人工处理，不得静默丢弃。

## 5. 强制约束摘要

| 约束 | 落点 |
| --- | --- |
| 任务必须有验收标准与证据要求 | `task.schema.json` → `payload.acceptance_criteria` / `evidence_requirement` minItems: 1 |
| SUBMITTED 必须带证据 | `result.schema.json` → `payload.evidence_refs` minItems: 1 |
| 自检不得声明 ACCEPTED | `result.schema.json` → `self_check.claim` enum 仅 `SUBMITTED_FOR_REVIEW` |
| 验收结论仅 Reviewer 产生 | `review.schema.json` → `payload.reviewer_id` 必填 + role 约束 |
| 返工必须关联原任务 | `review.schema.json` / `result.schema.json` → `revision_of` |
| R2/R3 需授权引用 | `task.schema.json` → `authorization_ref` 条件必填（文字规则 + 设计稿说明） |
| 机密证据双权限取严 | `common.schema.json` → `Sensitivity` 枚举含 `CONFIDENTIAL`；`evidence.schema.json` → `sensitivity.description` 标注 DEC-P0-04 设计意图 |

## 6. 检查结果（AM-P0-REVIEW-001）

执行 `python tests/schema_check.py`（设计期结构检查）：

- **语法**：8 个 Schema 全部通过 JSON 语法解析。
- **交叉引用**：所有 `$ref`（共 44 处）均可在 `common.schema.json` 的 definitions 或 `envelope.schema.json` 中解析，无悬空引用。
- **业务规则锚点**：验收标准、证据强制、自检禁止 ACCEPTED、返工关联、授权引用、机密级别等锚点均存在。

> **重要区分**：上述为**设计期语法 / 结构 / 锚点检查**，通过不代表运行时业务规则校验通过。状态机合法转换、`if/then` 条件必填等需在 Phase 2 用 `ajv` 等校验器实测（见技术验证门 VG-02）。

## 7. 已知限制（本阶段）

- 条件必填（如 `risk_level=R2/R3` 时 `authorization_ref` 必填）在文档中作为规范文字强制，Schema 中以 `if/then` 表达设计意图，未做运行时验证。
- 状态机合法转换（见 `task-lifecycle.md`）不由本目录 Schema 表达，需后续工具化实现。
- Schema 尚未通过 `ajv` 等校验器实测。

## 8. 开放问题

1. 是否将状态机规则编码为 Schema（如 `oneOf` 状态转换）还是独立规则引擎？（OI-T09，P1）
2. 是否需要为 L0 人工登记增加 `manual_witness` 字段？（OI-T03，P1）
3. 证据哈希在 MVP 是推荐还是对 R3 强制？（OI-E03，P1）

> 详见 `OPEN_ISSUES.md`（项目根目录）与 `docs/decisions/PM-DECISIONS-PHASE0.md`。
