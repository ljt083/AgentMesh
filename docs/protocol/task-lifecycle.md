# 任务生命周期与状态机

| 项目 | 内容 |
| --- | --- |
| 文档编号 | D03-B |
| 版本 | v1.0（设计稿） |
| 状态 | Phase 0：设计基线已通过独立验收，PR #1 已合并并核验；正式基线冻结状态收口待最终复核（AM-P0-FREEZE-001）；Phase 1 未启动 |
| 依赖 | protocol-spec.md（D03-A）、evidence-spec.md（D03-C） |
| 文档性质 | 状态机设计稿，不含运行代码 |

---

## 1. 目标

定义 AgentMesh 任务的**统一状态集**与**合法转换规则**，使“提交不等于验收通过”成为系统级约束，而不是口头约定。

---

## 2. 十二个统一状态

| 状态 | 含义 | 阶段 | 是否终态 |
| --- | --- | --- | --- |
| `DRAFT` | 草稿，PM 正在定义，尚未就绪 | 规划 | 否 |
| `READY` | 已定义完整，等待派发 | 规划 | 否 |
| `DISPATCHED` | 已派发给 Executor，等待接单 | 派发 | 否 |
| `ACKNOWLEDGED` | Executor 已确认接单 | 派发 | 否 |
| `IN_PROGRESS` | 执行中 | 执行 | 否 |
| `BLOCKED` | 被阻塞，等待解除 | 执行 | 否 |
| `SUBMITTED` | 已提交结果与证据，**尚未验收** | 提交 | 否 |
| `VERIFYING` | Reviewer 正在独立核验 | 验收 | 否 |
| `REVISION_REQUIRED` | 验收未通过，需要返工 | 验收 | 否 |
| `ACCEPTED` | 验收通过，任务成功关闭 | 关闭 | ✅ 是 |
| `REJECTED` | 验收拒绝，任务关闭（不进入返工） | 关闭 | ✅ 是 |
| `CANCELLED` | 取消，任务关闭 | 关闭 | ✅ 是 |

> **核心红线**：`SUBMITTED ≠ ACCEPTED`。任何从 SUBMITTED 直达 ACCEPTED 的转换都是非法的。

---

## 3. 状态机总图

```mermaid
stateDiagram-v2
    [*] --> DRAFT: PM 创建
    DRAFT --> READY: 定义完成(责任人/验收标准/证据要求)
    DRAFT --> CANCELLED: 撤销草稿

    READY --> DISPATCHED: PM 派发
    READY --> CANCELLED: 取消

    DISPATCHED --> ACKNOWLEDGED: Executor 回执(接受)
    DISPATCHED --> READY: 回执拒绝/超时→改派
    DISPATCHED --> CANCELLED: 取消派发

    ACKNOWLEDGED --> IN_PROGRESS: 开始执行
    ACKNOWLEDGED --> BLOCKED: 接单即受阻
    ACKNOWLEDGED --> CANCELLED: 取消

    IN_PROGRESS --> BLOCKED: 上报阻塞
    IN_PROGRESS --> SUBMITTED: 提交结果+证据
    IN_PROGRESS --> CANCELLED: 取消

    BLOCKED --> IN_PROGRESS: 阻塞解除
    BLOCKED --> CANCELLED: 取消

    SUBMITTED --> VERIFYING: 指定独立 Reviewer
    SUBMITTED --> CANCELLED: 撤回提交(需理由)

    VERIFYING --> ACCEPTED: Review=ACCEPT
    VERIFYING --> REVISION_REQUIRED: Review=REVISION_REQUIRED
    VERIFYING --> REJECTED: Review=REJECT

    REVISION_REQUIRED --> READY: 生成返工并关联原任务
    REVISION_REQUIRED --> CANCELLED: 决定停止

    ACCEPTED --> [*]
    REJECTED --> [*]
    CANCELLED --> [*]
```

---

## 4. 合法状态转换表

| # | From | To | 触发事件 | 允许角色 | 前置条件 / 校验 |
| --- | --- | --- | --- | --- | --- |
| 1 | DRAFT | READY | 定义完成 | PM | 责任人、验收标准、证据要求齐全 |
| 2 | DRAFT | CANCELLED | 撤销草稿 | PM | 记录原因 |
| 3 | READY | DISPATCHED | 派发 | PM | 目标 Agent 能力声明支持、风险授权就位 |
| 4 | READY | CANCELLED | 取消 | PM | 记录原因 |
| 5 | DISPATCHED | ACKNOWLEDGED | 回执接受 | Executor（L0 人工登记） | ACK 协议完整，`recorded_by` 标注 |
| 6 | DISPATCHED | READY | 回执拒绝/超时改派 | PM | 记录拒绝原因或超时 |
| 7 | DISPATCHED | CANCELLED | 取消派发 | PM | 记录原因 |
| 8 | ACKNOWLEDGED | IN_PROGRESS | 开始执行 | Executor | 已 ACK |
| 9 | ACKNOWLEDGED | BLOCKED | 接单即受阻 | Executor | 填写 blocker |
| 10 | ACKNOWLEDGED | CANCELLED | 取消 | PM | 记录原因 |
| 11 | IN_PROGRESS | BLOCKED | 上报阻塞 | Executor | 填写 blocker |
| 12 | IN_PROGRESS | SUBMITTED | 提交结果 | Executor | **证据引用非空且符合 evidence-spec**；含自检；不得含 ACCEPT 声明 |
| 13 | IN_PROGRESS | CANCELLED | 取消 | PM | 记录原因 |
| 14 | BLOCKED | IN_PROGRESS | 阻塞解除 | Executor / PM | 记录解除说明 |
| 15 | BLOCKED | CANCELLED | 取消 | PM | 记录原因 |
| 16 | SUBMITTED | VERIFYING | 开始验收 | Reviewer / PM 指派 | Reviewer 非 Executor；验收标准可见 |
| 17 | SUBMITTED | CANCELLED | 撤回提交 | PM | 记录理由；保留提交快照 |
| 18 | VERIFYING | ACCEPTED | 验收通过 | Reviewer | 全部验收标准 PASS；证据核验通过；**写入验收记录** |
| 19 | VERIFYING | REVISION_REQUIRED | 需要返工 | Reviewer | 逐条失败项 + comments；关联原任务 |
| 20 | VERIFYING | REJECTED | 验收拒绝 | Reviewer | 逐条失败项 + comments；记录拒绝理由 |
| 21 | REVISION_REQUIRED | READY | 发起返工 | PM | 新任务或新一轮 `revision_of` 指向原任务；继承验收意见 |
| 22 | REVISION_REQUIRED | CANCELLED | 停止返工 | PM | 记录原因 |
| 23 | 任意非终态 | CANCELLED | 紧急停止 | PM / 安全负责人 | 记录授权依据与原因（见 D06） |

> 第 23 条是“紧急停止”兜底路径，必须记录原因与授权依据；不得静默取消。

---

## 5. 非法转换（必须拒绝）

| 非法转换 | 原因 |
| --- | --- |
| SUBMITTED → ACCEPTED | 绕过 VERIFYING 与独立验收记录 |
| SUBMITTED → IN_PROGRESS | 撤回须经 VERIFYING/REVISION_REQUIRED 路径 |
| VERIFYING → IN_PROGRESS | 不得跳过验收结论直接回执行 |
| ACKNOWLEDGED → SUBMITTED | 缺少执行过程与证据 |
| DRAFT → DISPATCHED | 未完成定义，缺验收标准 |
| 任意终态 → 非终态 | 终态不可逆转；需新建任务并关联 |
| Executor 发起 VERIFYING→ACCEPTED | 职责冲突，Executor 不得自验 |

**非法转换处理**：拒绝转换 → 记录审计事件（`INVALID_STATE`）→ 通知发起方 → 保持原状态不变。

---

## 6. 返工机制

### 6.1 返工规则

1. 只有 Reviewer 可在 VERIFYING 阶段产生 `REVISION_REQUIRED`。
2. 返工必须携带 `revision_of` 指向原任务 ID 或上一轮提交标识。
3. 返工统一为两种形态，由协议字段 `rework_mode` 显式标识：
   - **`SAME_TASK_REVISION`（同任务新一轮）**：保留 `task_id`，信封 `revision` 递增，`revision_of` 指向上一轮提交，携带上一轮验收意见；
   - **`NEW_TASK_REFERENCE`（新任务）**：使用新 `task_id`，`revision_of` 指向原 `task_id`，继承验收标准与失败项。
4. **约束强度（已按 ChatGPT 审查意见校准）**：`revision_of` 的条件必填已由 Draft-07 `if/then` 在 `result.schema.json`（`rework_mode ∈ {SAME_TASK_REVISION, NEW_TASK_REFERENCE}` 时必填）与 `review.schema.json`（`decision=REVISION_REQUIRED` 时必填）中**可执行地强制**；不再仅以文字描述替代 Schema 约束。注意：Schema 只校验字段存在与类型，**"revision_of 必须指向真实存在的原任务"属于运行时引用完整性校验**，不由 JSON Schema 表达，列入技术验证门 VG-02。
5. 返工不得删除原任务的历史与证据；原提交与验收意见必须保留。
6. 多次返工形成链条，可追溯每一轮失败原因与改进；默认上限 3 轮（DEC-P0-02）。

### 6.2 返工流程图

```mermaid
flowchart LR
    A[VERIFYING] -->|REVISION_REQUIRED| B[原任务保留验收意见]
    B --> C{返工形态}
    C -->|SAME_TASK_REVISION| D[同 task_id\nrevision+1\nrevision_of=上轮]
    C -->|NEW_TASK_REFERENCE| E[新 task_id\nrevision_of=原任务]
    D --> F[READY→DISPATCHED→…→SUBMITTED]
    E --> F
    F --> G[VERIFYING]
    G -->|ACCEPT| H[ACCEPTED: 保留全链验收记录]
```

---

## 7. 任务关闭与记录保留

| 关闭状态 | 含义 | 必须保留 |
| --- | --- | --- |
| ACCEPTED | 验收通过 | 验收记录、逐条标准核对、证据、完整状态历史 |
| REJECTED | 验收拒绝 | 拒绝理由、失败条目、证据、状态历史 |
| CANCELLED | 取消 / 紧急停止 | 取消原因、授权依据、当时的状态快照 |

- 终态任务**不可删除**验收 / 关闭记录。
- 关闭后如需变更，只能新建任务并通过 `revision_of` 关联，不得篡改历史。
- 审计记录随任务一并归档于 GitHub（ADR-0002）。

---

## 8. 职责分离校验（状态机层面）

| 动作 | PM | Executor | Reviewer |
| --- | --- | --- | --- |
| 创建 / 派发 / 取消 | ✅ | ❌ | ❌ |
| ACK / 进度 / 结果提交 | ❌ | ✅ | ❌ |
| 发起 VERIFYING（指派） | ✅ | ❌ | ❌ |
| 给出验收结论 | ❌ | ❌ | ✅ |
| 发起返工（基于结论） | ✅ | ❌ | ❌ |

> **角色兼任规则（DEC-P0-01，已生效）**：PM 与 Reviewer 可由同一 Agent 承担，但**不得验收自己执行的任务**；MVP 中 **Executor 与 Reviewer 必须分离**。兼任时协议消息仍须分别以对应 `role` 发送，并保留独立验收记录。R2/R3 的最终授权或复核须有人类参与。

---

## 9. 返工轮次上限（DEC-P0-02，已生效）

1. 同一任务（含 `revision_of` 链）**默认最多 3 轮返工**。
2. 第 3 轮后若仍未 ACCEPTED，状态置 `BLOCKED` 并升级 PM 裁决，**不自动失败、不自动转 REJECTED**。
3. PM 可书面批准延长返工轮次，延长记录与任务绑定。

## 10. 紧急停止触发权限（DEC-P0-03，已生效）

- **人类项目管理员或安全负责人**可触发全局 / 平台 / 项目级紧急停止（转 CANCELLED）。
- **任何 Agent 均可报告风险并暂停自身相关操作**，但不得触发全局停止；风险报告须登记审计并通知 PM。
- 停止后的复审与恢复按 DEC-P0-07（双负责人共同复审、1 个工作日内记录、恢复须重新批准）。

## 11. 剩余开放问题

1. `DISPATCHED → READY` 的超时阈值由谁设定、默认值多少？（OI-T05，P1）
2. 终态任务需要保留多久、是否需压缩归档策略？（OI-T07，P1）

> 原问题"返工上限"与"紧急停止触发角色"已由 DEC-P0-02 / DEC-P0-03 裁决，见 `docs/decisions/PM-DECISIONS-PHASE0.md`。详见 `OPEN_ISSUES.md`。状态机为设计稿，尚未实现。
