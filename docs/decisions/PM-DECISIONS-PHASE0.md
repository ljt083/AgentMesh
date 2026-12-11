# PM 决策记录 — Phase 0 正式审查

| 项目 | 内容 |
| --- | --- |
| 文档编号 | DEC-P0-001 |
| 任务编号 | AM-P0-REVIEW-001 |
| 项目 | AgentMesh |
| 决策人 / PM / 最终验收人 | ChatGPT |
| 执行负责人 | WorkBuddy |
| 决策日期 | 2026-12-11 |
| 状态 | **生效（Effective）** — 不再作为开放问题等待讨论 |
| 适用范围 | Phase 0 设计基线及 Phase 1 Skill MVP 实施 |
| 相关文档 | 四项 ADR、`OPEN_ISSUES.md`、D01–D08 全部设计文档 |

---

## 1. 决策效力说明

1. 本文件记录 ChatGPT 以 PM 身份正式裁决的九项事项，决策即日起生效。
2. 九项决策已落入各设计文档正文；`OPEN_ISSUES.md` 中对应条目标记为"已裁决"，保留历史记录与决策指针，不再列为待决。
3. 本文件**不改变**已确认的 ADR-0001~0004；如与既有草稿表述冲突，以本文件为准，并已在审查中修订相关文档。
4. 决策的落地不等于实现：涉及运行时行为的条款（授权校验、返工计数、紧急停止等）在 Phase 1 按设计执行，工具化在 Phase 2 完成。

---

## 2. 九项正式决策

### DEC-P0-01（原 OI-P01）：角色兼任与验收独立性

- **决策**：PM 与 Reviewer 可以由同一 Agent 承担，但**不得验收自己执行的任务**。MVP 中 **Executor 与 Reviewer 必须分离**。**R2/R3 需要人类参与最终授权或复核**。
- **依据**：兼顾小团队角色复用与验收独立性底线。
- **落实位置**：`docs/product/PRD.md`、`docs/skills/skill-standard.md`、`skills/pm/SKILL.md`、`skills/executor/SKILL.md`、`skills/reviewer/SKILL.md`、`docs/protocol/task-lifecycle.md`、`docs/architecture/security-model.md`、`docs/product/MVP-plan.md`。
- **可执行规则**：
  1. `PM == Reviewer` 允许；`Executor == Reviewer` 禁止（MVP 硬性）。
  2. 角色兼任时，协议消息仍须以各自 `role` 分别发送，并保留独立验收记录。
  3. R2/R3 动作的最终授权或复核必须有人类参与并留痕。

### DEC-P0-02（原 OI-T06）：返工轮次上限

- **决策**：默认**最多 3 轮返工**；达到上限后**交 PM 裁决，不自动失败**。
- **依据**：防止无限返工导致项目停滞，同时保留人工判断空间。
- **落实位置**：`docs/protocol/task-lifecycle.md`、`docs/protocol/protocol-spec.md`、`docs/product/MVP-plan.md`、`OPEN_ISSUES.md`。
- **可执行规则**：
  1. 同一任务（含 `revision_of` 链）默认返工轮次上限为 3。
  2. 第 3 轮后若仍未 ACCEPTED，状态置 `BLOCKED` 并升级 PM。
  3. PM 可书面批准延长；延长记录与任务绑定，**不自动变为 REJECTED**。

### DEC-P0-03（原 OI-T08）：紧急停止触发权限

- **决策**：**人类项目管理员或安全负责人**可以触发全局紧急停止。**任何 Agent 均可报告风险并暂停自身相关操作**。
- **依据**：把全局停止权限制在可信人类主体，同时不剥夺 Agent 的自保与报告能力。
- **落实位置**：`docs/protocol/task-lifecycle.md`、`docs/architecture/security-model.md`、`skills/*/SKILL.md`、`OPEN_ISSUES.md`。
- **可执行规则**：
  1. 全局/平台级停止：仅人类项目管理员或安全负责人。
  2. Agent 级：任何 Agent 可"报告风险 + 暂停自身相关操作"，但不得触发全局停止。
  3. Agent 报告的 RISK_REPORT 必须登记审计并通知 PM。

### DEC-P0-04（原 OI-E02）：机密证据的访问控制

- **决策**：**AgentMesh 权限与 GitHub/飞书平台权限必须同时满足，取更严格者**。未经授权**不得复制或转存机密正文**。
- **依据**：内部授权不等于平台实际权限；机密数据的最小暴露原则。
- **落实位置**：`docs/protocol/evidence-spec.md`、`docs/architecture/security-model.md`、`docs/architecture/feishu-integration.md`、`docs/architecture/workspace-design.md`、`OPEN_ISSUES.md`。
- **可执行规则**：
  1. 访问判定 = AgentMesh 授权 ∧ 平台权限（逻辑与），任一不满足即拒绝。
  2. `CONFIDENTIAL` 证据默认只存引用与摘要；复制/转存正文须显式授权并记录。
  3. 平台侧权限收紧时，派生副本同步失效处理。

### DEC-P0-05（原 OI-C01）：R2 授权粒度与有效期

- **决策**：R2 默认按**单任务、单操作、单资源**授权，最长有效期 **24 小时**；超期或范围变化必须**重新授权**。
- **依据**：把高风险写操作的爆炸半径限制到最小。
- **落实位置**：`docs/architecture/security-model.md`、`docs/protocol/task.schema.json`（通过 `authorization_ref` 语义）、`skills/*/SKILL.md`、`OPEN_ISSUES.md`。
- **可执行规则**：
  1. 授权记录包含：任务 ID、操作类型、资源标识、授权人、生效/失效时间。
  2. 超过 24 小时或任务/操作/资源任一变化 → 原授权失效，须重新申请。
  3. 禁止用一条 R2 授权覆盖多个任务或多个资源。

### DEC-P0-06（原 OI-C02）：R3 批准人与双人批准

> **R1/R2 修订说明（ChatGPT 第二轮复审意见 `7611902129`，已生效）**：R1 曾把本决策扩大解释为"所有 R3 操作一律双人批准，含全局紧急停止"。该扩大是对原裁决的过度解释，现予**撤回**，恢复下列原始决策含义。紧急停止是保护性动作，不等待第二人批准，以免延误止损。本条只撤销 R1/R2 的扩大解释，不改变九项决策本身。

- **决策（原始裁决，现恢复生效）**：R3 批准人由**项目初始化时登记的人类项目管理员和安全负责人**担任。**所有 R3 操作必须逐项取得已登记人类批准人的明确批准，不得批量默认授权**；其中**高影响删除、权限变更和生产环境操作**采用**双人批准**。
- **依据**：不可逆操作需要相互独立的两个人类确认；保护性停止需要快速触发，不能被第二人批准阻塞。
- **落实位置**：`docs/architecture/security-model.md`、`skills/pm/SKILL.md`、`skills/reviewer/SKILL.md`、`OPEN_ISSUES.md`。
- **可执行规则（精确边界）**：
  1. 项目初始化登记两类批准人名单（项目管理员、安全负责人）。
  2. **所有 R3 操作**：逐项取得已登记人类批准人的明确批准；禁止批量默认授权。
  3. **强制双人批准的范围**：仅限高影响删除、权限变更、生产环境操作——须两名不同自然人批准；同一人不得同时充当两席，不得以两个身份重复签署。
  4. **紧急停止（保护性动作）**：按 DEC-P0-03，由人类项目管理员或安全负责人**单方触发即可生效**，不等待第二人批准；Agent 仅可报告风险并暂停自身操作。
  5. **恢复操作**：必须另行取得明确批准并留痕；若恢复本身涉及高影响生产 / 权限变更，按上述第 3 条双人规则执行（DEC-P0-07）。
  6. 批准记录与任务 / 操作绑定，包含批准人身份与时间；双人批准时含两名批准人各自身份与时间。

### DEC-P0-07（原 OI-C03）：全局停止后的复审与恢复

- **决策**：全局停止后由**项目管理员与安全负责人共同复审**，原则上 **1 个工作日内形成记录**；恢复操作必须**重新明确批准**。
- **依据**：停止容易恢复难，恢复必须与停止同等级别的授权。
- **落实位置**：`docs/architecture/security-model.md`、`docs/protocol/task-lifecycle.md`、`OPEN_ISSUES.md`。
- **可执行规则**：
  1. 停止事件记录触发原因、范围、触发人、时间。
  2. 双负责人共同复审，1 个工作日内形成书面记录。
  3. 恢复不是"解除标记"，而是新的显式批准操作，单独留痕。

### DEC-P0-08（原 OI-M01）：MVP 的 L1 验证与 L0 保留

- **决策**：MVP 必须至少完成**一个真实平台的 L1 Skill-assisted 验证**，同时**保留 L0 人工闭环**。
- **依据**：验证 Skill 辅助路径可用，同时确保无 API 兜底不丢失。
- **落实位置**：`docs/product/MVP-plan.md`、`docs/product/PRD.md`、`skills/executor/SKILL.md`、`OPEN_ISSUES.md`。
- **可执行规则**：
  1. MVP 验收门包含两条：L0 人工闭环练通 + 至少一个真实平台 L1 验证。
  2. L1 平台选择由 PM 在 Phase 1 启动时指定；验证结果与证据登记入仓库。
  3. L0 路径不得因 L1 验证通过而被移除或降级。

### DEC-P0-09（原 OI-W06）：飞书 API 参数暂不冻结

- **决策**：飞书 API 具体参数和限制**暂不冻结**。**Phase 2 接入前必须核对官方文档并完成沙箱验证**。
- **依据**：外部平台参数易变，当前无凭证与实测环境，冻结会制造虚假确定性。
- **落实位置**：`docs/architecture/feishu-integration.md`、`docs/architecture/workspace-design.md`、`docs/product/MVP-plan.md`、`OPEN_ISSUES.md`。
- **可执行规则**：
  1. 飞书 API 相关数值与能力继续标注"设计假设，尚未实测"。
  2. Phase 2 设置技术验证门：官方文档核对 + 沙箱验证通过后方可冻结。
  3. 在验证前，任何文档不得把飞书 API 行为写成已验证能力。

---

## 3. 决策状态对照表

| 原问题 ID | 主题 | 状态 | 决策编号 |
| --- | --- | --- | --- |
| OI-P01 | PM 与 Reviewer 兼任 | 已裁决 | DEC-P0-01 |
| OI-T06 | 返工轮次上限 | 已裁决 | DEC-P0-02 |
| OI-T08 | 紧急停止触发角色 | 已裁决 | DEC-P0-03 |
| OI-E02 | 机密证据访问控制 | 已裁决 | DEC-P0-04 |
| OI-C01 | R2 授权有效期 | 已裁决 | DEC-P0-05 |
| OI-C02 | R3 批准人 | 已裁决 | DEC-P0-06 |
| OI-C03 | 全局停止复审 | 已裁决 | DEC-P0-07 |
| OI-M01 | MVP 强制 L1 验证 | 已裁决 | DEC-P0-08 |
| OI-W06 | 飞书 API 参数核实 | 已裁决（转为技术验证门） | DEC-P0-09 |

> 已裁决事项在 `OPEN_ISSUES.md` 中保留条目并指向本文件，不再显示为未决。

---

## 4. 架构术语统一（本任务同步确认）

- 统一表述：**八个逻辑模块，其中六层构成主运行栈，两层提供横切能力。**
- 六层主运行栈：Protocol Layer、Skill Layer、Agent Adapter Layer、Workspace Layer、Task Management Layer、Evidence & Review Layer。
- 两层横切能力：Orchestration、Project Memory。
- 该统一仅为表述规范，**不改变 ADR-0001~0004 的任何决策内容**。

---

## 5. 变更控制

- 本文件记录的决策如需变更，须由 PM 签发新的决策记录并在 `CHANGELOG.md` 登记；不得直接改写已生效条目。
- 执行中发现决策与架构冲突，按任务书要求先停止相关修改并提交问题，不得自行改变已确认架构决策。
