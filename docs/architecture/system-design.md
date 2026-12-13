# AgentMesh 系统总体架构设计

| 项目 | 内容 |
| --- | --- |
| 文档编号 | D02-A |
| 版本 | v0.1（Phase 0 设计稿） |
| 状态 | Phase 0：设计基线已通过独立验收，PR #1 已合并并核验；正式基线冻结状态收口待最终复核（AM-P0-FREEZE-001）；Phase 1 未启动 |
| 相关决策 | ADR-0001（Hybrid）、ADR-0002（GitHub 事实中心）、ADR-0003（Modular Skills）、ADR-0004（双 Workspace） |
| 文档性质 | 系统架构设计文档，不含实现代码 |

---

## 1. 架构目标与原则

### 1.1 架构目标

1. 支撑**跨平台的任务分工、执行、验收闭环**，而不是消息聊天。
2. 让业务逻辑与具体平台（GitHub / 飞书 / 各 Agent 平台）**解耦**。
3. 让任务状态、证据与验收记录具有**唯一权威来源**。
4. 支持从 **L0 人工**逐步演进到 **L3 全集成**，不因假设能力而预先启用自动化。
5. 让 PM / Executor / Reviewer 三类角色**职责清晰、相互制约**。
6. 让项目记忆可跨会话、跨平台延续，同时受权限约束。
7. 让高风险操作可控、可审计、可撤销、可紧急停止。

### 1.2 设计原则

| 原则 | 说明 |
| --- | --- |
| 协议先行 | 所有跨角色、跨平台交互通过统一协议表达（见 D03） |
| 事实单一 | 任务状态以 GitHub 为权威源；其他平台为派生视图 |
| 依赖 inward | 上层依赖下层抽象，不依赖具体实现；实现通过 Adapter 注入 |
| 显式优于隐式 | 状态、责任人、验收标准、证据、授权均显式记录 |
| 人工可控兜底 | 任何自动化失效时，L0 人工路径可用 |
| 渐进自动化 | L0→L1→L2→L3 逐级验证后启用 |
| 不做未来过度设计 | Provider / Adapter 可扩展，但 MVP 只实现必要部分 |

---

## 2. 八个逻辑模块

> **统一表述（PM 已确认，见 `docs/decisions/PM-DECISIONS-PHASE0.md` §4）**：AgentMesh 采用**八个逻辑模块，其中六层构成主运行栈，两层提供横切能力**。
>
> - 六层主运行栈：Protocol Layer、Skill Layer、Agent Adapter Layer、Workspace Layer、Task Management Layer、Evidence & Review Layer。
> - 两层横切能力：Orchestration、Project Memory。
>
> 该表述为全仓库统一术语，替代早期草稿中“六层架构 / 八层架构”的分散说法；不改变 ADR-0001~0004 的任何决策内容。

```mermaid
flowchart TB
    subgraph 横切能力层
        ORCH[Orchestration Layer<br/>编排与调度层]
        MEM[Project Memory<br/>项目记忆]
    end

    subgraph 主运行栈
        PROTO[Protocol Layer<br/>统一协议层]
        SKILL[Skill Layer<br/>角色技能层]
        ADAPTER[Agent Adapter Layer<br/>Agent 接入层]
        TASK[Task Management Layer<br/>任务管理层]
        EVID[Evidence & Review Layer<br/>证据与验收层]
        WS[Workspace Layer<br/>工作空间层]
    end

    PROTO --> SKILL
    SKILL --> ADAPTER
    SKILL --> TASK
    SKILL --> EVID
    TASK --> EVID
    TASK --> WS
    EVID --> WS
    ADAPTER --> WS
    ORCH -.编排/协调.-> SKILL
    ORCH -.编排/协调.-> TASK
    MEM -.读写上下文.-> SKILL
    MEM -.读写上下文.-> TASK
    MEM -.读写上下文.-> ORCH
    WS --> GH[(GitHub<br/>事实中心)]
    WS --> FS[(飞书<br/>协作文档)]
```

### 2.1 各层职责

| 层 | 名称 | 核心职责 | 不负责 |
| --- | --- | --- | --- |
| L1 | Protocol Layer | 定义 Task / Acknowledgement / Progress / Result / Review 协议、状态机、证据规范、Schema 与版本兼容 | 不执行任务、不存储数据 |
| L2 | Skill Layer | 承载 PM / Executor / Reviewer 角色技能，定义输入、流程、输出、权限与错误处理 | 不自行宣布验收通过（Executor）、不代替执行（PM） |
| L3 | Agent Adapter Layer | 屏蔽不同 Agent 平台差异，统一收发任务/回执/结果，声明 L0–L3 接入等级与能力 | 不改变任务语义、不伪造证据 |
| L4 | Task Management Layer | 任务创建、拆解、状态转换校验、依赖与责任人管理、派发记录 | 不判断交付质量 |
| L5 | Evidence & Review Layer | 证据登记与校验、Review 流程、拒绝/返工/关闭记录 | 不产出交付物 |
| L6 | Workspace Layer | 统一工作空间抽象；对接 GitHub Provider 与飞书 Provider；管理元数据、版本、权限、同步状态 | 不决定业务权威规则（规则来自协议与 ADR-0002/0004） |
| X1 | Orchestration Layer | 项目级规划、任务依赖协调、进度汇总、阻塞升级、人工介入点管理 | 不替代 PM 做验收判断、不直接执行任务 |
| X2 | Project Memory | 跨会话记录决策、术语、约定、历史与经验；按权限提供上下文 | 不作为任务状态的权威源 |

### 2.2 关键依赖关系

```mermaid
flowchart LR
    P[Protocol] --> S[Skill]
    P --> T[Task]
    P --> E[Evidence&Review]
    S --> A[Agent Adapter]
    S --> T
    S --> E
    A --> W[Workspace]
    T --> W
    E --> W
    O[Orchestration] --> S
    O --> T
    M[Memory] --> S
    M --> O
    W --> GH[GitHub Provider]
    W --> F[Feishu Provider]
```

- **Protocol 是被依赖最底层**：Skill、Task、Evidence 都必须遵循同一协议，保证“三个 Skill 共享统一协议”。
- **Workspace 是被依赖最底层的基础设施**：所有持久化经 Workspace，避免业务层与平台耦合。
- **Orchestration 与 Memory 是横切**：它们读取/协调其他层，但不拥有状态权威。

### 2.3 数据流：一次完整任务闭环

| 步骤 | 触发 | 层间流转 | 权威写入 |
| --- | --- | --- | --- |
| 1 规划 | PM Skill | Orchestration → Memory → Task → Workspace | GitHub（任务与规划） |
| 2 派发 | Task 状态 DISPATCHED | Task → Agent Adapter → 目标 Agent | GitHub（状态） |
| 3 回执 | Executor 确认 | Agent Adapter → Skill → Task → Workspace | GitHub（ACK） |
| 4 执行 | 进度 / 阻塞 | Skill → Task / Memory → Workspace | GitHub（进度） |
| 5 提交 | RESULT + 证据 | Skill → Evidence → Workspace | GitHub（结果与证据） |
| 6 验收 | Reviewer 检查 | Skill → Evidence → Task → Workspace | GitHub（VERIFYING→结论） |
| 7 返工 / 关闭 | REVISION_REQUIRED / ACCEPTED | Task → Workspace → Memory | GitHub（验收记录） |

---

## 3. 逻辑组件视图

```mermaid
flowchart TB
    subgraph 参与者
        PM[PM / 项目负责人]
        EX[Executor Agents<br/>ChatGPT / Claude / Gemini / WorkBuddy / 本地模型]
        RV[Reviewer Agent]
    end

    subgraph AgentMesh 系统
        direction TB
        SK[Skills: PM / Executor / Reviewer]
        AD[Agent Adapter: L0-L3]
        OR[Orchestration]
        TK[Task Management<br/>12 状态机]
        EV[Evidence & Review]
        MM[Project Memory]
        WS[Workspace Adapter]
        PR[Protocol & Schemas]
    end

    subgraph 存储与协作平台
        GH[(GitHub)]
        FS[(飞书文档)]
    end

    PM --> SK
    EX --> AD
    RV --> SK
    AD --> SK
    SK --> OR
    SK --> TK
    SK --> EV
    OR --> TK
    TK --> EV
    SK --> MM
    WS --> GH
    WS --> FS
    TK --> WS
    EV --> WS
    MM --> WS
    PR -.约束.-> SK
    PR -.约束.-> TK
    PR -.约束.-> EV
```

---

## 4. 权威与一致性模型

### 4.1 权威规则摘要

| 数据类别 | 权威位置 | 说明 |
| --- | --- | --- |
| 任务状态与历史 | GitHub | 唯一事实中心（ADR-0002） |
| 协议、Schema、ADR | GitHub | 版本化治理 |
| 代码、测试报告、交付证据 | GitHub | 可追溯 |
| 验收记录 | GitHub | 任务关闭后保留 |
| 正式中文协作文档 | 飞书 | 可通过评审，但须在 GitHub 登记链接与版本 |
| 项目记忆 | GitHub（主）+ 飞书（可读镜像） | 记忆不覆盖任务状态 |

### 4.2 一致性原则

- 飞书侧出现的任务状态变化**不得反向覆盖** GitHub 权威状态。
- 未来同步须带版本与冲突检测，禁止“最后写入覆盖”（详见 D05）。
- MVP 阶段一致性依赖人工登记与核对，不依赖自动同步。

---

## 5. 安全与权限在架构中的位置

- 权限判定作为**横切关注点**：Skill 执行动作前，由 Orchestration / Task 层根据 D06 的 R0–R3 规则检查授权。
- Agent Adapter 传递的是**请求与结果**，不绕过授权；L2/L3 自动化能力不得跳过 R2/R3 授权。
- 内部授权与平台实际操作权限分离：AgentMesh 批准某项 R2 操作，不代表其自动拥有 GitHub push 或飞书编辑权限。
- 审计事件由 Evidence & Review 与 Workspace 共同落盘，进入 GitHub 审计记录。

---

## 6. 扩展性与演进

| 阶段 | 架构演进 |
| --- | --- |
| Phase 1 MVP | 协议 + 三 Skill + Agent Adapter(L0/L1) + Workspace Adapter(GitHub 实现) + 最小项目记忆 |
| Phase 2 | Schema 校验工具化、证据自动化采集、飞书 Provider 设计验证 |
| Phase 3 | Dispatcher 自动派发（L2）、半自动编排、单向同步 |
| Phase 4 | 多项目平台化、受控双向同步、冲突检测与版本恢复（L3） |
| Phase 5 | 商业化能力与治理增强 |

扩展机制：新增 Agent 平台 → 实现 Agent Adapter；新增文档平台 → 实现 Workspace Provider；新增角色 → 实现 Skill 并遵循同一协议。**不修改核心协议即可扩展**。

---

## 7. 明确不做的事（架构边界）

1. 不实现统一聊天前端。
2. 不实现模型推理 / 训练。
3. 不实现全自动跨 Agent API 互通（Phase 0/1）。
4. 不在 Workspace 层做无控制双向同步。
5. 不把未来 Provider / Dispatcher / Memory Skill 写成已实现模块；它们在本设计中仅为扩展点或后续阶段规划。
6. 不连接真实飞书、不写业务代码、不实现 API。（仓库治理说明：AgentMesh 仓库已初始化并推送到 GitHub，本条仅约束架构设计范围，不再表示仓库未初始化。）

---

## 8. 剩余开放问题

1. Orchestration 层在 Phase 1 是否需要独立实现，还是由 PM Skill 承担基础编排职责？（建议：Phase 1 由 PM Skill 承担最小编排，独立 Orchestration 在 Phase 3 引入。见 `OPEN_ISSUES.md` OI-A01。）
2. Project Memory 的持久化是否完全落在 GitHub，还是引入独立存储？（建议：Phase 1 落 GitHub，后续评估。见 OI-A02。）

> 原第 3 项“六层主栈 + 两层横切表述是否补记”已由 PM 统一为“八个逻辑模块”术语（见 `PM-DECISIONS-PHASE0.md` §4），不再作为开放问题。
>
> 其余事项详见 `OPEN_ISSUES.md`，均为待决事项，不代表已实现能力。
