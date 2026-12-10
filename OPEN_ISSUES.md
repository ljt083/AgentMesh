# OPEN_ISSUES.md — 未解决问题与待 PM 决策事项

| 项目 | 内容 |
| --- | --- |
| 版本 | v0.1（Phase 0 设计稿） |
| 状态 | 汇总自 D01–D08 各文档的“开放问题”章节 |
| 说明 | 以下事项均未自行决定；文中“当前建议”只是设计方建议，须经 PM 裁决后方可成为基线 |
| 优先级 | P0 阻塞后续实施；P1 影响具体设计；P2 可延后 |

---

## 1. 产品与流程类

| ID | 问题 | 来源 | 影响 | 当前建议 | 决策人 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- |
| OI-P01 | PM 与 Reviewer 是否允许同一 Agent 兼任 | PRD §12、ACK §6 | 影响验收独立性与职责分离 | 可兼任，但验收必须独立记录并说明；MVP 优先分离 | PM | **P0** |
| OI-P02 | MVP 项目记忆的最小字段集是否需要收窄 | PRD §12 | 影响 MVP 工作量 | 仅保留决策、术语、状态三类 | PM | P1 |
| OI-P03 | 产品成功指标是否设量化阈值、由谁采集 | PRD §12 | 影响 MVP 验收口径 | Phase 1 先定口径，阈值由 PM 定 | PM | P1 |
| OI-P04 | 是否在设计基线冻结后立即进入 Skill MVP | ACK §6 | 影响阶段衔接 | 以 ChatGPT 审查通过为前提 | PM | P1 |

## 2. 架构类

| ID | 问题 | 来源 | 影响 | 当前建议 | 决策人 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- |
| OI-A01 | Orchestration 层在 Phase 1 是否独立实现 | system-design §8 | 影响模块划分 | Phase 1 由 PM Skill 承担最小编排，Phase 3 再独立 | PM | P1 |
| OI-A02 | Project Memory 是否完全落在 GitHub | system-design §8 | 影响存储设计 | Phase 1 落 GitHub，后续评估独立存储 | PM | P1 |
| OI-A03 | “六层主栈 + 两层横切”表述是否需补记到 ADR | system-design §2 | 影响审查一致性 | 在审查意见中确认；必要时补记说明，不改 ADR 决策本身 | ChatGPT | P1 |
| OI-A04 | L2 API 是否先做单一平台试点再推广 | agent-adapter §7 | 影响自动化节奏 | Phase 2 单平台试点 | PM | P1 |
| OI-A05 | `CapabilitySet.max_risk_level` 由谁维护与复核 | agent-adapter §7 | 影响授权准确性 | PM 初始化，Reviewer 定期复核 | PM | P1 |
| OI-A06 | L0 人工转交卡模板归属（`templates/` 还是协议文档） | agent-adapter §7 | 影响文档维护 | 两处互链，模板为主 | PM | P2 |
| OI-A07 | 是否定义统一“能力自检”命令供 L1 接单前自报 | agent-adapter §7 | 影响能力声明可靠性 | Phase 2 标准化 | PM | P2 |

## 3. 协议类

| ID | 问题 | 来源 | 影响 | 当前建议 | 决策人 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- |
| OI-T01 | 消息 ID 生成规则是否统一 | protocol-spec §8 | 影响去重与追溯 | Phase 2 工具化时统一，当前仅要求唯一 | PM | P1 |
| OI-T02 | `revision` 是否用于乐观锁防并发写入 | protocol-spec §8 | 影响并发一致性 | 与 Workspace 版本机制对齐后决定 | PM | P1 |
| OI-T03 | L0 人工登记是否增加 `manual_witness` 字段 | protocol-spec §8、skill-standard §15 | 影响人工责任认定 | MVP 用 `recorded_by=HUMAN`，暂不新增字段 | PM | P1 |
| OI-T04 | `self_check.claim` 枚举是否允许扩展 | protocol-spec §8 | 影响协议稳定性 | 仅保留 `SUBMITTED_FOR_REVIEW` | PM | P1 |
| OI-T05 | `DISPATCHED → READY` 超时阈值与设定人 | task-lifecycle §9 | 影响改派时效 | PM 在项目初始化时设定 | PM | P1 |
| OI-T06 | 返工轮次上限与超限处理 | task-lifecycle §9、MVP-plan §12 | 影响项目停滞风险 | 设上限并由 PM 裁决超限方案 | PM | **P0** |
| OI-T07 | 终态任务记录保留期限与归档策略 | task-lifecycle §9 | 影响存储治理 | 至少覆盖项目生命周期，具体由 PM 定 | PM | P1 |
| OI-T08 | 紧急停止是否允许非 PM 角色在 R3 触发 | task-lifecycle §9 | 影响安全边界 | 仅 PM / 安全负责人（人类管理员）触发 | PM | **P0** |
| OI-T09 | 状态机规则编码进 Schema 还是独立规则引擎 | schemas/README §7 | 影响工具化路径 | 独立规则引擎，Schema 只管结构 | PM | P1 |
| OI-T10 | Schema `if/then` 条件必填是否需运行时验证 | schemas/README §6 | 影响校验强度 | Phase 2 工具化时实测 | PM | P1 |

## 4. 证据类

| ID | 问题 | 来源 | 影响 | 当前建议 | 决策人 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- |
| OI-E01 | 外部链接是否强制快照 | evidence-spec §10、MVP-plan §12 | 影响证据长期可核验 | R2/R3 强制快照，MVP 可先推荐 | PM | P1 |
| OI-E02 | `CONFIDENTIAL` 证据由平台权限还是 AgentMesh 授权控制 | evidence-spec §10 | 影响敏感信息保护 | 两者同时生效，取更严格者 | PM | **P0** |
| OI-E03 | 哈希校验必填还是推荐 | evidence-spec §10 | 影响 Integrity 成本 | MVP 推荐，Phase 2 对 R3 强制 | PM | P1 |
| OI-E04 | 人工证明（ATTESTATION）是否需第二人复核 | evidence-spec §10 | 影响人工证据可信度 | R2/R3 场景需第二人复核 | PM | P1 |

## 5. Skill 类

| ID | 问题 | 来源 | 影响 | 当前建议 | 决策人 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- |
| OI-S01 | Frontmatter 是否由工具实际解析校验 | skill-standard §15 | 影响 Skill 合规检查 | Phase 2 工具化时实现 | PM | P1 |
| OI-S02 | Skill 版本与协议版本兼容矩阵是否独立维护 | skill-standard §15 | 影响升级管理 | 先记录在 CHANGELOG，矩阵按需 | PM | P2 |

## 6. Workspace 与飞书类

| ID | 问题 | 来源 | 影响 | 当前建议 | 决策人 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- |
| OI-W01 | 飞书文档正式归档快照的粒度 | workspace-design §10、feishu-integration §13 | 影响归档与合规 | 至少链接 + 版本 + 抓取时间；正文副本待合规确认 | PM | P1 |
| OI-W02 | `authoritative` 字段是否允许后续变更 | workspace-design §10 | 影响权威规则 | 允许但须 PM 批准并记录 | PM | P1 |
| OI-W03 | 单向同步的触发状态集合 | workspace-design §10 | 影响发布时机 | 冻结 / 批准 / ACCEPTED，待 PM 确认 | PM | P1 |
| OI-W04 | 重复文档检测方式 | workspace-design §10 | 影响去重成本 | MVP 人工确认，成熟阶段指纹比对 | PM | P2 |
| OI-W05 | 飞书 Provider 是否需沙箱验证 | workspace-design §10 | 影响 Phase 2 计划 | Phase 2 用沙箱验证 | PM | P1 |
| OI-W06 | 飞书 API 的 scope、限流、文档版本格式核实 | feishu-integration §13 | 影响接入设计准确性 | 接入前读官方文档并实测 | PM | **P0** |
| OI-W07 | 用户授权模式是否必须（还是租户令牌 + 人工归属） | feishu-integration §13 | 影响令牌治理 | 视评审场景是否需要用户身份批注而定 | PM | P1 |
| OI-W08 | 飞书评论是否纳入 REVIEW 证据 | feishu-integration §13 | 影响验收依据 | 仅作参考，验收结论仍以 GitHub REVIEW 为准 | PM | P1 |
| OI-W09 | 飞书 Provider 是否需独立紧急停止开关 | feishu-integration §13 | 影响安全粒度 | 需要，与 D06 平台级停止对齐 | PM | P1 |

## 7. 安全类

| ID | 问题 | 来源 | 影响 | 当前建议 | 决策人 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- |
| OI-C01 | 项目级 R2 授权默认有效期与复核周期 | security-model §11 | 影响授权时效 | PM 在项目初始化时设定 | PM | **P0** |
| OI-C02 | R3 逐项批准的批准人名单如何登记 | security-model §11 | 影响高风险操作可执行性 | 项目初始化时登记，Reviewer 复核 | PM | **P0** |
| OI-C03 | 全局紧急停止的事后复审批准人 | security-model §11 | 影响恢复流程 | 由项目管理委员会或指定负责人 | PM | **P0** |
| OI-C04 | `CONFIDENTIAL` 数据是否需要独立存储 | security-model §11 | 影响数据隔离 | 先靠访问控制，视合规要求升级 | PM | P1 |
| OI-C05 | 平台侧权限撤销如何及时发现 | security-model §11 | 影响越权风险 | 主动核对 + 人工报告并用 | PM | P1 |

## 8. MVP 类

| ID | 问题 | 来源 | 影响 | 当前建议 | 决策人 | 优先级 |
| --- | --- | --- | --- | --- | --- | --- |
| OI-M01 | MVP 是否强制至少 1 个 L1 平台验证 | MVP-plan §12 | 影响验收范围 | 建议强制，验证 Skill 辅助路径 | PM | **P0** |
| OI-M02 | MVP 验收是否由 ChatGPT 独立执行 | MVP-plan §12 | 影响验收权威 | 按任务书由 ChatGPT 最终审查 | ChatGPT | P1 |
| OI-M03 | 阶段 S7 与 ChatGPT 审查的关系 | MVP-plan §6 | 影响流程衔接 | S7 以 ChatGPT 审查结论为出口条件 | PM | P1 |

---

## 9. P0 事项汇总（需优先裁决）

以下 9 项被标记为 P0，建议在冻结 Phase 0 基线前由 PM 明确：

1. **OI-P01** PM 与 Reviewer 是否可兼任。
2. **OI-T06** 返工轮次上限。
3. **OI-T08** 紧急停止触发角色。
4. **OI-E02** `CONFIDENTIAL` 证据的访问控制主体。
5. **OI-W06** 飞书 API 参数与限制核实（接入前）。
6. **OI-C01** R2 授权有效期与复核周期。
7. **OI-C02** R3 批准人名单登记方式。
8. **OI-C03** 全局紧急停止的复审批准人。
9. **OI-M01** MVP 是否强制 L1 平台验证。

---

## 10. 声明

- 以上问题均**未自行决策**，文中建议不构成基线。
- Phase 0 设计文档已按“未验证即标注为假设”的纪律编写：飞书 API 细节、平台能力、数值阈值均明确为假设或待定。
- 未解决问题不会阻塞 Phase 0 文档交付，但部分 P0 事项会影响 Phase 1 实施准备。
