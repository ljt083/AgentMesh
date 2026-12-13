# AgentMesh MVP 实施与验收规划

| 项目 | 内容 |
| --- | --- |
| 文档编号 | D07 |
| 版本 | v0.1（Phase 0 设计稿） |
| 状态 | Phase 0：设计基线已通过独立验收，PR #1 已合并并核验；正式基线冻结状态收口待最终复核（AM-P0-FREEZE-001）；Phase 1 未启动 |
| 对应阶段 | Phase 1 — Skill MVP（本文件为规划，Stage 尚未实施） |
| 相关文档 | PRD.md、system-design.md、protocol-spec.md、skill-standard.md、security-model.md |
| 文档性质 | 实施与验收规划稿，不含实现代码 |

---

## 1. MVP 目标

### 1.1 一句话目标

用**人工可控流程**验证 AgentMesh 的最小闭环：一个任务能从 PM 规划走到 Reviewer 验收并被正确关闭，全程状态合规、证据完备、职责分离、记录可追溯。

### 1.2 具体目标

1. 验证统一协议能否支撑跨角色、跨平台协作（不依赖 API 自动通信）。
2. 验证 PM / Executor / Reviewer 三 Skill 职责分离是否可执行。
3. 验证“SUBMITTED ≠ ACCEPTED”与证据强制是否被真实遵守。
4. 验证 GitHub 作为唯一事实中心能否支撑完整追溯。
5. 验证 L0 人工路径在没有 API 的情况下仍可完成闭环。
6. 验证 Workspace Adapter 抽象能屏蔽平台差异（MVP 仅实现 GitHub Provider）。
7. 为 Phase 2 协议工具化与飞书 Provider 设计验证提供依据。

### 1.3 MVP 非目标

- 不追求自动化覆盖率；不实现 Dispatcher。
- 不连接真实飞书、不实现 L2/L3 API 通信。
- 不建设平台化 UI 或多项目工作台。

---

## 2. MVP 闭环流程（必须完成）

```mermaid
flowchart TD
    A[PM 规划项目/任务] --> B[任务写入 GitHub: DRAFT→READY<br/>责任人+验收标准+证据要求]
    B --> C[派发 DISPATCHED<br/>人工转交或 Skill 读入]
    C --> D[Executor 回执 ACKNOWLEDGED]
    D --> E[执行 IN_PROGRESS / BLOCKED]
    E --> F[提交 RESULT + 证据 → SUBMITTED]
    F --> G[PM 指派独立 Reviewer → VERIFYING]
    G --> H{Reviewer 独立核验}
    H -->|全部 PASS| I[ACCEPTED: 关闭并保留验收记录]
    H -->|部分 FAIL, 可修复| J[REVISION_REQUIRED → 返工关联原任务]
    H -->|根本不满足| K[REJECTED: 记录拒绝理由]
    J --> E
    K --> L[项目复盘]
    I --> L
```

**验收红线**：任一任务若无法走完 A→L 全链，或链中出现 SUBMITTED 直跳 ACCEPTED、证据缺失、Executor 自验，则 MVP 不通过。

---

## 3. 功能清单（In Scope）

| 编号 | 功能 | 来源 | MVP 形态 |
| --- | --- | --- | --- |
| F01 | 任务创建与拆解 | D01 | 人工 / PM Skill 写入 GitHub |
| F02 | 12 状态机与合法转换 | D03 | 人工遵循 + 文档规则校验 |
| F03 | 回执登记 | D03 | L0 人工登记 / L1 Skill 输出 |
| F04 | 进度与阻塞上报 | D03 | 人工 / Skill 登记 |
| F05 | 结果提交（含证据） | D03 | RESULT 消息 + 证据引用 |
| F06 | 证据登记与校验 | D03 | 按 evidence-spec 人工核对 |
| F07 | 独立验收 | D03 | Reviewer Skill 执行 REVIEW |
| F08 | 返工关联原任务 | D03 | `revision_of` 字段 |
| F09 | 项目记忆最小集 | D01/D02 | GitHub 文档记录决策 / 术语 / 状态 |
| F10 | Workspace Adapter 接口 | D05 | 接口定义 + GitHub Provider |
| F11 | GitHub Provider | D05 | 任务 / 证据 / 验收 / ADR 落地 |
| F13 | Agent Adapter 接口 | D02 | L0 / L1 路径 |
| F14 | 权限与风险规则 | D06 | R0–R3 规则 + 人工授权记录 |
| F15 | 审计记录 | D06 | GitHub 留痕 |
| F16 | 协议与 Schema 设计稿 | D03 | 版本化文档与 Schema |

---

## 4. 模块优先级

| 优先级 | 模块 | 理由 |
| --- | --- | --- |
| P0 | Protocol + 状态机 | 一切协作的基础，必须先稳定 |
| P0 | 三 Skill（PM / Executor / Reviewer） | 角色分工的核心载体 |
| P0 | Task Management + Evidence & Review | 闭环必经路径 |
| P0 | Agent Adapter（L0/L1） | 保证无 API 也能运转 |
| P0 | Workspace Adapter + GitHub Provider | 权威事实中心 |
| P0 | 权限规则 + 审计 | 高风险操作不可缺失 |
| P1 | 项目记忆最小集 | 支持跨任务上下文，非闭环硬依赖但强烈需要 |
| P1 | 协议校验辅助脚本 | 降低人为错误；Design 阶段仅设计，工具化在 Phase 2 |
| P2 | 飞书 Provider（设计验证） | ADR-0004 要求设计，但 MVP 不接真实数据 |
| P2 | Dispatcher / Memory Skill | ADR-0003 后续 Skill |

---

## 5. 依赖关系

```mermaid
flowchart LR
    P[Protocol & Schema] --> SK[三 Skill]
    P --> TK[Task Management]
    P --> EV[Evidence & Review]
    SK --> AD[Agent Adapter L0/L1]
    SK --> TK
    SK --> EV
    TK --> EV
    AD --> WA[Workspace Adapter]
    TK --> WA
    EV --> WA
    WA --> GH[GitHub Provider]
    SEC[权限与安全规则] --> SK
    SEC --> AD
    SEC --> WA
    MEM[项目记忆最小集] --> SK
```

| 依赖 | 说明 |
| --- | --- |
| Protocol → Skill | Skill 必须先对齐协议与状态机 |
| Protocol → Task/Evidence | 状态与证据结构统一 |
| Skill → Agent Adapter | 派发与回执经 Adapter |
| Workspace → GitHub Provider | MVP 只落地 GitHub |
| 安全规则 → 全部 | 授权判定横切所有写操作 |

---

## 6. 开发阶段（Phase 1 内部顺序）

| 阶段 | 名称 | 主要工作 | 出口条件 |
| --- | --- | --- | --- |
| S1 | 协议基线冻结 | 确认 D03 文档与 Schema；建立模板 | 协议样例可被人工正确填写 |
| S2 | Skill 骨架 | 三 Skill 按 standard 建立；职责边界明确 | 职责边界自检通过 |
| S3 | GitHub 工作区 | 目录、Issue 模板、标签、证据登记约定 | 任务可在 GitHub 追踪 |
| S4 | L0 闭环演练 | 用人工转交完成 1 个完整任务 | 闭环走通，状态合规 |
| S5 | L1 辅助验证 | 至少 1 个平台用 Skill 辅助完成 | 结构化输出可用 |
| S6 | 安全与审计演练 | R2/R3 授权、撤销、紧急停止演练 | 授权记录与审计完整 |
| S7 | MVP 验收 | 按第 9 节清单逐项验收 | ChatGPT 独立审查通过 |

> 阶段顺序体现“先协议、再角色、再平台、最后闭环验证”，不把工具化提前到协议稳定之前。

---

## 7. 测试方案

### 7.1 测试类型

| 类型 | 内容 |
| --- | --- |
| 文档一致性测试 | PRD / 架构 / 协议 / Skill / 安全之间术语与规则一致 |
| 状态机测试 | 12 状态合法转换通过；非法转换被拒（尤其 SUBMITTED→ACCEPTED） |
| 职责边界测试 | PM 不执行、Executor 不自验、Reviewer 不执行 |
| 证据测试 | 空证据被拒；E1 未核验不 ACCEPT；scope 缺失被拒 |
| Schema 结构测试 | 8 个 Schema 语法合法；字段与协议文档一致 |
| L0 闭环测试 | 纯人工路径完成规划→关闭全链 |
| L1 辅助测试 | Skill 读入任务并输出结构化回执 / 结果 |
| 权限测试 | R2 项目授权、R3 逐项批准、撤销与紧急停止 |
| 可追溯测试 | 抽样任务可还原决策、证据、验收全链 |

### 7.2 关键测试用例

| 用例 ID | 场景 | 预期 |
| --- | --- | --- |
| TC-01 | 创建无验收标准的任务 | 拒绝 |
| TC-02 | SUBMITTED 直跳 ACCEPTED | 拒绝，记录 `INVALID_STATE` |
| TC-03 | Executor 写 `claim=ACCEPTED` | 拒绝 |
| TC-04 | REVIEW=ACCEPT 但存在 FAIL 条目 | 拒绝（逻辑矛盾） |
| TC-05 | 证据引用不可达 | 判 FAIL，不 ACCEPT |
| TC-06 | 返工未填 `revision_of` | 拒绝 |
| TC-07 | R2 无授权记录 | 暂停，申请授权 |
| TC-08 | R3 未逐项批准 | 不执行任何一项 |
| TC-09 | L0 人工登记回执 | `recorded_by=HUMAN`，闭环可完成 |
| TC-10 | 飞书不可用时人工交接 | 任务状态仍合规，链接登记完整 |
| TC-11 | 终态任务被要求修改 | 新建任务关联，不篡改历史 |
| TC-12 | 抽样复盘 | 可定位全部证据与验收记录 |
| TC-13 | 同一任务第 3 轮返工后仍未通过 | 转 BLOCKED 并升级 PM，不自动 REJECTED（DEC-P0-02） |
| TC-14 | MVP 中 Executor 兼任 Reviewer | 拒绝；两者必须分离（DEC-P0-01） |
| TC-15 | R2 授权超过 24 小时或资源变更 | 原授权失效，须重新授权（DEC-P0-05） |
| TC-16 | Agent 触发全局紧急停止 | 拒绝；仅人类管理员 / 安全负责人可触发（DEC-P0-03） |

---

## 8. 验收标准

MVP 验收采用“文档基线 + 运行演练”双重标准：

### 8.1 文档基线验收

| 项 | 标准 |
| --- | --- |
| 产品设计 | 定位清晰、场景完整、与 MathFilm AI 解耦 |
| 架构 | 八个逻辑模块职责清晰（六层主运行栈 + 两层横切能力）、Adapter 统一、L0–L3 明确、Provider 可扩展 |
| 协议 | 五类协议齐全、状态机明确、证据规范、版本策略明确 |
| Skill | 三角色分离、共享协议、结构规范 |
| 双平台 | 职责与权威规则明确、飞书方案与冲突处理明确 |
| 安全 | 风险分级、授权、审计、撤销、紧急停止明确 |
| 可执行 | 阶段划分清晰、未把规划写成已实现 |

### 8.2 运行演练验收

| 项 | 标准 |
| --- | --- |
| 闭环 | 至少一个任务完整走完第 2 节全链 |
| 状态合规 | 全部状态转换合法，无非授权跳变 |
| 证据 | SUBMITTED 任务证据完备率 100% |
| 独立性 | REVIEW 由非 Executor 角色执行（DEC-P0-01：MVP 中 Executor 与 Reviewer 必须分离） |
| 返工 | 返工任务可追溯到原任务与失败项；默认不超过 3 轮，超限交 PM 裁决（DEC-P0-02） |
| 记录 | 终态任务保留验收 / 关闭记录 |
| L0 人工兜底 | L0 人工闭环练通（DEC-P0-08） |
| L1 平台验证 | **至少一个真实平台的 L1 Skill-assisted 验证完成**（DEC-P0-08，强制门） |

---

## 9. MVP 功能与验收清单

> 使用方式：Phase 1 实施时逐项勾选，验收人签字；本 Phase 0 阶段仅定义清单。

| # | 检查项 | 验收方式 | 通过标准 | 状态 |
| --- | --- | --- | --- | --- |
| 1 | 协议文档与 Schema 一致 | 对照检查 | 字段 / 枚举一致 | ☐ |
| 2 | 12 状态定义齐备 | 文档 + 用例 | 全部可识别 | ☐ |
| 3 | 合法转换表覆盖全部状态 | 用例 TC-02 | 非法转换被拒 | ☐ |
| 4 | SUBMITTED≠ACCEPTED 被遵守 | 用例 TC-02 | 无直跳 | ☐ |
| 5 | 任务必须含验收标准 | 用例 TC-01 | 无标准被拒 | ☐ |
| 6 | 结果必须含证据 | 用例 TC-03/05 | 空证据被拒 | ☐ |
| 7 | Reviewer 可拒绝 | 演练 | 可产生 REJECT/REVISION | ☐ |
| 8 | 返工关联原任务 | 用例 TC-06 | `revision_of` 存在 | ☐ |
| 9 | 关闭保留验收记录 | 用例 TC-11/12 | 记录可查 | ☐ |
| 10 | 三 Skill 职责分离 | 用例 TC-03 + 用例 | 越权被拒 | ☐ |
| 11 | Agent Adapter L0 可用 | 用例 TC-09 | 人工闭环完成 | ☐ |
| 12 | Agent Adapter L1 可用 | 演练 | 结构化输出 | ☐ |
| 13 | GitHub 为权威源 | 用例 TC-12 | 状态唯一来源 | ☐ |
| 14 | 飞书文档登记链接 / 版本 | 文档检查 + 用例 TC-10 | 登记完整 | ☐ |
| 15 | R0–R3 规则落地 | 用例 TC-07/08 | 授权生效 | ☐ |
| 16 | 审计与撤销记录 | 演练 S6 | 记录完整 | ☐ |
| 17 | 未把未来能力当已实现 | 全文检索 | 无违规表述 | ☐ |
| 18 | ChatGPT 独立审查通过 | 外部审查 | 出具结论 | ☐ |
| 19 | 至少一个真实平台 L1 验证 | 演练 S5 | L1 Skill-assisted 完成且证据登记（DEC-P0-08） | ☐ |
| 20 | L0 人工闭环保留 | 演练 S4 | 人工闭环可完成（DEC-P0-08） | ☐ |
| 21 | 返工轮次上限 | 用例 TC-13 | 第 3 轮后升级 PM，不自动失败（DEC-P0-02） | ☐ |
| 22 | Executor 与 Reviewer 分离 | 用例 TC-14 | MVP 中二者不兼任（DEC-P0-01） | ☐ |

---

## 10. 风险清单

| 编号 | 风险 | 影响 | 缓解措施 |
| --- | --- | --- | --- |
| R-01 | 人工登记遗漏或延迟 | 状态不同步、追溯缺口 | 模板化登记、定期核对、记录 `recorded_by` |
| R-02 | 角色兼任导致自验 | 独立性失效 | DEC-P0-01：禁止验收自己执行的任务；MVP 中 Executor 与 Reviewer 必须分离；独立记录 |
| R-03 | 证据不足或链接失效 | 无法核验 | E1 必须核验升级；关键证据快照 |
| R-04 | 协议理解不一致 | 跨角色错配 | Schema + 样例 + 演练对齐 |
| R-05 | 飞书 API 假设与实际不符 | 后续返工 | 接入前沙箱核实；MVP 用人工路径 |
| R-06 | 无限返工 | 项目停滞 | DEC-P0-02：默认最多 3 轮，超限转 BLOCKED 交 PM 裁决，不自动失败 |
| R-07 | 权限配置错误 | 越权或阻塞 | 最小权限、授权复核、紧急停止 |
| R-08 | 把规划误读为已实现 | 错误预期 | 全文明示设计稿状态与未实现清单 |
| R-09 | GitHub 与飞书内容漂移 | 权威冲突 | 权威规则 + 链接版本登记 + 禁止覆盖 |
| R-10 | 缺少真实平台验证 | 设计偏差 | Phase 2 单一平台试点 |

---

## 11. 暂缓功能（Out of Scope）

| 功能 | 原因 |
| --- | --- |
| Dispatcher 自动派发 | ADR-0003 后续 Skill |
| L2/L3 API 自动通信 | ADR-0001 Hybrid，第一版不要求 |
| 真实飞书 API 接入 | Phase 0 禁止连接真实数据 |
| 自动双向同步 | D05 成熟阶段，禁止无控制同步 |
| Memory Skill 独立化 | ADR-0003 后续 Skill |
| Notion / Google Drive Provider | 不为未来平台过度设计 |
| 平台化工作台 / 商业化 | Phase 4/5 |

---

## 12. 已裁决事项与剩余待决

**已裁决（见 `docs/decisions/PM-DECISIONS-PHASE0.md`）**：

1. L1 验证（DEC-P0-08）：MVP **必须**至少完成一个真实平台的 L1 Skill-assisted 验证，同时保留 L0 人工闭环。下方验收清单已据此更新。
2. 返工轮次上限（DEC-P0-02）：默认最多 3 轮，超限交 PM 裁决，不自动失败。
3. 角色兼任（DEC-P0-01）：MVP 中 Executor 与 Reviewer 必须分离；R2/R3 须人类参与最终授权或复核。
4. 飞书 API（DEC-P0-09）：具体参数暂不冻结，Phase 2 接入前须核对官方文档并沙箱验证。

**剩余待决**：

1. MVP 验收由 ChatGPT 独立执行（按任务书由其最终审查）。（OI-M02，P1）
2. 证据快照在 MVP 是否为硬性要求。（OI-E01，P1）

> 详见 `OPEN_ISSUES.md`。本规划为设计稿，所有"验收"均为待执行，不代表已完成。
