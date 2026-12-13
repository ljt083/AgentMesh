# Changelog

本文件记录 AgentMesh 项目文档与设计的变更。格式参考 Keep a Changelog，版本号为设计基线版本。

> 历史版本条目保留当时的状态表述，仅代表该版本发布时的事实；**当前状态以 `[0.4.0]` 及 README / ROADMAP / PHASE0_HANDOVER 为准**。

## [Unreleased]

_暂无_

## [0.4.0] — 2026-12-13 — AM-P0-FREEZE-002 正式冻结状态同步

> 本版本**仅同步状态文案与索引**，不是设计变更；九项 PM 决策、四项 ADR、协议 / Schema / Skill 实质内容均未改动。

### Changed（状态同步）

- **任务编号**：AM-P0-FREEZE-002；执行授权见 PR #2 评论 `7665238465`。
- **状态基准**：PR #2（状态收口 PR）已合并至 `main`，Merge Commit `b2e28be6f814522a98b300a9c3faf42a159fc3d2`，ChatGPT 已直接核验 `main` HEAD；D01–D08 已通过独立验收，PR #1 亦已合并并核验。
- **正式状态**：**Phase 0 设计基线已正式冻结；Phase 1 尚未启动。**正式冻结状态同步 PR #3 已合并至 `main` 并核验，Merge Commit `d189b9c4d2b94a534908ed3421591c7dd50a66f0`（head `aba0fffceee0e49a22c814016dbef8162bee4bc5`，2026-12-13 13:18 北京时间）。
- **范围**：全仓库当前状态字段、版本索引与相关文件清单同步为正式冻结口径；历史版本条目与审查过程记录保留并标注为历史事实。
- **验证门状态未变**：VG-01（Phase 2）、VG-02（Phase 2）、VG-03（Phase 1 S5）均未完成；WorkBuddy 是 Phase 1 L1 指定试点平台，尚未通过真实 L1 验证。
- **冻结含义**：只表示设计基线定稿，不代表业务功能已实现或技术验证门已通过。

## [0.3.0] — 2026-12-13 — AM-P0-FREEZE-001 状态文档收口（历史记录）

> 以下为 AM-P0-FREEZE-001 当时的状态快照；该收口 PR #2 后续已合并并核验，正式冻结由 `[0.4.0]` 同步。

> 本版本**仅更新状态说明**，不是设计变更；九项 PM 决策、四项 ADR、协议 / Schema / Skill 实质内容均未改动。

### Added / Changed（状态收口）

- **任务编号**：AM-P0-FREEZE-001。
- **状态基准**：Phase 0 D01–D08 设计基线已通过 ChatGPT 独立设计验收（PR #1 评论 `7612791915`）；PR #1 已合并至 `main`。
- **合并依据**：PR #1；Merge Commit `310222fde072a93d9fa764d7d9cefc06ab885911`；合并内容已通过 ChatGPT 独立核验（项目负责人状态基准）。
- **本次状态文档收口 Commit**：`1ec2a4c0497134902208f9005aa7ef5405f5b9cd`（**区别于原始设计合并 Commit** `310222fde072a93d9fa764d7d9cefc06ab885911`）。
- **本次状态收口 PR**：#2（https://github.com/ljt083/AgentMesh/pull/2）。
- **验证门状态未变**：VG-01（Phase 2）、VG-02（Phase 2）、VG-03（Phase 1 S5）均未完成；WorkBuddy 是 Phase 1 L1 试点平台，尚未通过 L1 验证。
- **Phase 1**：未启动；S1–S7 仅为未来计划。
- **冻结边界**：本次只做状态文档收口，正式冻结的最终确认待 ChatGPT 复核与项目负责人决定，本版本不宣称冻结已完成。

## [0.2.2] — 2026-12-11 — ChatGPT 第二轮复审意见修订（PR #1 评论 7611902129）

### Changed（修订）

- **R3 双人批准边界恢复**：撤回 0.2.1 的"所有 R3 一律双人（含紧急停止）"扩大解释，恢复原始裁决——所有 R3 逐项人类批准；双人批准仅限高影响删除 / 权限变更 / 生产操作；紧急停止为保护性动作，单方触发即可；恢复另行批准（涉高影响变更时双人）。同步 PM-DECISIONS、security-model §4.2/§8/§9、pm/reviewer SKILL。
- **授权引用空值漏洞（安全加固）**：`task.schema.json` 的 R2/R3 `then` 增加 `authorization_ref` 非空字符串约束（`type:string + minLength:1`），null / 空字符串 / 缺失均被真实实例验证拒绝。
- **revision_of 描述一致性**：`result.schema.json` 返工分支 `$ref` 到 TaskId 定义（pattern 真正执行），描述与约束一致。
- **Schema 检查器升级**：`tests/schema_check.py` 从文本锚点搜索升级为纯 Python Draft-07 子集**真实实例验证器**——10 正例 + 14 反例 + 46 处 $ref 解析 + 回归测试（移除约束→FAIL），证明错误输入确实过不了关。诚实声明为设计期子集求值器，ajv 认证仍属 VG-02。
- **review 返工意见加固**：REVISION_REQUIRED 时 `comments` 强制非空、`revision_of` 强制 TaskId 格式（由负例暴露的缺口）。
- **审查报告**：统计口径修正为 R2=+450/-183（`git diff c1f3447..52509560 --stat`），新增 R3 轮次与逐项证据。

### Notes

- 本版本不改变四项 ADR；基线未冻结，等待 ChatGPT 复审（历史状态，已由 v0.4.0 正式冻结状态取代）。

## [0.2.1] — 2026-12-11 — ChatGPT 审查意见修订（PR #1 评论 7609115141）

### Changed（修订）

- **R3 双人批准范围**：PM-DECISIONS DEC-P0-06 追加适用范围澄清，`security-model.md` §4.2/§9 与 pm/reviewer SKILL 统一为"所有 R3 操作双人逐项批准"，不缩窄为高影响三类。
- **协议 Schema 角色约束**：5 个协议 Schema 新增 `role` const（TASK=PM、ACK/PROGRESS/RESULT=EXECUTOR、REVIEW=REVIEWER），`protocol-spec.md` 新增 §4.0 角色约束表。
- **返工条件必填**：`result.schema.json` / `review.schema.json` 用 Draft-07 `if/then` 强制 `revision_of` 条件必填，统一两种返工模式（`rework_mode`），不再仅靠文字描述。
- **$ref 检查器**：`tests/schema_check.py` 重写为递归解析文件 + JSON Pointer，覆盖 envelope，未知引用非零退出；新增角色/条件约束校验与负向测试。
- **文档状态**：D01–D08 文档头统一为"Phase 0 审查修订稿，待最终验收（基线未冻结）"。
- **审查报告**：`PHASE0_REVIEW_REPORT.md` 重写，区分 R1/R2 两轮、逐项记录六项意见证据，所有结论标注为执行方自检。

### Notes

- 本版本继续在 `phase0/design-review` 分支，提交新 Commit 至 PR #1，**不自行合并**，等待 ChatGPT 复审。
- PATCH 级修订：措辞、约束强度校准与状态同步，未改变已确认 ADR 与九项决策实质。

## [0.2.0] — 2026-12-11 — Phase 0 正式设计审查与基线完善（AM-P0-REVIEW-001）

### Added（新增）

- `docs/decisions/PM-DECISIONS-PHASE0.md`：九项已生效 PM 决策记录（DEC-P0-01~09）。
- `reports/phase0/PHASE0_REVIEW_REPORT.md`：审查报告（修改清单、决策落实、一致性检查、自检）。
- `tasks/phase0/PHASE0_DESIGN_TASK.md`、`reports/phase0/DESIGN_TASK_ACK.md`：D01–D08 任务书与正式接单回执。

### Changed（修订）

- 落实九项 PM 决策到 D01–D08：角色兼任与验收独立性、3 轮返工上限、紧急停止权限、机密双权限取严、R2 24 小时授权、R3 双人批准、停止后复审恢复、MVP 强制 L1 验证、飞书 API 暂不冻结。
- 统一架构术语为"八个逻辑模块（六层主运行栈 + 两层横切能力）"，涉及 README、system-design、MVP-plan、架构图与历史回执。
- `OPEN_ISSUES.md` v0.2：九项已裁决事项移入"已裁决"区并指向决策文件；未解决事项保留责任人、影响与验证阶段；新增技术验证门 VG-01~03。
- 根目录 `DESIGN_TASK_ACK.md` 标记为历史文件，规范位置改为 `reports/phase0/DESIGN_TASK_ACK.md`。
- 修正 README / PHASE0_HANDOVER / security-model 中关于"未初始化 Git / 未推送远程"的过期描述。
- 三个 `SKILL.md` 版本由 0.1.0 升至 0.2.0，落实决策边界。

### Notes

- 本版本在工作分支 `phase0/design-review` 提交 PR 至 main，**不自行合并**，等待 ChatGPT 独立审查。
- 提交不等于验收通过；基线冻结以 ChatGPT 审查结论为准。

## [0.1.0] — 2026-12-10 — Phase 0 设计基线初稿

### Added（新增）

- `DESIGN_TASK_ACK.md`：设计任务回执。
- `docs/product/PRD.md`（D01）：产品定位、三类场景、10 项需求、成功指标、与多 Agent 对话工具的边界。
- `docs/architecture/system-design.md`（D02-A）：八层逻辑架构、模块职责与依赖、权威与一致性模型。
- `docs/architecture/agent-adapter.md`（D02-B）：统一 Agent Adapter 接口设计稿、L0–L3 接入等级、平台能力差异、错误与降级。
- `docs/protocol/protocol-spec.md`（D03-A）：五类协议、统一信封、版本兼容策略与协议样例。
- `docs/protocol/task-lifecycle.md`（D03-B）：12 状态与合法转换、非法转换、返工机制、关闭记录保留。
- `docs/protocol/evidence-spec.md`（D03-C）：证据类型、证据对象、E0–E3 充分性等级、核验流程与禁止做法。
- `schemas/`：8 个 JSON Schema 设计稿及说明（已通过 JSON 格式校验）。
- `docs/skills/skill-standard.md`（D04-A）：Skill 命名、Frontmatter、职责边界、测试与版本规范。
- `skills/pm/SKILL.md`、`skills/executor/SKILL.md`、`skills/reviewer/SKILL.md`：三个角色 Skill 设计稿。
- `docs/architecture/workspace-design.md`（D05-A）：统一 Workspace 抽象、双平台架构、权威规则、三阶段同步策略与异常处理矩阵。
- `docs/architecture/feishu-integration.md`（D05-B）：飞书接入设计假设、文档与 ID 管理、权限令牌、版本附件、重试与人工交接；明确本阶段不连接真实飞书。
- `docs/architecture/security-model.md`（D06）：R0–R3 风险分级、身份 / 能力 / 工具 / 项目 / 数据权限、授权、审计、撤销、紧急停止与安全权限矩阵。
- `docs/product/MVP-plan.md`（D07）：MVP 闭环、功能清单、优先级、依赖、阶段、测试方案、验收清单、风险与暂缓功能。
- `docs/decisions/ADR-0001.md` ~ `ADR-0004.md`（D08）：Hybrid 协作、GitHub 事实中心、Modular Skills、GitHub + 飞书工作空间。
- `ROADMAP.md`、`README.md`：项目入口与发展路线。
- `OPEN_ISSUES.md`：未解决问题与待 PM 决策事项。
- `PHASE0_HANDOVER.md`：完工交接与自检结果。

### Notes（说明）

- 本版本**不包含**任何业务代码、API 实现、Git 初始化 / 推送或真实飞书数据连接。
- 已确认的 ADR-0001~0004 原样记录，未擅自改变。
- 飞书 API 能力与平台权限均为设计假设，标注为待验证。
- 尚未由 ChatGPT 独立审查，基线未冻结；交接不等于验收通过。

---

## 版本约定

- `MAJOR`：设计基线结构性变更（架构 / 协议主版本变化）。
- `MINOR`：新增设计文档或能力规划，不改变既有决策。
- `PATCH`：措辞修正、格式调整、错漏订正。

> 后续阶段（Phase 1+）的实施变更另行记录，并与本设计基线版本建立对应关系。
