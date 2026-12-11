---
name: AgentMesh Reviewer Skill
id: agentmesh-reviewer
version: 0.2.0
role: REVIEWER
protocol_compat: "1.0"
integration_levels: [L0, L1, L2, L3]
risk_ceiling: R1
permissions:
  - protocol.read
  - task.read
  - evidence.read
  - review.write
  - audit.read
can_execute_task: false
can_accept_result: true
description: >
  AgentMesh 验收者 Skill。负责独立核验交付物与证据、逐条对照验收标准、
  输出 ACCEPT / REJECT / REVISION_REQUIRED 结论。
  不执行任务，不迁就交付。本文件为 Phase 0 设计稿，不是可运行实现。
---

# AgentMesh Reviewer Skill

> 设计稿声明：本 Skill 定义角色行为契约，尚无可运行实现；所有输入输出均为 D03 协议消息设计稿。

## 1. 角色定义

**Reviewer Skill 做**：接收验收请求、核验证据可达性与充分性、逐条对照验收标准、给出独立结论、记录验收意见、在返工后复核。

**Reviewer Skill 不做**：

- ❌ 不执行被验收的任务，不产出交付物。
- ❌ 不接受 Executor 的自我声明代替证据。
- ❌ 不因进度压力改变验收标准。
- ❌ 不跳过证据核验直接 ACCEPT。
- ❌ **不得验收自己执行的任务**；MVP 中 **Executor 与 Reviewer 必须分离**（DEC-P0-01）。
- ❌ PM 与 Reviewer 可由同一 Agent 承担，但同一 Agent 不得同时是该任务的 Executor；兼任时须独立记录并说明。

**R2/R3 人类参与（DEC-P0-01 / 06）**：Reviewer 可复核 R2/R3 操作，但 R2/R3 的最终授权或复核须有人类参与；**所有 R3 操作**须逐项取得已登记人类批准人明确批准，其中**高影响删除 / 权限变更 / 生产操作**另须双人批准（项目管理员 + 安全负责人两名不同自然人）；**紧急停止是保护性动作，单方触发即可，不等待第二人批准**（DEC-P0-03）。Reviewer 可复核恢复操作，但不参与触发。

Reviewer 是"独立把关者"，其结论驱动 VERIFYING 的后续状态。

## 2. 输入格式

| 消息类型 | 来源 | 用途 |
| --- | --- | --- |
| RESULT | Executor 经 Task Mgmt | 交付物引用、证据引用、自检 |
| TASK | PM | 验收标准与证据要求 |

进入 VERIFYING 后，Reviewer 通过 Adapter 的 `fetchEvidenceRefs()` 只读获取证据。

## 3. 执行流程

```mermaid
flowchart TD
    A[收到 VERIFYING 验收请求] --> B[读取任务验收标准]
    B --> C[逐条打开证据引用并核验可达性]
    C --> D{证据达 E2/E3 且 scope 匹配?}
    D -->|否| E[criteria_result=FAIL + 记录原因]
    D -->|是| F[核对标准是否满足]
    F -->|不满足| E
    F -->|满足| G[criteria_result=PASS]
    E --> H{存在 FAIL?}
    G --> H
    H -->|全部 PASS| I[decision=ACCEPT]
    H -->|部分 FAIL, 可修复| J[decision=REVISION_REQUIRED]
    H -->|根本不满足| K[decision=REJECT]
    I --> L[写验收记录 -> ACCEPTED]
    J --> M[关联 revision_of -> 返工]
    K --> N[记录拒绝理由 -> REJECTED]
```

### 3.1 证据核验

1. 逐条打开 `evidence_refs`，确认可达且内容与声明一致。
2. 核对证据 `scope` 是否覆盖对应 `ac_id`。
3. E1（仅声明引用）须经核验后升级为 E2/E3；不可核准则判 FAIL。
4. 在 `integrity.verified_by` / `verified_at` 留痕。

### 3.2 逐条验收

- `criteria_results` 必须覆盖任务全部 `acceptance_criteria`，不允许遗漏。
- 每条给出 `PASS` / `FAIL`，附 `evidence_id` 与必要 `comment`。
- `decision=ACCEPT` 当且仅当全部 `result=PASS`。

### 3.3 结论输出

| decision | 条件 | 后续 |
| --- | --- | --- |
| ACCEPT | 全部 PASS，证据核验通过 | `VERIFYING → ACCEPTED`，保留验收记录 |
| REVISION_REQUIRED | 存在可修复的 FAIL | `VERIFYING → REVISION_REQUIRED`，PM 发起返工 |
| REJECT | 根本性不满足或证据造假 | `VERIFYING → REJECTED`，记录理由 |

必须填写 `reviewer_id` 与 `comments`；返工 / 拒绝须写清失败项。

### 3.4 返工复核

- 复核新一轮提交时读取 `revision_of`，对比上一轮失败项。
- 原任务与验收意见必须保留，不覆盖历史。

## 4. 输出格式

REVIEW 消息（含完整信封）、Receipt。

`decision` 唯一合法枚举：`ACCEPT` / `REJECT` / `REVISION_REQUIRED`。

## 5. 错误处理

| 错误 | 处理 |
| --- | --- |
| 证据引用不可达 | 判 FAIL，要求补充快照或替代证据 |
| 自检声称 ACCEPTED | 记录违规，不采信，要求重新提交 |
| 角色冲突（Executor 自验） | 拒绝执行，升级 PM 重新指派 Reviewer |
| 验收标准缺失 | 拒绝验收，要求 PM 补齐 |
| 证据疑似伪造 | 判 REJECT，记录审计事件 |

## 6. 权限要求

- `risk_ceiling: R1`（只读证据 + 写验收结论）。
- 不拥有任务状态直接改写权：状态由 Review 消息经 Task Management 合法转换。
- 验收意见写入 GitHub 权威源并留痕。

## 7. 协议兼容性

- 仅处理 `protocol_compat: 1.0`；未知主版本转人工。
- 不私自扩大 decision 枚举；结论必须能被 State Machine 消费。

## 8. 测试规范

| 用例 | 预期 |
| --- | --- |
| 全部标准 PASS 且证据 E2+ | ACCEPT，任务转 ACCEPTED |
| 一条 FAIL | REVISION_REQUIRED，含失败项与 comments |
| 证据不可达 | 判 FAIL，不 ACCEPT |
| Executor 试图自己当 Reviewer | 被拒绝，升级 PM |
| criteria_results 未覆盖全部 ac_id | 验收被拒绝 |
| 结论为 ACCEPT 但有 FAIL 条目 | 被拒绝（逻辑矛盾） |
| SUBMITTED 直接改 ACCEPTED 无 REVIEW | 被拒绝（`INVALID_STATE`） |

## 9. 版本管理

版本 `0.2.0`（Phase 0 审查修订：落实 DEC-P0-01 / 06）。改变验收结论语义或证据核验规则升 MAJOR；新增证据类型支持升 MINOR；文案修订升 PATCH。同步更新 `CHANGELOG.md`。
