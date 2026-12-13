# AgentMesh Modular Skill 标准

| 项目 | 内容 |
| --- | --- |
| 文档编号 | D04-A |
| 版本 | v0.1（Phase 0 设计稿） |
| 状态 | Phase 0：设计基线已通过独立验收，PR #1 已合并并核验；正式基线冻结状态收口待最终复核（AM-P0-FREEZE-001）；Phase 1 未启动 |
| 相关决策 | ADR-0003（Modular Skills） |
| 相关文档 | protocol-spec.md、task-lifecycle.md、agent-adapter.md、security-model.md |
| 文档性质 | Skill 设计规范，不含运行代码 |

---

## 1. 适用范围与设计原则

本标准约束所有 AgentMesh Skill 的结构与行为。第一批三个 Skill：

- `AgentMesh PM Skill`（规划、分工、协调、验收发起）
- `AgentMesh Executor Skill`（接单、执行、提交）
- `AgentMesh Reviewer Skill`（独立检查与验收）

后续按 ADR-0003 增加 `Memory Skill`、`Dispatcher Skill`。

### 设计原则

| 原则 | 说明 |
| --- | --- |
| 共享统一协议 | 三个 Skill 必须使用同一协议（D03）与同一状态机 |
| 职责单一 | 每个 Skill 只做本角色的事；PM 不执行、Executor 不自验 |
| 独立维护 | 每个 Skill 可独立测试、独立升级，不互相直接调用内部逻辑 |
| 显式授权 | 任何 R2/R3 动作须先取得授权，见 D06 |
| 协议兼容声明 | 每个 Skill 声明支持的协议版本，未知版本转人工 |
| 可测试 | 每个 Skill 有独立测试用例与通过标准 |

---

## 2. 命名规则

| 对象 | 规则 | 示例 |
| --- | --- | --- |
| Skill 目录 | `skills/<role>/`，role 小写 | `skills/pm/`、`skills/executor/`、`skills/reviewer/` |
| Skill 入口 | `SKILL.md` | `skills/pm/SKILL.md` |
| Skill 显示名 | `AgentMesh <Role> Skill` | `AgentMesh PM Skill` |
| 内部标识 | `agentmesh-<role>` | `agentmesh-pm` |
| 版本 | `MAJOR.MINOR.PATCH` | `0.1.0` |
| 测试目录 | `tests/<role>/` | `tests/reviewer/` |

> Role 只允许 `pm` / `executor` / `reviewer`（第一批）与后续 `memory` / `dispatcher`。新增角色须更新本协议文档并经 PM 批准。

---

## 3. Frontmatter 标准

每个 `SKILL.md` 顶部必须使用 YAML Frontmatter，字段如下：

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `name` | 是 | string | 显示名，如 `AgentMesh PM Skill` |
| `id` | 是 | string | 内部标识，如 `agentmesh-pm` |
| `role` | 是 | enum | `PM` / `EXECUTOR` / `REVIEWER` |
| `version` | 是 | string | `MAJOR.MINOR.PATCH` |
| `protocol_compat` | 是 | string | 支持的协议版本，如 `1.0` |
| `integration_level` | 是 | string | 该 Skill 面向的接入等级范围，如 `L0,L1,L2,L3` |
| `risk_ceiling` | 是 | enum | 该 Skill 允许的最高风险等级（R0–R3） |
| `permissions` | 是 | list | 所需权限声明（只读 / 任务写 / 证据写 / 验收写…） |
| `can_execute_task` | 是 | boolean | 是否可产出交付物（仅 Executor 为 true） |
| `can_accept` | 是 | boolean | 是否可给出 ACCEPT（仅 Reviewer 为 true） |
| `description` | 是 | string | 一句话说明用途，含触发场景 |
| `author` | 否 | string | 维护者 |
| `dependencies` | 否 | list | 依赖的 Skill / Adapter / Schema |

### 3.1 Frontmatter 示例骨架

```yaml
---
name: AgentMesh <Role> Skill
id: agentmesh-<role>
role: <PM|EXECUTOR|REVIEWER>
version: 0.1.0
protocol_compat: "1.0"
integration_level: "L0,L1"
risk_ceiling: R1
permissions:
  - protocol.read
  - task.write
  - workspace.read
can_execute_task: false
can_accept: false
description: <一句话说明>
author: AgentMesh
dependencies:
  - agent-adapter
  - schemas/common.schema.json
---
```

---

## 4. 目录结构规范

```text
skills/<role>/
├── SKILL.md                 # 入口：Frontmatter + 角色定义 + 流程 + 输出 + 约束
├── prompts/                 # 可选：角色指令模板（设计稿）
├── templates/               # 可选：输入/输出模板（设计稿）
└── tests/                   # 可选：该 Skill 的测试用例说明
```

> Phase 0 只交付 `SKILL.md`；`prompts/`、`templates/`、`tests/` 为后续阶段目录规划，不创建空内容充数。全局测试说明见 `tests/`（项目根）。

---

## 5. 角色定义与职责边界

| 能力 | PM Skill | Executor Skill | Reviewer Skill |
| --- | --- | --- | --- |
| 创建 / 拆解任务 | ✅ | ❌ | ❌ |
| 定义验收标准 | ✅ | ❌ | ❌（只在 REVIEW 中引用） |
| 派发任务 | ✅ | ❌ | ❌ |
| 产出交付物 | ❌ | ✅ | ❌ |
| 提交结果与证据 | ❌ | ✅ | ❌ |
| 上报进度 / 阻塞 | ❌ | ✅ | ❌ |
| 发起 VERIFYING | ✅ | ❌ | ❌ |
| 给出 ACCEPT / REJECT / 返工结论 | ❌ | ❌ | ✅ |
| 关闭任务 | ✅（基于 REVIEW 结论） | ❌ | ❌ |
| 修改验收标准以迁就交付 | ❌ | ❌ | ❌ |
| 自我验收 | ❌ | ❌（硬性禁止） | ❌（不执行任务） |

### 5.1 硬性禁止

1. **PM Skill 不得代替 Executor 执行任务或产出交付物**。
2. **Executor Skill 不得宣布验收通过**，只能提交 `SUBMITTED_FOR_REVIEW`。
3. Reviewer Skill 不得亲自执行被验收的任务；发现职责冲突须声明并回避。
4. 任何 Skill 不得绕过 R2/R3 授权。
5. 任何 Skill 不得伪造证据或状态转换。
6. **不得验收自己执行的任务**（DEC-P0-01）：PM 与 Reviewer 可由同一 Agent 承担，但**MVP 中 Executor 与 Reviewer 必须分离**；兼任时须以对应 `role` 分别发送协议消息并保留独立验收记录。
7. 任何 Agent 不得触发全局紧急停止（DEC-P0-03）：仅可报告风险并暂停自身相关操作。

**R2/R3 人类参与（DEC-P0-01 / 05 / 06）**：R2/R3 的最终授权或复核须有人类参与；R2 授权最长 24 小时、按单任务 / 单操作 / 单资源；R3 高影响操作须双人批准（项目管理员 + 安全负责人）。

---

## 6. 输入格式

所有 Skill 的输入必须是符合 D03 的协议消息（信封 + payload）。

| Skill | 接受的消息类型 | 典型任务状态 |
| --- | --- | --- |
| PM | TASK、ACKNOWLEDGEMENT（拒绝）、REVIEW、PROGRESS（阻塞升级） | DRAFT / READY / REVISION_REQUIRED / BLOCKED |
| Executor | TASK（DISPATCH）、REVIEW（返工意见） | DISPATCHED / REVISION_REQUIRED |
| Reviewer | RESULT（验收请求）、TASK（验收标准） | SUBMITTED → VERIFYING |

输入校验失败时：不执行、记录错误、发回 `Receipt(ok=false)` 并说明原因。

---

## 7. 通用执行流程

```mermaid
flowchart TD
    A[接收协议消息] --> B[校验信封与协议版本]
    B --> C{版本兼容?}
    C -->|MAJOR 不兼容| Z[转人工交接 + 记录告警]
    C -->|兼容| D[校验角色与职责边界]
    D --> E{角色匹配且未被禁止?}
    E -->|否| Z2[拒绝执行 + INVALID_ROLE 错误]
    E -->|是| F[检查风险等级与授权]
    F --> G{需要授权且未取得?}
    G -->|是| H[发起授权请求并暂停]
    G -->|否| I[执行角色专属流程]
    I --> J[生成协议输出消息]
    J --> K[写入 Workspace (GitHub 权威)]
    K --> L[返回 Receipt 并记录审计]
```

---

## 8. 输出格式

- 输出必须是符合 D03 的协议消息，携带完整信封。
- 每次执行返回 `Receipt`，包含 `ok`、`task_id`、`operation`、`recorded_by`、`timestamp`、`error?`。
- 输出状态只能按 task-lifecycle.md 的合法转换推进。
- Executor 输出的 `self_check.claim` 固定为 `SUBMITTED_FOR_REVIEW`。
- Reviewer 输出的 `decision` 只能是 `ACCEPT` / `REJECT` / `REVISION_REQUIRED`。

---

## 9. 错误处理

| 错误码 | 含义 | Skill 行为 |
| --- | --- | --- |
| `INVALID_STATE` | 非法状态转换 | 拒绝、保持原状态、记录审计 |
| `INVALID_EVIDENCE` | 证据缺失或格式错误 | 拒绝提交，要求补充 |
| `INVALID_ROLE` | 角色越权（如 Executor 请求验收通过） | 拒绝并记录 |
| `UNAUTHORIZED` | R2/R3 未授权 | 暂停并发起授权请求 |
| `PROTOCOL_INCOMPATIBLE` | 主版本不兼容 | 转人工交接 |
| `CAPABILITY_UNSUPPORTED` | Agent 能力不足 | 建议改派或降级为 L0 |
| `PLATFORM_UNAVAILABLE` | 平台不可用 | 人工兜底，任务状态保持合规 |

通用原则：**失败不掩盖、不静默降级、不伪造成功**。

---

## 10. 权限要求

- 每个 Skill 在 Frontmatter 声明 `permissions` 与 `risk_ceiling`。
- 实际执行前按 D06 检查授权；内部授权不等于 GitHub / 飞书平台实际权限。
- L0 人工路径下由人类操作员核对权限并登记 `recorded_by=HUMAN`。
- 权限不足时必须暂停，不得以“方便推进”为由越权。

---

## 11. 协议兼容性

- Skill 必须声明 `protocol_compat`；只处理声明范围内版本。
- MINOR 差异：忽略未知字段并告警；MAJOR 差异：转人工协商。
- Skill 升级若改变协议消息结构，须同步更新 `protocol_compat` 与 `CHANGELOG.md`。
- 三个 Skill 必须同时兼容当前协议基线，禁止某个 Skill 私自扩展协议字段。

---

## 12. 测试规范

### 12.1 必须的测试类别

| 类别 | 内容 |
| --- | --- |
| 正面路径 | 合法输入 → 合法输出 → 状态正确推进 |
| 职责边界 | PM 试图执行任务被拒；Executor 试图 ACCEPT 被拒；Reviewer 试图执行任务被拒 |
| 状态机 | 全部 12 状态与非法转换被拒（尤其 SUBMITTED→ACCEPTED） |
| 证据校验 | 空证据提交被拒；证据缺 scope 被拒 |
| 协议版本 | 同版本、MINOR 差异、MAJOR 不兼容三类 |
| 权限 | R2/R3 未授权被暂停；撤销后停止 |
| L0 人工 | 人工登记路径可完成闭环，`recorded_by=HUMAN` |

### 12.2 通过标准

- 所有测试用例有明确预期输出（消息类型 + 状态 + Receipt）。
- 职责边界测试必须全部通过，否则不得进入 MVP。
- 每个 Skill 独立可测，不依赖另外两个 Skill 的内部实现。

---

## 13. 版本管理

- Skill 版本 `MAJOR.MINOR.PATCH`：
  - PATCH：文案 / 模板修订，不改变行为；
  - MINOR：新增能力，向后兼容；
  - MAJOR：改变输入输出或职责边界。
- 每次发布须更新 `CHANGELOG.md` 与本文件中对应 Skill 的版本引用。
- 不允许三个 Skill 共享一个隐式版本；各自独立版本，但必须兼容同一协议版本。

---

## 14. 自检清单（交付前）

| 检查项 | 结果 |
| --- | --- |
| 三个 SKILL.md 均含完整 Frontmatter | ✅ |
| 三者均声明 `protocol_compat: 1.0` | ✅ |
| PM `can_execute_task=false`、Executor `can_accept=false`、Reviewer `can_accept=true` | ✅ |
| 职责边界硬性禁止已在各 Skill 中写明 | ✅ |
| 输出只使用 D03 协议消息 | ✅ |
| 测试规范覆盖职责边界与状态机 | ✅ |
| 未把未来 Skill（Memory / Dispatcher）写成已实现 | ✅ |

---

## 15. 开放问题

1. Frontmatter 字段是否需要在 Phase 2 由工具实际解析并校验？
2. L0 人工登记的 Skill 行为是否需要额外 `manual_witness` 字段？
3. Skill 版本与协议版本的兼容矩阵是否需要独立文件维护？

> 详见 `OPEN_ISSUES.md`。本标准为设计稿。
