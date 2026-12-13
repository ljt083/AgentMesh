# Agent Adapter 接口设计

| 项目 | 内容 |
| --- | --- |
| 文档编号 | D02-B |
| 版本 | v0.1（Phase 0 设计稿） |
| 状态 | Phase 0：设计基线已通过独立验收，PR #1 已合并并核验；正式基线冻结状态收口待最终复核（AM-P0-FREEZE-001）；Phase 1 未启动 |
| 相关文档 | system-design.md（D02-A）、protocol-spec.md（D03）、security-model.md（D06） |
| 文档性质 | **接口契约设计稿**。文中类型签名仅用于表达接口形状，不是已实现代码，不得视为可调用 API。 |

---

## 1. 设计目标

1. 用**一套统一接口**表达“向 Agent 派任务、收回执、收进度、收结果、送验收意见”的交互，屏蔽平台差异。
2. 显式声明**接入等级与能力**，禁止假设所有 Agent 具备相同权限和自动化能力。
3. 为**L0 人工路径**提供一等公民支持：没有 API 也能运转。
4. 保证 Adapter **不改变任务语义、不伪造证据、不绕过授权**。
5. 为未来新增平台提供扩展点，同时不为未来平台过度设计。

---

## 2. 四种接入等级

### 2.1 等级定义

| 等级 | 名称 | 交互方式 | 回执 / 结果 | 自动化程度 | MVP 支持 |
| --- | --- | --- | --- | --- | --- |
| **L0** | Manual（人工接入） | 人工把任务摘要复制给 Agent，再把回复登记回系统 | **人工登记** ACK / 结果 / 证据 | 无 API，全人工 | ✅ 必须支持 |
| **L1** | Skill-assisted（Skill 辅助） | Agent 安装 AgentMesh Skill，按 Skill 指令读取任务并产出结构化结果 | Skill 输出结构化回执与结果，人工或工具登记 | 半自动，读写入口仍可人工 | ✅ 必须支持 |
| **L2** | API-connected（API 连接） | 通过平台 API 收发任务信封 | 自动 ACK / 进度 / 结果 | 自动通信，受能力声明约束 | ⏳ 后续阶段 |
| **L3** | Fully integrated（完全集成） | 深度集成平台事件、身份、权限与审计 | 全自动闭环 + 自动证据采集 | 最高，需逐项授权 | ⏳ 后续阶段 |

### 2.2 等级能力矩阵

| 能力 | L0 | L1 | L2 | L3 |
| --- | --- | --- | --- | --- |
| 接收任务 | 人工转交 | Skill 读入 | API 推送 | 事件驱动 |
| 发送 ACK | 人工登记 | Skill 输出 | 自动 | 自动 |
| 进度 / 阻塞上报 | 人工登记 | Skill 输出 | 自动 | 自动 |
| 提交结果与证据 | 人工登记 | Skill 输出结构化结果 | API 提交 | 自动采集 |
| 接收验收意见 | 人工转交 | Skill 读入 | API 推送 | 自动 |
| 自动证据采集 | ❌ | ❌（人工附证据） | 部分 | 完整 |
| 权限校验执行 | 人工核对 | Skill 提示 + 人工核对 | 系统校验 | 系统校验 + 平台联动 |
| 审计留痕 | 人工登记 | 登记产出 | 自动 | 自动 + 平台审计 |
| 适用场景 | 任意 Agent，尤其无 API 的平台 | 支持 Skill / 自定义指令的平台 | 具备开放 API 的平台 | 深度合作 / 自建 Agent |

> **关键约束**：等级不是“越级即更好”。L0 是必须永远保留的兜底路径；L2/L3 仅在平台确实具备相应能力且获得授权时使用。

---

## 3. 统一接口契约（设计稿）

### 3.1 核心数据类型

```text
// 以下为接口形状描述（设计稿），非可执行代码

AgentDescriptor {
  agent_id            : string          // 全局唯一身份，见 security-model
  display_name        : string
  platform            : enum(chatgpt, claude, gemini, workbuddy, local_model, other)
  integration_level   : enum(L0, L1, L2, L3)
  capabilities        : CapabilitySet
  roles               : enum(PM, EXECUTOR, REVIEWER)[]   // 可承担角色
  authorization_ref   : string?         // 关联授权记录
  last_verified_at    : datetime?
}

CapabilitySet {
  can_receive_task         : boolean
  can_auto_acknowledge     : boolean
  can_report_progress      : boolean
  can_submit_evidence      : boolean
  can_auto_collect_evidence: boolean
  can_accept_review        : boolean
  can_use_tools            : enum(none, read_only, workspace_write, code_write, publish, admin)
  max_risk_level           : enum(R0, R1, R2, R3)   // 该 Agent 可承担的最高风险等级
  supported_evidence_types : string[]
  notes                    : string      // 能力边界说明（人工可核查）
}

TaskEnvelope {
  task_id       : string
  protocol_ver  : string        // 如 "1.0"
  role          : enum(PM, EXECUTOR, REVIEWER)
  action        : enum(DISPATCH, ACK, PROGRESS, RESULT, REVIEW, REVISION_REQUEST)
  payload       : object        // 遵循 D03 对应协议结构
  acceptance_criteria : string[]   // 验收标准（提交时必须携带）
  evidence_requirement: string[]   // 证据要求
  created_at    : datetime
  source_of_truth: string       // GitHub 任务引用
}

Acknowledgement {
  task_id      : string
  agent_id     : string
  accepted     : boolean
  reason       : string?
  capabilities_confirmed : boolean   // 是否确认具备执行所需能力
  recorded_by  : enum(AGENT, HUMAN)  // L0 为 HUMAN
  timestamp    : datetime
}

ProgressUpdate {
  task_id      : string
  state        : enum(IN_PROGRESS, BLOCKED)
  summary      : string
  blocker      : string?
  timestamp    : datetime
  recorded_by  : enum(AGENT, HUMAN)
}

ResultSubmission {
  task_id         : string
  deliverable_refs: string[]      // 交付物引用（链接 / 路径 / commit）
  evidence_refs   : string[]      // 证据引用，必须符合 D03 evidence-spec
  self_check      : object        // 自检结果，不能等同于验收通过
  submitted_by    : string
  recorded_by     : enum(AGENT, HUMAN)
  timestamp       : datetime
}

ReviewDecision {
  task_id         : string
  reviewer_id     : string
  decision        : enum(ACCEPT, REJECT, REVISION_REQUIRED)
  criteria_results: object[]      // 逐条验收标准核对结果
  evidence_check  : object[]      // 证据核验结果
  revision_of     : string?       // 返工关联的原任务
  comments        : string
  timestamp       : datetime
}
```

### 3.2 Adapter 方法契约

```text
AgentAdapter {
  describe() -> AgentDescriptor
      // 返回身份、等级、能力声明；供 Task/Orchestration 判断是否可派发

  receiveTask(envelope: TaskEnvelope) -> Receipt
      // L0: 生成“人工转交卡”，由人复制到 Agent 并回填
      // L1: 输出结构化任务说明供 Skill 消费
      // L2/L3: 通过平台 API 发送（需能力声明与授权）

  sendAcknowledgement(ack: Acknowledgement) -> Receipt
      // 将回执写入权威源；L0 由人工登记

  reportProgress(update: ProgressUpdate) -> Receipt

  submitResult(result: ResultSubmission) -> Receipt
      // 提交前必须校验 evidence_refs 非空且符合规范

  deliverReview(decision: ReviewDecision) -> Receipt
      // 将验收意见送达 Executor；不得由 Executor 自行调用产生 ACCEPT

  fetchEvidenceRefs(task_id: string) -> EvidenceRef[]
      // 只读；用于 Reviewer 核对证据

  health() -> AdapterHealth
      // 等级、可达性、限流状态、最近成功时间
}
```

### 3.3 通用返回与错误

```text
Receipt {
  ok          : boolean
  task_id     : string
  operation   : string
  adapter_ver : string
  recorded_by : enum(AGENT, HUMAN)
  timestamp   : datetime
  error       : ErrorInfo?
}

ErrorInfo {
  code    : enum(CAPABILITY_UNSUPPORTED, UNAUTHORIZED, RATE_LIMITED,
                 PLATFORM_UNAVAILABLE, INVALID_EVIDENCE, INVALID_STATE, TIMEOUT)
  message : string
  retryable: boolean
  fallback : enum(HUMAN_HANDOFF, RESCHEDULE, NONE)
}
```

---

## 4. 平台能力差异（设计假设，待验证）

> 下表基于各平台通用能力形态的**设计假设**，用于说明 Adapter 为何必须能力声明；实际能力以接入前核实为准，**不描述为已实现**。

| 平台 | 典型接入等级（MVP） | 可假设能力 | 不应假设的能力 | 备注 |
| --- | --- | --- | --- | --- |
| ChatGPT | L0 / L1（Custom GPT / 指令） | 读入结构化任务、输出结构化结果 | 自主持久记忆、后台主动推送 | API 能力需另行核实 |
| Claude | L0 / L1（Projects / 指令） | 读入长文档、产出结构化文本 | 自动写入外部系统 | 工具权限依环境而定 |
| Gemini | L0 / L1 | 读入任务、产出结果 | 跨平台持久状态 | 依赖具体产品形态 |
| WorkBuddy | L1（Skill）/ L2（工具链） | Skill 执行、文件与工具调用能力较强 | 拥有其他平台权限 | 本项目执行者即 WorkBuddy |
| 本地模型 | L0 / L1 | 本地文件读写、离线执行 | 联网 API、平台级身份 | 能力差异大，必须逐实例声明 |

**原则**：任何具体平台在派单前必须通过 `describe()` 或其 L0 人工等价物确认能力与风险等级，不允许以“某平台一般都能做到”为依据派发 R2/R3 任务。

---

## 5. 关键规则

### 5.1 L0 人工路径是一等公民

- L0 的“接口实现”是**人工转交卡 + 登记模板**，不是代码。
- 人工登记必须标记 `recorded_by = HUMAN`，与 Agent 自动登记区分。
- 人工路径下的证据同样必须符合 D03 evidence-spec，不能因人工而降低标准。

### 5.2 不伪造、不越权

- Adapter **不得**替 Executor 生成 ACK 或结果；只能转交与登记。
- Adapter **不得**在证据缺失时把任务推进到 SUBMITTED。
- Adapter **不得**绕过 D06 授权检查，L2/L3 的自动化能力同样受 R 分级约束。
- Reviewer 的 `ReviewDecision` 只能由 Reviewer 角色产生。

### 5.3 错误与降级

| 错误 | 处理策略 |
| --- | --- |
| CAPABILITY_UNSUPPORTED | 不派单；升级给 PM 改派或降为 L0 人工路径 |
| UNAUTHORIZED | 暂停操作，发起授权请求；未批准前不得执行 |
| RATE_LIMITED / TIMEOUT | 可重试并退避；仍失败则 RESCHEDULE 或人工交接 |
| PLATFORM_UNAVAILABLE | 切换 L0 人工兜底，保持任务状态合规 |
| INVALID_EVIDENCE | 拒绝提交，状态回退，记录原因 |
| INVALID_STATE | 拒绝转换，记录审计事件（见 D03） |

### 5.4 版本兼容

- 接口携带 `protocol_ver` 与 `adapter_ver`。
- 主版本变化时通过能力协商降级；未知字段忽略但记录告警。
- 不兼容时不静默丢弃任务，转入人工交接并记录。

---

## 6. 与三 Skill 的协作边界

```mermaid
sequenceDiagram
    participant PM as PM Skill
    participant TK as Task Mgmt
    participant AD as Agent Adapter
    participant EX as Executor (任意等级)
    participant RV as Reviewer Skill

    PM->>TK: 创建任务(验收标准/证据要求)
    TK->>AD: receiveTask(DISPATCH)
    AD->>EX: L0人工转交 / L1Skill / L2API
    EX-->>AD: 回执(ACK)
    AD->>TK: sendAcknowledgement(recorded_by)
    EX-->>AD: 进度 + 结果 + 证据
    AD->>TK: submitResult(evidence_refs)
    TK->>RV: 请求验收(VERIFYING)
    RV->>RV: 独立核对证据与标准
    RV-->>TK: ReviewDecision
    TK->>AD: deliverReview(意见)
    AD->>EX: 送达返工/通过结论
```

---

## 7. 开放问题

1. L2 API 接入是否需要在 Phase 2 先做单一平台试点，再决定是否推广？（建议：是。）
2. `CapabilitySet.max_risk_level` 由谁维护与复核？建议由项目 PM 初始化，Reviewer 定期复核。
3. L0 人工登记的“人工转交卡”模板归属：放在 `templates/` 还是协议文档？建议两者互链。
4. 是否需要为 Adapter 定义统一的“能力自检”命令，供 L1 Skill 在接单前自报能力？（建议：Phase 2 标准化。）

> 详见 `OPEN_ISSUES.md`。全部接口为设计稿，不代表已实现能力。
