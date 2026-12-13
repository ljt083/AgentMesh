# OPEN_ISSUES.md — 未解决问题清单

| 项目 | 内容 |
| --- | --- |
| 版本 | v0.3（Phase 0 设计基线已正式冻结；PR #1、PR #2 与 PR #3 均已合并并核验） |
| 状态 | 已按 ChatGPT 正式 PM 决策更新；已裁决项保留历史并指向决策文件 |
| 决策依据 | `docs/decisions/PM-DECISIONS-PHASE0.md`（九项已生效决策） |
| 说明 | 已裁决事项**不再是待决问题**，但保留条目与历史以满足"不删除历史设计依据"的要求；未解决事项保留责任人、影响与计划验证阶段 |
| 优先级 | P0 阻塞后续实施；P1 影响具体设计；P2 可延后 |

---

## 0. 已裁决事项（保留历史，不再待决）

以下九项由 ChatGPT 以 PM 身份正式裁决，自 2026-12-11 起生效。原条目保留于此仅供追溯，**决策以 `docs/decisions/PM-DECISIONS-PHASE0.md` 为准**。

| 原 ID | 主题 | 状态 | 决策 | 落实文档 |
| --- | --- | --- | --- | --- |
| OI-P01 | PM 与 Reviewer 兼任 | ✅ 已裁决 | DEC-P0-01：可兼任但不得验收自己执行的任务；MVP 中 Executor 与 Reviewer 必须分离；R2/R3 须人类参与授权或复核 | PRD、skill-standard、三 SKILL、task-lifecycle、security-model、MVP-plan |
| OI-T06 | 返工轮次上限 | ✅ 已裁决 | DEC-P0-02：默认最多 3 轮，超限交 PM 裁决，不自动失败 | task-lifecycle、MVP-plan、pm/SKILL、CHANGELOG |
| OI-T08 | 紧急停止触发角色 | ✅ 已裁决 | DEC-P0-03：人类管理员/安全负责人可触发全局停止；任何 Agent 可报风险并暂停自身 | task-lifecycle、security-model、三 SKILL |
| OI-E02 | 机密证据访问控制 | ✅ 已裁决 | DEC-P0-04：AgentMesh 与平台权限同时满足取更严格者；未授权不得复制/转存机密正文 | evidence-spec、security-model、feishu-integration、workspace-design |
| OI-C01 | R2 授权有效期 | ✅ 已裁决 | DEC-P0-05：单任务/单操作/单资源，最长 24 小时，超期或范围变化须重新授权 | security-model、pm/SKILL、MVP-plan |
| OI-C02 | R3 批准人 | ✅ 已裁决 | DEC-P0-06：项目初始化登记人类管理员与安全负责人；高影响操作双人批准 | security-model、pm/SKILL、reviewer/SKILL |
| OI-C03 | 全局停止复审 | ✅ 已裁决 | DEC-P0-07：双负责人共同复审，1 工作日内记录；恢复须重新批准 | security-model、task-lifecycle、pm/SKILL |
| OI-M01 | MVP 强制 L1 验证 | ✅ 已裁决 | DEC-P0-08：MVP 至少一个真实平台 L1 验证 + 保留 L0 闭环 | MVP-plan、PRD、executor/SKILL |
| OI-W06 | 飞书 API 参数核实 | ✅ 已裁决（转技术验证门） | DEC-P0-09：参数暂不冻结；Phase 2 接入前核对官方文档 + 沙箱验证 | feishu-integration、workspace-design、MVP-plan |

> 上述九项的原始建议（如"PM 优先分离""设上限"等）已被 PM 决策取代，不再作为待决表述。

---

## 1. 产品与流程类（未决）

| ID | 问题 | 来源 | 影响 | 当前建议 | 责任人 | 验证阶段 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OI-P02 | MVP 项目记忆的最小字段集是否需要收窄 | PRD §12 | 影响 MVP 工作量 | 仅保留决策、术语、状态三类 | PM（ChatGPT） | Phase 1 S1 | P1 |
| OI-P03 | 产品成功指标是否设量化阈值、由谁采集 | PRD §12 | 影响 MVP 验收口径 | Phase 1 先定口径，阈值由 PM 定 | PM（ChatGPT） | Phase 1 S7 | P1 |
| OI-P04 | 设计基线冻结后是否立即进入 Skill MVP | ACK §6 | 影响阶段衔接 | 以 ChatGPT 审查通过为前提 | PM（ChatGPT） | Phase 0 冻结后 | P1 |

## 2. 架构类（未决）

| ID | 问题 | 来源 | 影响 | 当前建议 | 责任人 | 验证阶段 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OI-A01 | Orchestration 在 Phase 1 是否独立实现 | system-design §8 | 影响模块划分 | Phase 1 由 PM Skill 承担最小编排，Phase 3 独立 | PM（ChatGPT） | Phase 1 S1 | P1 |
| OI-A02 | Project Memory 是否完全落 GitHub | system-design §8 | 影响存储设计 | Phase 1 落 GitHub，后续评估独立存储 | PM（ChatGPT） | Phase 1–2 | P1 |
| OI-A04 | L2 API 是否先做单平台试点再推广 | agent-adapter §7 | 影响自动化节奏 | Phase 2 单平台试点 | PM（ChatGPT） | Phase 2 | P1 |
| OI-A05 | `CapabilitySet.max_risk_level` 由谁维护与复核 | agent-adapter §7 | 影响授权准确性 | PM 初始化，Reviewer 定期复核 | PM + Reviewer | Phase 1 初始化 | P1 |
| OI-A06 | L0 人工转交卡模板归属（`templates/` 还是协议文档） | agent-adapter §7 | 影响文档维护 | 两处互链，模板为主 | WorkBuddy | Phase 1 S1 | P2 |
| OI-A07 | 是否定义统一"能力自检"命令供 L1 接单前自报 | agent-adapter §7 | 影响能力声明可靠性 | Phase 2 标准化 | WorkBuddy | Phase 2 | P2 |

> 原 OI-A03（六层/八层术语）已由 PM 统一为"八个逻辑模块"表述（见 PM-DECISIONS-PHASE0 §4），不再列为待决。

## 3. 协议类（未决）

| ID | 问题 | 来源 | 影响 | 当前建议 | 责任人 | 验证阶段 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OI-T01 | 消息 ID 生成规则是否统一 | protocol-spec §8 | 影响去重与追溯 | Phase 2 工具化时统一，当前仅要求唯一 | WorkBuddy | Phase 2 | P1 |
| OI-T02 | `revision` 是否用于乐观锁防并发写入 | protocol-spec §8 | 影响并发一致性 | 与 Workspace 版本机制对齐后决定 | WorkBuddy | Phase 2 | P1 |
| OI-T03 | L0 人工登记是否增加 `manual_witness` 字段 | protocol-spec §8、skill-standard | 影响人工责任认定 | MVP 用 `recorded_by=HUMAN`，暂不新增字段 | PM（ChatGPT） | Phase 1 S1 | P1 |
| OI-T04 | `self_check.claim` 枚举是否允许扩展 | protocol-spec §8 | 影响协议稳定性 | 仅保留 `SUBMITTED_FOR_REVIEW` | PM（ChatGPT） | Phase 2 | P1 |
| OI-T05 | `DISPATCHED → READY` 超时阈值与设定人 | task-lifecycle §11 | 影响改派时效 | PM 在项目初始化时设定 | PM（ChatGPT） | Phase 1 初始化 | P1 |
| OI-T07 | 终态任务记录保留期限与归档策略 | task-lifecycle §11 | 影响存储治理 | 至少覆盖项目生命周期，具体由 PM 定 | PM（ChatGPT） | Phase 2 | P1 |
| OI-T09 | 状态机规则编码进 Schema 还是独立规则引擎 | schemas/README §7 | 影响工具化路径 | 独立规则引擎，Schema 只管结构 | WorkBuddy | Phase 2 | P1 |
| OI-T10 | Schema `if/then` 条件必填是否需运行时验证 | schemas/README §6 | 影响校验强度 | Phase 2 工具化时实测 | WorkBuddy | Phase 2 | P1 |

> 原 OI-T06（返工上限）、OI-T08（停止触发）已裁决，见 §0。

## 4. 证据类（未决）

| ID | 问题 | 来源 | 影响 | 当前建议 | 责任人 | 验证阶段 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OI-E01 | 外部链接是否强制快照（防失效） | evidence-spec §11、MVP-plan §12 | 影响证据长期可核验 | R2/R3 强制快照，MVP 可先推荐 | PM（ChatGPT） | Phase 1 S7 | P1 |
| OI-E03 | 哈希校验必填还是推荐 | evidence-spec §11 | 影响 Integrity 成本 | MVP 推荐，Phase 2 对 R3 强制 | WorkBuddy | Phase 2 | P1 |
| OI-E04 | 人工证明（ATTESTATION）是否需第二人复核 | evidence-spec §11 | 影响人工证据可信度 | R2/R3 场景需第二人复核 | PM（ChatGPT） | Phase 2 | P1 |

> 原 OI-E02（机密访问控制）已裁决，见 §0。

## 5. Skill 类（未决）

| ID | 问题 | 来源 | 影响 | 当前建议 | 责任人 | 验证阶段 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OI-S01 | Frontmatter 是否由工具实际解析校验 | skill-standard §15 | 影响 Skill 合规检查 | Phase 2 工具化时实现 | WorkBuddy | Phase 2 | P1 |
| OI-S02 | Skill 版本与协议版本兼容矩阵是否独立维护 | skill-standard §15 | 影响升级管理 | 先记录在 CHANGELOG，矩阵按需 | WorkBuddy | Phase 2 | P2 |

## 6. Workspace 与飞书类（未决）

| ID | 问题 | 来源 | 影响 | 当前建议 | 责任人 | 验证阶段 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OI-W01 | 飞书文档正式归档快照的粒度 | workspace-design §10、feishu-integration §13 | 影响归档与合规 | 至少链接 + 版本 + 抓取时间；正文副本待合规确认 | PM + 合规方 | Phase 2 | P1 |
| OI-W02 | `authoritative` 字段是否允许后续变更 | workspace-design §10 | 影响权威规则 | 允许但须 PM 批准并记录 | PM（ChatGPT） | Phase 2 | P1 |
| OI-W03 | 单向同步的触发状态集合 | workspace-design §10 | 影响发布时机 | 冻结 / 批准 / ACCEPTED，待 PM 确认 | PM（ChatGPT） | Phase 3 | P1 |
| OI-W04 | 重复文档检测方式 | workspace-design §10 | 影响去重成本 | MVP 人工确认，成熟阶段指纹比对 | WorkBuddy | Phase 3 | P2 |
| OI-W07 | 用户授权模式是否必须（还是租户令牌 + 人工归属） | feishu-integration §13 | 影响令牌治理 | 视评审场景是否需要用户身份批注而定 | PM（ChatGPT） | Phase 2 | P1 |
| OI-W08 | 飞书评论是否纳入 REVIEW 证据 | feishu-integration §13 | 影响验收依据 | 仅作参考，验收结论仍以 GitHub REVIEW 为准 | PM（ChatGPT） | Phase 2 | P1 |
| OI-W09 | 飞书 Provider 是否需独立紧急停止开关 | feishu-integration §13 | 影响安全粒度 | 需要，与 D06 平台级停止对齐 | PM（ChatGPT） | Phase 2 | P1 |

> 原 OI-W05（Provider 沙箱验证）、OI-W06（飞书 API 核实）已由 DEC-P0-09 转为 Phase 2 技术验证门，不再是待决。

## 7. 安全类（未决）

| ID | 问题 | 来源 | 影响 | 当前建议 | 责任人 | 验证阶段 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OI-C04 | `CONFIDENTIAL` 数据是否需要独立存储 | security-model §11 | 影响数据隔离 | 先靠访问控制，视合规要求升级 | PM + 合规方 | Phase 2 | P1 |
| OI-C05 | 平台侧权限撤销如何及时发现 | security-model §11 | 影响越权风险 | 主动核对 + 人工报告并用 | WorkBuddy | Phase 2 | P1 |

> 原 OI-C01 / C02 / C03 已裁决，见 §0。

## 8. MVP 类（未决）

| ID | 问题 | 来源 | 影响 | 当前建议 | 责任人 | 验证阶段 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OI-M02 | MVP 验收是否由 ChatGPT 独立执行 | MVP-plan §12 | 影响验收权威 | 按任务书由 ChatGPT 最终审查 | ChatGPT | Phase 1 S7 | P1 |
| OI-M03 | 阶段 S7 与 ChatGPT 审查的关系 | MVP-plan §6 | 影响流程衔接 | S7 以 ChatGPT 审查结论为出口条件 | PM（ChatGPT） | Phase 1 S7 | P1 |

> 原 OI-M01（强制 L1 验证）已裁决，见 §0。

---

## 9. 技术验证门（保留，不删除）

| 门 ID | 事项 | 触发阶段 | 通过条件 | 责任方 |
| --- | --- | --- | --- | --- |
| VG-01 | 飞书 API 参数与限制核实 | Phase 2 接入前 | 核对官方文档 + 完成沙箱验证（DEC-P0-09） | WorkBuddy + PM |
| VG-02 | Schema 校验器实测 | Phase 2 | ajv 等校验器通过；`if/then` 规则实测（OI-T10） | WorkBuddy |
| VG-03 | L1 真实平台验证 | Phase 1 S5 | 至少一个真实平台 L1 Skill-assisted 完成（DEC-P0-08） | WorkBuddy + PM |

---

## 10. 声明

- 九项 P0 已由 ChatGPT 正式裁决并落实，不再是待决事项（见 §0 与 PM-DECISIONS-PHASE0.md）。
- 未解决事项全部保留，带责任人、影响与计划验证阶段，不予删除。
- 本清单保留的 P1/P2 未决项不阻塞已完成的 Phase 0 基线冻结；技术验证门按计划分阶段执行。
