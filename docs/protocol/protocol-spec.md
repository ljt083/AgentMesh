# AgentMesh Protocol 规范

| 项目 | 内容 |
| --- | --- |
| 文档编号 | D03-A |
| 版本 | v1.0（设计稿） |
| 状态 | Phase 0：设计基线已通过独立验收，PR #1 已合并并核验；正式基线冻结状态收口待最终复核（AM-P0-FREEZE-001）；Phase 1 未启动 |
| 协议版本 | `1.0`（MAJOR.MINOR） |
| 相关文档 | task-lifecycle.md、evidence-spec.md、schemas/ |
| 文档性质 | 协议设计稿与样例，不含运行代码 |

---

## 1. 协议定位

AgentMesh Protocol 是跨角色、跨平台协作的**统一语言**。它规定：

- 任务如何被创建、派发与接单；
- 进度、结果、证据、验收意见如何表达；
- 状态如何合法流转；
- 消息如何携带版本、身份与权威源引用。

它是所有 Skill、Agent Adapter 与 Workspace Provider 必须共同遵守的契约。协议本身不负责执行，也不负责存储。

---

## 2. 设计原则

| 原则 | 说明 |
| --- | --- |
| 单一权威 | 每条协议消息必须携带 `source_of_truth` 引用（GitHub） |
| 显式责任 | 必须有 `owner`、`recorded_by`、`roles` |
| 证据强制 | RESULT 必须携带证据引用；无证据不得提交 |
| 验收独立 | REVIEW 只能由 Reviewer 角色产生；Executor 不能自验 |
| 可追溯 | 每条消息有 `message_id`、`timestamp`、`correlation_id` |
| 版本化 | 每条消息携带 `protocol_ver`；未知字段忽略并告警 |
| 兼容优先 | 次版本向后兼容；主版本变化需能力协商 |

---

## 3. 通用消息信封（Envelope）

所有协议消息共享统一信封：

```json
{
  "message_id": "msg-01J9X2K4M8N7P3Q5R7S9T1V3X5",
  "protocol_ver": "1.0",
  "message_type": "TASK | ACKNOWLEDGEMENT | PROGRESS | RESULT | REVIEW",
  "task_id": "T-2026-0001",
  "correlation_id": "msg-01J9X2K0...",
  "revision": 1,
  "role": "PM | EXECUTOR | REVIEWER",
  "sender": {
    "agent_id": "agent-wb-01",
    "platform": "workbuddy",
    "integration_level": "L1"
  },
  "recorded_by": "AGENT | HUMAN",
  "source_of_truth": "github://org/repo/issues/123#issuecomment-456",
  "payload": {},
  "timestamp": "2026-12-10T10:00:00+08:00"
}
```

### 3.1 字段说明

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `message_id` | 是 | 全局唯一消息标识 |
| `protocol_ver` | 是 | 协议版本，格式 `MAJOR.MINOR` |
| `message_type` | 是 | 五类协议之一 |
| `task_id` | 是 | 关联任务 ID |
| `correlation_id` | 否 | 关联的上游消息，用于串联回执与返工 |
| `revision` | 是 | 任务内消息修订序号，防重放 |
| `role` | 是 | 发送者角色，用于职责校验 |
| `sender` | 是 | 身份与接入等级 |
| `recorded_by` | 是 | 区分 Agent 自动登记与人工登记（L0） |
| `source_of_truth` | 是 | GitHub 权威记录引用 |
| `payload` | 是 | 各协议专属内容 |
| `timestamp` | 是 | ISO 8601 时间 |

---

## 4. 五类协议

### 4.0 消息类型与发送角色约束（Schema 强制）

每类协议消息的信封 `role` 由 Schema 以 `const` 强制，不是仅靠文字约定。发送方身份与 `role` 不符的消息视为协议违规，接收方应拒绝并记录审计事件。

| 消息类型 | `message_type` | 强制 `role` | Schema 落点 |
| --- | --- | --- | --- |
| Task Protocol | `TASK` | `PM` | `task.schema.json` → `role.const="PM"` |
| Acknowledgement Protocol | `ACKNOWLEDGEMENT` | `EXECUTOR` | `acknowledgement.schema.json` → `role.const="EXECUTOR"` |
| Progress Protocol | `PROGRESS` | `EXECUTOR` | `progress.schema.json` → `role.const="EXECUTOR"` |
| Result Protocol | `RESULT` | `EXECUTOR` | `result.schema.json` → `role.const="EXECUTOR"` |
| Review Protocol | `REVIEW` | `REVIEWER` | `review.schema.json` → `role.const="REVIEWER"` |

> **验收结论仅由 Reviewer 产生**：`REVIEW`（含 `decision=ACCEPT`）被 Schema 约束为 `role=REVIEWER`；Executor 只能发 `RESULT`（`role=EXECUTOR`，`self_check.claim` 仅允许 `SUBMITTED_FOR_REVIEW`）。"Executor 不得是本次 Reviewer"属于跨消息运行时校验，见 `task-lifecycle.md` §8，不由单个 Schema 表达。

### 4.1 Task Protocol（任务协议）

由 PM 角色创建，用于定义任务、责任人、验收标准与证据要求。

```json
{
  "message_type": "TASK",
  "payload": {
    "title": "实现登录接口限流中间件",
    "description": "在 /api/login 增加基于 IP 的限流，阈值 10 次/分钟。",
    "owner_agent_id": "agent-local-02",
    "assignee_role": "EXECUTOR",
    "priority": "P1",
    "state": "READY",
    "acceptance_criteria": [
      { "id": "AC-1", "text": "10 次/分钟内请求被允许", "verification": "TEST_REPORT" },
      { "id": "AC-2", "text": "第 11 次请求返回 429", "verification": "TEST_REPORT" },
      { "id": "AC-3", "text": "代码已合入指定分支", "verification": "COMMIT" }
    ],
    "evidence_requirement": ["TEST_REPORT", "COMMIT"],
    "dependencies": ["T-2026-0000"],
    "risk_level": "R2",
    "authorization_ref": "auth-2026-0031",
    "due_at": "2026-12-14T18:00:00+08:00"
  }
}
```

**硬性规则**：

1. `acceptance_criteria` 不得为空；每条须含 `id`、`text`、`verification`。
2. `evidence_requirement` 不得为空。
3. `risk_level` 为 R2/R3 时，`authorization_ref` 必填。
4. 没有明确责任人（`owner_agent_id`）不得进入 READY。

### 4.2 Acknowledgement Protocol（回执协议）

由 Executor 产生（L0 为人工登记），表示确认接单与能力确认。

```json
{
  "message_type": "ACKNOWLEDGEMENT",
  "payload": {
    "accepted": true,
    "reason": null,
    "capabilities_confirmed": true,
    "declared_integration_level": "L1",
    "declined_reason_if_any": null
  }
}
```

**规则**：ACK 必须在任务进入 DISPATCHED 后产生；`accepted=false` 必须给出 `reason`，任务回到 READY 由 PM 改派。

### 4.3 Progress Protocol（进度协议）

```json
{
  "message_type": "PROGRESS",
  "payload": {
    "state": "IN_PROGRESS",
    "summary": "中间件主体已完成，正在补充边界测试。",
    "percent": 70,
    "blocker": {
      "code": "ENV_CREDENTIAL_MISSING",
      "description": "缺少测试环境令牌",
      "needs_pm_action": true
    },
    "next_milestone": "提交测试报告"
  }
}
```

**规则**：`state=BLOCKED` 必须填写 `blocker`；BLOCKED 不等于失败，也不等于 REJECTED。

### 4.4 Result Protocol（结果协议）

由 Executor 提交，必须携带证据与自检，不携带验收结论。

```json
{
  "message_type": "RESULT",
  "payload": {
    "deliverable_refs": [
      "github://org/repo/commit/abc1234",
      "github://org/repo/pull/45"
    ],
    "evidence_refs": [
      "ev-2026-0101",
      "ev-2026-0102"
    ],
    "self_check": {
      "criteria_checked": ["AC-1", "AC-2", "AC-3"],
      "notes": "本地已跑通 12 条用例。",
      "claim": "SUBMITTED_FOR_REVIEW"
    },
    "rework_mode": "INITIAL",
    "revision_of": null
  }
}
```

**硬性规则**：

1. `evidence_refs` 不得为空，且每条须能在证据规范（D03-C）中定位。
2. `self_check.claim` 只能是 `SUBMITTED_FOR_REVIEW`，**不得写 `ACCEPTED`**。
3. `rework_mode` 取 `INITIAL` / `SAME_TASK_REVISION` / `NEW_TASK_REFERENCE`：首次提交为 `INITIAL`；两种返工模式均须填写 `revision_of`。**该条件必填由 `result.schema.json` 的 Draft-07 `if/then` 强制**，不再是纯文字约定。
   - `SAME_TASK_REVISION`：保留 `task_id`，信封 `revision` 递增，`revision_of` 指向上一轮提交。
   - `NEW_TASK_REFERENCE`：使用新 `task_id`，`revision_of` 指向原任务 ID。
   两种模式在 `task-lifecycle.md` §6 有完整定义；返工不得篡改历史记录。

### 4.5 Review Protocol（验收协议）

由 Reviewer 角色产生，是唯一能改变 VERIFYING 后续状态的消息。

```json
{
  "message_type": "REVIEW",
  "payload": {
    "decision": "REVISION_REQUIRED",
    "criteria_results": [
      { "ac_id": "AC-1", "result": "PASS", "evidence_id": "ev-2026-0101", "comment": "" },
      { "ac_id": "AC-2", "result": "FAIL", "evidence_id": "ev-2026-0101", "comment": "缺少边界用例" }
    ],
    "evidence_check": [
      { "evidence_id": "ev-2026-0102", "verified": true, "note": "测试报告可复现" }
    ],
    "revision_of": "T-2026-0001",
    "rework_mode": "SAME_TASK_REVISION",
    "comments": "请补充第 11 次请求用例后重新提交。",
    "reviewer_id": "agent-reviewer-01"
  }
}
```

**硬性规则**：

1. `decision` 只能是 `ACCEPT` / `REJECT` / `REVISION_REQUIRED`。
2. `criteria_results` 必须逐条覆盖任务的 `acceptance_criteria`。
3. `decision=ACCEPT` 时，所有 `criteria_results.result` 必须为 PASS。
4. `decision=REVISION_REQUIRED` 或 `REJECT` 时必须给出 `comments` 与失败条目。
5. `decision=REVISION_REQUIRED` 时必须填写 `revision_of`（指向被返工任务），并可声明 `rework_mode`；**该条件必填由 `review.schema.json` 的 Draft-07 `if/then` 强制**。
6. Reviewer 不得是提交该 RESULT 的 Executor（跨消息运行时规则，见 `task-lifecycle.md` §8）。

---

## 5. 版本兼容策略

### 5.1 版本号

采用 `MAJOR.MINOR`：

- **MAJOR**：不兼容变更（字段删除、语义变更、状态机变更）。
- **MINOR**：向后兼容的新增（新增可选字段、新增证据类型、新增角色枚举值）。

### 5.2 兼容规则

| 情形 | 处理 |
| --- | --- |
| 同 MINOR 版本 | 完全兼容 |
| 接收方版本高于发送方 MINOR | 忽略未知字段，记录告警，正常处理 |
| 接收方版本低于发送方 MINOR | 使用兼容解析；无法解析则转人工交接 |
| MAJOR 不同 | 必须能力协商；未协商成功不得自动处理，转人工并记录 |
| 未知枚举值 | 视为异常，不静默丢弃消息；记录审计事件 |

### 5.3 演进纪律

- 已发布的必填字段不得在 MINOR 中删除或改名。
- 新增校验规则须先以告警形式运行一个阶段，再提升为强制。
- 每次协议变更须更新 Schema 与 `CHANGELOG.md`。

---

## 6. 协议与 Schema 的关系

- 本文档是协议的**人类可读规范**。
- `schemas/*.schema.json` 是同一协议的**机器可读设计稿**。
- 二者必须一致；不一致时以本文档的规范文字为准，并记为缺陷待修。
- Schema 设计稿用于后续工具化校验，本阶段不运行校验器。

---

## 7. 协议样例索引

| 样例 | 位置 |
| --- | --- |
| 任务创建 | 本文 4.1 |
| 回执 | 本文 4.2 |
| 进度 / 阻塞 | 本文 4.3 |
| 结果提交 | 本文 4.4 |
| 验收结论 | 本文 4.5 |
| 完整状态流转 | task-lifecycle.md |
| 证据对象 | evidence-spec.md、schemas/evidence.schema.json |

---

## 8. 开放问题

1. 消息 ID 的生成规则是否需要在 Phase 2 工具化时统一（当前仅要求全局唯一）。
2. `revision` 是否用于乐观锁防并发写入，需与 Workspace 版本机制对齐。
3. 是否需要为 L0 人工登记增加 `manual_witness` 字段以记录见证人？
4. 枚举值 `claim` 是否允许扩展（当前仅 SUBMITTED_FOR_REVIEW）。

> 详见 `OPEN_ISSUES.md`。协议样例为设计稿，不代表已实现能力。
