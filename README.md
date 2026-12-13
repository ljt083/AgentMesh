# AgentMesh

> **多平台大模型与 AI Agent 协作编排系统**

| 项目 | 内容 |
| --- | --- |
| 当前阶段 | Phase 0 — 设计基线已正式冻结；Phase 1 尚未启动 |
| 文档状态 | D01–D08 已通过 ChatGPT 独立验收；PR #1、状态收口 PR #2 与正式冻结同步 PR #3 均已合并并核验；Phase 0 设计基线已正式冻结，Phase 1 尚未启动 |
| 实现状态 | **无业务代码、无 API 实现、无真实飞书连接**（仓库已建、文档已推送，见下） |
| 仓库 | https://github.com/ljt083/AgentMesh （Public，独立于 MathFilm AI） |
| 已确认决策 | ADR-0001 ~ ADR-0004；PM-DECISIONS-PHASE0（九项已生效决策） |
| 基线合并 | PR #1 已合并至 `main`，Merge Commit `310222fde072a93d9fa764d7d9cefc06ab885911` |
| 状态收口合并 | PR #2 已合并至 `main`，Merge Commit `b2e28be6f814522a98b300a9c3faf42a159fc3d2` |
| 正式冻结同步合并 | PR #3 已合并至 `main` 并核验，Merge Commit `d189b9c4d2b94a534908ed3421591c7dd50a66f0`（head `aba0fffceee0e49a22c814016dbef8162bee4bc5`） |
| 独立性 | **与 MathFilm AI 完全解耦，可服务于任何项目** |

---

## 1. 产品定位

AgentMesh 是一套独立的、协议驱动的多平台大模型与 AI Agent 协作编排系统。它让来自不同厂商与本地环境的 Agent 按统一任务协议分工、交付、验收，并沉淀可核验的协作记录。

**AgentMesh 不是普通多 Agent 对话工具。** 它的核心单元是“任务”，不是“消息”；它强调明确责任人、显式状态、证据化交付、独立验收与可追溯记录。

## 2. 核心能力（设计目标）

1. **统一任务协议**：Task / Acknowledgement / Progress / Result / Review 五类协议，12 个显式状态与合法转换。
2. **角色分离**：PM 规划协调、Executor 执行提交、Reviewer 独立验收，互不越权。
3. **证据强制**：SUBMITTED 必须带证据；SUBMITTED ≠ ACCEPTED。
4. **独立验收**：Reviewer 可拒绝、可要求返工；返工关联原任务；关闭保留验收记录。
5. **Agent Adapter**：统一接口与 L0–L3 接入等级，尊重平台能力差异，L0 人工路径永远可用。
6. **Workspace Adapter**：统一逻辑工作空间，GitHub 为事实中心，飞书为中文协作入口，业务与平台解耦。
7. **安全与授权**：R0–R3 风险分级；R2/R3 授权、R3 逐项批准；审计、撤销与紧急停止。
8. **项目记忆**：跨会话、跨平台记录决策与约定，受权限约束。

## 3. 架构概览（八个逻辑模块）

统一表述：**八个逻辑模块，其中六层构成主运行栈，两层提供横切能力。**

```mermaid
flowchart TB
    subgraph STACK["六层主运行栈"]
        P[Protocol Layer]
        S[Skill Layer]
        A[Agent Adapter Layer]
        T[Task Management Layer]
        E[Evidence & Review Layer]
        W[Workspace Layer]
        P --> S
        S --> A
        S --> T
        S --> E
        T --> W
        E --> W
        A --> W
    end
    subgraph CROSS["两层横切能力"]
        OR[Orchestration]
        MEM[Project Memory]
    end
    W --> GH[(GitHub<br/>事实中心)]
    W --> FS[(飞书<br/>中文协作)]
    OR -.协调.-> S
    OR -.协调.-> T
    MEM -.上下文.-> S
    MEM -.上下文.-> OR
```

详细设计见 `docs/architecture/system-design.md`；术语规范见 `docs/decisions/PM-DECISIONS-PHASE0.md` §4。

## 4. 目录结构

```text
AgentMesh/
├── README.md                     # 本文件
├── ROADMAP.md                    # Phase 0–5 发展路线
├── CHANGELOG.md                  # 变更记录
├── LICENSE                       # 许可（草案，待 PM 确认）
├── DESIGN_TASK_ACK.md            # 历史回执（Phase 0 初版，见 reports/phase0 规范版）
├── PHASE0_HANDOVER.md            # 完工交接（审查修订版）
├── OPEN_ISSUES.md                # 未解决问题（已裁决项保留指针）
│
├── tasks/
│   └── phase0/
│       └── PHASE0_DESIGN_TASK.md # D01–D08 完整设计任务书
├── reports/
│   └── phase0/
│       ├── DESIGN_TASK_ACK.md    # 正式接单回执（规范位置）
│       └── PHASE0_REVIEW_REPORT.md # 审查报告
│
├── docs/
│   ├── product/
│   │   ├── PRD.md                # D01 产品需求
│   │   └── MVP-plan.md           # D07 MVP 实施与验收
│   ├── architecture/
│   │   ├── system-design.md      # D02-A 系统总体架构
│   │   ├── agent-adapter.md      # D02-B Agent Adapter 接口
│   │   ├── workspace-design.md   # D05-A Workspace 双平台设计
│   │   ├── feishu-integration.md # D05-B 飞书集成方案
│   │   └── security-model.md     # D06 安全与权限体系
│   ├── protocol/
│   │   ├── protocol-spec.md      # D03-A 协议规范
│   │   ├── task-lifecycle.md     # D03-B 任务生命周期
│   │   └── evidence-spec.md      # D03-C 证据规范
│   ├── skills/
│   │   └── skill-standard.md     # D04-A Modular Skill 标准
│   └── decisions/
│       ├── ADR-0001.md           # Hybrid 协作模式
│       ├── ADR-0002.md           # GitHub 事实中心
│       ├── ADR-0003.md           # Modular Skills
│       ├── ADR-0004.md           # GitHub + 飞书工作空间
│       └── PM-DECISIONS-PHASE0.md # 九项已生效 PM 决策
│
├── skills/
│   ├── pm/SKILL.md               # PM Skill 设计稿
│   ├── executor/SKILL.md         # Executor Skill 设计稿
│   └── reviewer/SKILL.md         # Reviewer Skill 设计稿
│
├── schemas/                      # 协议 JSON Schema 设计稿
│   ├── README.md
│   ├── common.schema.json
│   ├── envelope.schema.json
│   ├── task.schema.json
│   ├── acknowledgement.schema.json
│   ├── progress.schema.json
│   ├── result.schema.json
│   ├── review.schema.json
│   └── evidence.schema.json
│
├── templates/                    # 后续：任务 / 证据 / 回执模板
└── tests/                        # 后续：测试用例与验收脚本
```

## 5. 文档索引

| 主题 | 文档 |
| --- | --- |
| 产品定位与需求 | `docs/product/PRD.md` |
| 系统架构 | `docs/architecture/system-design.md` |
| Agent 接入 | `docs/architecture/agent-adapter.md` |
| 协议与状态机 | `docs/protocol/protocol-spec.md`、`task-lifecycle.md` |
| 证据规范 | `docs/protocol/evidence-spec.md` |
| Skill 标准与三角色 | `docs/skills/skill-standard.md`、`skills/*/SKILL.md` |
| 双平台与飞书 | `docs/architecture/workspace-design.md`、`feishu-integration.md` |
| 安全与权限 | `docs/architecture/security-model.md` |
| MVP 规划 | `docs/product/MVP-plan.md` |
| 架构决策 | `docs/decisions/ADR-0001.md` ~ `ADR-0004.md` |
| PM 正式决策 | `docs/decisions/PM-DECISIONS-PHASE0.md` |
| 设计任务书 / 正式回执 | `tasks/phase0/PHASE0_DESIGN_TASK.md`、`reports/phase0/DESIGN_TASK_ACK.md` |
| 审查报告 | `reports/phase0/PHASE0_REVIEW_REPORT.md` |
| 未完成事项 | `OPEN_ISSUES.md`、`PHASE0_HANDOVER.md` |

## 6. 接入等级速览

| 等级 | 名称 | MVP |
| --- | --- | --- |
| L0 | Manual（人工） | ✅ 必须支持，兜底路径 |
| L1 | Skill-assisted | ✅ 必须支持 |
| L2 | API-connected | ⏳ 后续阶段 |
| L3 | Fully integrated | ⏳ 后续阶段 |

## 7. 发展规划

Phase 0 设计基线 → Phase 1 Skill MVP → Phase 2 协议验证与工具化 → Phase 3 半自动编排 → Phase 4 自动化协作平台 → Phase 5 商业化。详见 `ROADMAP.md`。所有后续阶段均为规划，未实现。

## 8. 阅读提示

- 所有文档均为 **Phase 0 设计基线（已正式冻结）**，描述的是目标设计，不是已实现能力。
- 飞书 API 细节、平台能力等标注为**设计假设，尚未实测**；Phase 2 接入前须核对官方文档并完成沙箱验证（DEC-P0-09）。
- 已裁决事项见 `docs/decisions/PM-DECISIONS-PHASE0.md`；未解决事项见 `OPEN_ISSUES.md`；交接与自检见 `PHASE0_HANDOVER.md`。
- 仓库已初始化 Git 并推送至 GitHub；本阶段**未连接真实飞书、未写业务代码、未部署生产环境**。
