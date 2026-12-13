# schemas/ — 协议 JSON Schema 设计稿

| 项目 | 内容 |
| --- | --- |
| 适用协议版本 | `1.0` |
| Schema 草稿版本 | JSON Schema Draft-07 |
| 状态 | Phase 0：设计基线已通过独立验收，PR #1 已合并并核验；正式基线冻结状态收口待最终复核（AM-P0-FREEZE-001）；Phase 1 未启动。已通过设计期结构检查 + 真实 Draft-07 子集实例验证，ajv 认证校验器尚未实测（VG-02） |
| 一致性来源 | `docs/protocol/protocol-spec.md`、`task-lifecycle.md`、`evidence-spec.md` |

## 1. 用途

本目录存放 AgentMesh 五类协议与证据对象的**机器可读结构定义**。它们用于：

1. 固化协议字段与必填约束；
2. 作为后续校验工具化的输入；
3. 让不同 Skill / Adapter 对同一消息结构达成一致理解。

> **重要**：这些文件是设计稿。本阶段不编写产品运行代码、不实现协议运行时校验器。`tests/schema_check.py` 是**设计期检查脚本**：先做语法 / `$ref` 解析，再用内置纯 Python Draft-07 子集求值器对具体消息实例做**真实验证**（角色绑定、授权引用非空、返工条件必填等），关键错误输入均被拒绝并有回归测试；但它不是 ajv 认证校验器，跨消息规则 / 状态机 / 引用完整性属技术验证门 VG-02。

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
| 消息类型—发送角色绑定 | 各协议 Schema → `role` const：`TASK=PM`、`ACKNOWLEDGEMENT/PROGRESS/RESULT=EXECUTOR`、`REVIEW=REVIEWER` |
| 验收结论仅 Reviewer 产生 | `review.schema.json` → `role.const="REVIEWER"` + `payload.reviewer_id` 必填 |
| Executor 不得声明 ACCEPT | `result.schema.json` → `role.const="EXECUTOR"` + `self_check.claim` 仅 `SUBMITTED_FOR_REVIEW` |
| 返工必须关联原任务 | `result.schema.json` → `if rework_mode∈{SAME_TASK_REVISION,NEW_TASK_REFERENCE} then required revision_of`；`review.schema.json` → `if decision=REVISION_REQUIRED then required revision_of`（Draft-07 `if/then`，可执行） |
| R2/R3 需授权引用 | `task.schema.json` → `authorization_ref` 条件必填（文字规则 + 设计稿说明） |
| 机密证据双权限取严 | `common.schema.json` → `Sensitivity` 枚举含 `CONFIDENTIAL`；`evidence.schema.json` → `sensitivity.description` 标注 DEC-P0-04 设计意图 |

## 6. 检查结果（AM-P0-REVIEW-001 + 两轮 ChatGPT 审查意见修订）

执行 `python tests/schema_check.py`（exit=0）：

- **语法**：8 个 Schema 全部通过 JSON 语法解析。
- **交叉引用**：**46 处 `$ref`** 逐一解析——相对文件目标存在、JSON Pointer 能在目标文档中定位到真实节点，含 `envelope.schema.json` 及其 definitions 引用。未知引用形式（URL / URN / 缺失文件 / 非法指针）一律报错并以非零码退出，不静默通过。
- **真实实例验证**：内置 Draft-07 子集求值器对 **24 个具体消息实例**执行验证——**10 正例全部接受 / 14 反例全部拒绝**：
  - 角色绑定：错误角色（如 RESULT 由 REVIEWER 发）被拒；
  - 授权引用：R2/R3 的 `authorization_ref` 为 null / 空字符串 / 缺失均被拒，合法非空引用通过；
  - 返工条件：两种返工模式缺 `revision_of` 或格式错误被拒，合法 TaskId 通过；
  - Review：REVISION_REQUIRED 缺 `revision_of` 或空 `comments` 被拒。
- **业务规则锚点**：验收标准、证据强制、自检禁止 ACCEPTED、机密级别等锚点均存在（信息性；真实强制由实例验证覆盖）。
- **回归测试**：临时移除 `task.schema.json` 的 `authorization_ref` 非空约束后重跑，相关反例变为"错误输入通过"、脚本 exit=1；还原后 PASS。证明检查器能真实检测约束退化，而非恒定 PASS。

> **重要区分**：上述为**设计期 Draft-07 子集求值**，非 ajv 认证校验器。状态机合法转换、`revision_of` 指向真实任务的引用完整性、跨消息规则等需在 Phase 2 用 ajv 及集成测试实测（VG-02）。本脚本目标不是显示绿色 PASS，而是**确保被编码的错误输入确实过不了关**（已用正反实例 + 回归测试证明）。

## 7. 已知限制（本阶段）

- Schema 以 `if/then` 表达条件必填的结构意图，但**未做运行时验证**；`revision_of` 是否指向真实存在的任务属于引用完整性，不由 JSON Schema 表达。
- 状态机合法转换（见 `task-lifecycle.md`）不由本目录 Schema 表达，需后续工具化实现。
- Schema 尚未通过 `ajv` 等校验器实测（VG-02）。

## 8. 开放问题

1. 是否将状态机规则编码为 Schema（如 `oneOf` 状态转换）还是独立规则引擎？（OI-T09，P1）
2. 是否需要为 L0 人工登记增加 `manual_witness` 字段？（OI-T03，P1）
3. 证据哈希在 MVP 是推荐还是对 R3 强制？（OI-E03，P1）

> 详见 `OPEN_ISSUES.md`（项目根目录）与 `docs/decisions/PM-DECISIONS-PHASE0.md`。
