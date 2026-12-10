# AgentMesh Design Phase

**WorkBuddy 设计阶段执行任务书**

**项目：** AgentMesh  
**阶段：** Phase 0 - Product & Architecture Design  
**任务负责人：** ChatGPT（产品经理、系统架构师、验收负责人）  
**执行负责人：** WorkBuddy  
**文档中心：** GitHub（正式设计基线）  
**当前阶段：** 仅进行产品需求与系统架构设计。  
**任务来源：** AM-BOOTSTRAP-001 · 由 ChatGPT 制定并纳入仓库基线

---

## 一、项目背景

AgentMesh 是一个独立的多平台大模型与 AI Agent 协作编排系统。

目标是让 ChatGPT、Claude、Gemini、WorkBuddy、本地模型及其他 Agent 能够按照统一协议分工协作，共同完成复杂项目。

核心工作模式：

1. Project Manager 统一规划、分工、协调和验收。
2. Executor Agents 负责具体任务执行。
3. Reviewer Agent 负责独立检查和验收。
4. 所有任务必须具有明确责任人、状态、交付物和验收标准。
5. 所有执行结果必须提供可核验的证据。
6. 通过共享项目记忆实现跨平台、跨任务的持续协作。
7. 高风险操作必须经过明确授权。

AgentMesh 必须独立于 MathFilm AI，可以服务于任何项目。

---

## 二、已经确认的架构决策

以下决策已经由项目负责人确认，不得自行改变。

### ADR-0001：协作模式

采用 Hybrid 模式：

- 人工可控的任务分派。
- 标准化任务协议。
- GitHub 辅助管理。
- 人工或工具辅助接收回执。
- 逐步增加自动化能力。

第一版不要求所有 Agent 具备 API 自动通信能力。

### ADR-0002：核心数据中心

GitHub 为默认事实中心。

负责：

- 项目文档。
- 任务管理。
- Issue 和 PR。
- 协议与 Schema。
- 架构决策。
- 代码和版本记录。
- 测试报告。
- 交付证据。
- 验收记录。

### ADR-0003：Skill 组织方式

采用 Modular Skills。

第一批建设：

- AgentMesh PM Skill
- AgentMesh Executor Skill
- AgentMesh Reviewer Skill

后续增加：

- AgentMesh Memory Skill
- AgentMesh Dispatcher Skill

各 Skill 独立维护、独立测试、独立升级，同时共享统一 Protocol。

### ADR-0004：共享工作空间

必须同时考虑 GitHub 和飞书文档。

GitHub：
- 默认事实中心。
- 管理任务、协议、代码、版本和证据。

飞书：
- 支持中文文档协作。
- 支持项目知识共享。
- 支持正式文档和评审资料。
- 为中国大陆用户提供便捷访问入口。

必须设计统一 Workspace Adapter，避免业务逻辑与某一个存储平台耦合。

第一版不实现无控制的双向同步。

---

## 三、本阶段工作范围

### D01：产品需求分析

创建：

docs/product/PRD.md

必须包含：

1. 产品定位。
2. 核心用户和使用场景。
3. 产品目标。
4. 核心业务问题。
5. 功能需求。
6. 非功能需求。
7. 用户操作流程。
8. MVP 功能边界。
9. 非 MVP 功能。
10. 产品成功指标。

至少分析三个场景：

- 跨 Agent 软件开发。
- 跨 Agent 研究分析。
- 跨 Agent 内容生产。

必须明确 AgentMesh 不等于普通的多 Agent 对话工具。

### D02：系统总体架构

创建：

docs/architecture/system-design.md

docs/architecture/agent-adapter.md

必须设计：

1. Protocol Layer。
2. Skill Layer。
3. Agent Adapter Layer。
4. Workspace Layer。
5. Task Management Layer。
6. Evidence & Review Layer。
7. Orchestration Layer。
8. Project Memory。

明确模块之间的职责和依赖关系。

设计 Agent Adapter 统一接口。

考虑四种 Agent 接入等级：

- L0 Manual
- L1 Skill-assisted
- L2 API-connected
- L3 Fully integrated

明确不同平台能力差异，不得假设所有 Agent 都具备相同权限和自动化能力。

### D03：AgentMesh Protocol

创建：

docs/protocol/protocol-spec.md

docs/protocol/task-lifecycle.md

docs/protocol/evidence-spec.md

schemas/

设计统一协议，至少包括：

1. Task Protocol。
2. Acknowledgement Protocol。
3. Progress Protocol。
4. Result Protocol。
5. Review Protocol。

统一任务状态：

DRAFT
READY
DISPATCHED
ACKNOWLEDGED
IN_PROGRESS
BLOCKED
SUBMITTED
VERIFYING
REVISION_REQUIRED
ACCEPTED
REJECTED
CANCELLED

明确合法状态转换。

重点规定：

- SUBMITTED 不等于 ACCEPTED。
- 任务必须具有明确的验收标准。
- 执行结果必须附带证据。
- Reviewer 必须能够拒绝不合格交付。
- 返工必须能够关联原任务。
- 任务关闭必须保留验收记录。

设计 JSON Schema 的结构和版本兼容策略。

本阶段可以输出协议样例和 Schema 设计稿，不编写运行代码。

### D04：Modular Skill 标准

创建：

docs/skills/skill-standard.md

分别设计：

skills/pm/SKILL.md
skills/executor/SKILL.md
skills/reviewer/SKILL.md

明确：

- Skill 命名规则。
- Frontmatter 标准。
- 角色定义。
- 输入格式。
- 执行流程。
- 输出格式。
- 错误处理。
- 权限要求。
- 协议兼容性。
- 测试规范。
- 版本管理。

必须确保三个 Skill 共享统一协议，但各自职责清晰。

不要让 PM Skill 代替 Executor 执行任务，也不要让 Executor 自己宣布验收通过。

### D05：Workspace 双平台设计

创建：

docs/architecture/workspace-design.md

docs/architecture/feishu-integration.md

必须重点完成以下设计。

#### 1. 统一 Workspace 抽象

设计统一逻辑工作空间。

建议包含：

- Workspace Provider。
- Document Metadata。
- Document Reference。
- Version Tracking。
- Access Control。
- Sync Status。
- Change History。

#### 2. GitHub Provider

负责：

- 项目文件。
- Issue。
- PR。
- Commit。
- 任务状态。
- 协议和 Schema。
- 测试证据。
- 架构决策。

GitHub 是默认治理事实中心。

#### 3. Feishu Provider

负责：

- 飞书文档。
- 知识库文档。
- 项目共享资料。
- 中文协作文档。
- 评审资料。

设计飞书接入方式，包括：

- 飞书开放平台 API 接入可能性。
- 文档读取和创建。
- 文档 ID 与 URL 管理。
- 权限与访问令牌。
- 版本及变更记录。
- 附件处理。
- 失败重试。
- API 限制。
- 权限不足时的人工交接方案。

不要求本阶段真正连接飞书或获取 API 凭证。

#### 4. 数据权威规则

明确不同数据的权威存储位置。

原则：

- 任务状态以 GitHub 为准。
- 协议和 Schema 以 GitHub 为准。
- 代码和测试证据以 GitHub 为准。
- 飞书可以承载正式协作文档。
- 重要飞书文档应登记在 GitHub 项目索引中。
- 需要正式归档的文档应保留可追溯版本或快照。

#### 5. 同步策略

设计三个阶段：

MVP：
人工共享、链接登记、版本记录。

后续阶段：
单向同步和自动发布。

成熟阶段：
受控双向同步、冲突检测和版本恢复。

必须分析：

- 同步冲突。
- 重复文档。
- 文档删除。
- 权限变化。
- 同步失败。
- 版本不一致。
- 跨平台访问失败。

禁止默认使用最后写入覆盖策略。

#### 6. 可扩展性

统一接口未来应能够支持：

- GitHub。
- 飞书。
- Notion。
- Google Drive。
- 其他企业文档平台。

但不要为了未来平台而过度设计。

### D06：安全与权限体系

创建：

docs/architecture/security-model.md

明确：

1. Agent 身份标识。
2. Agent 能力声明。
3. 工具权限。
4. 项目权限。
5. 数据访问权限。
6. 高风险操作授权。
7. 操作审计。
8. 敏感信息保护。
9. 授权撤销。
10. 紧急停止机制。

风险分级：

R0：阅读和分析。

R1：创建文档、修改工作副本。

R2：正式代码修改、推送、发布。

R3：删除数据、修改权限、生产环境操作。

R2、R3 必须根据项目授权规则执行；R3 必须逐项明确批准。

必须明确：

AgentMesh 的内部授权不等于 GitHub 或飞书平台的实际操作权限。

### D07：MVP 实施与验收规划

创建：

docs/product/MVP-plan.md

必须包含：

- MVP 目标。
- 功能清单。
- 模块优先级。
- 依赖关系。
- 开发阶段。
- 测试方案。
- 验收标准。
- 风险清单。
- 暂缓功能。

MVP 必须能够完成：

PM 规划
→ 任务派发
→ Executor 接单
→ 执行
→ 提交结果
→ 证据收集
→ Reviewer 验收
→ 接受或返工
→ 任务关闭。

第一版采用人工可控流程。

### D08：架构决策与发展路线

创建：

docs/decisions/ADR-0001.md
docs/decisions/ADR-0002.md
docs/decisions/ADR-0003.md
docs/decisions/ADR-0004.md
ROADMAP.md

ADR 分别记录：

- Hybrid 协作模式。
- GitHub 作为默认事实中心。
- Modular Skill 组织方式。
- GitHub + 飞书共享工作空间。

ROADMAP 包括：

Phase 0：设计基线。
Phase 1：Skill MVP。
Phase 2：协议验证与工具化。
Phase 3：半自动编排。
Phase 4：自动化协作平台。
Phase 5：商业化。

创建 README.md，说明产品定位、核心能力、架构、目录结构和发展规划。

---

## 四、建议的项目文档目录

AgentMesh/
├── README.md
├── ROADMAP.md
├── CHANGELOG.md
├── LICENSE
│
├── docs/
│   ├── product/
│   │   ├── PRD.md
│   │   └── MVP-plan.md
│   │
│   ├── architecture/
│   │   ├── system-design.md
│   │   ├── agent-adapter.md
│   │   ├── workspace-design.md
│   │   ├── feishu-integration.md
│   │   └── security-model.md
│   │
│   ├── protocol/
│   │   ├── protocol-spec.md
│   │   ├── task-lifecycle.md
│   │   └── evidence-spec.md
│   │
│   ├── skills/
│   │   └── skill-standard.md
│   │
│   └── decisions/
│       ├── ADR-0001.md
│       ├── ADR-0002.md
│       ├── ADR-0003.md
│       └── ADR-0004.md
│
├── skills/
│   ├── pm/
│   ├── executor/
│   └── reviewer/
│
├── schemas/
├── templates/
└── tests/

目录可以根据实际设计调整，但必须保持职责清晰。

---

## 五、执行约束

本阶段严格遵守：

1. 只做产品和技术设计。
2. 不编写业务代码。
3. 不实现 API。
4. 不连接或修改真实飞书数据。
5. 不创建或修改生产环境资源。
6. 不擅自创建 GitHub 远程仓库。
7. 不执行 Git Push。
8. 不擅自改变已经确认的 ADR。
9. 不把未经验证的技术假设描述成已实现功能。
10. 遇到架构冲突或重大技术不确定性时，先记录并提交 PM 决策。

允许创建本地 Markdown 文档、架构图、协议样例和设计稿。

如果当前没有 AgentMesh 项目目录，可以在合适的本地工作区建立仅包含设计文档的项目目录，但不要初始化 Git 或推送远程仓库。

---

## 六、交付要求

完成后提交：

1. D01-D08 所有设计文档。
2. 完整的项目目录树。
3. 架构图。
4. 核心任务生命周期图。
5. Agent Adapter 接口设计。
6. Workspace 双平台架构图。
7. 飞书集成方案。
8. 安全权限矩阵。
9. MVP 功能与验收清单。
10. 未解决问题及需要 PM 决策的事项。

另外生成：

PHASE0_HANDOVER.md

内容必须包含：

- 实际创建的文件清单。
- 每份文件的主要内容。
- 设计决策及其依据。
- 未解决问题。
- 技术风险。
- 自检结果。
- 尚未验证的假设。
- 推荐的下一步工作。

---

## 七、验收标准

WorkBuddy 完成后，必须满足：

A. 产品设计完整性
- 产品定位明确。
- 核心用户和场景明确。
- MVP 范围明确。
- 与 MathFilm AI 解耦。

B. 架构完整性
- 六层架构职责清晰。
- Agent Adapter 有统一接口。
- Agent 接入等级明确。
- Workspace Provider 可扩展。

C. 协议完整性
- 任务、回执、进度、结果和验收协议齐全。
- 状态转换明确。
- 证据规范明确。
- 协议版本管理明确。

D. Skill 完整性
- PM、Executor、Reviewer 职责分离。
- 共享统一协议。
- Skill 结构规范明确。

E. 双平台完整性
- GitHub 和飞书职责清晰。
- 数据权威规则明确。
- 飞书文档接入方案明确。
- 同步冲突处理方案明确。
- 中国大陆使用场景得到考虑。

F. 安全完整性
- 权限和风险等级明确。
- 高风险授权机制明确。
- 审计和撤销机制明确。

G. 可执行性
- MVP 有明确阶段划分。
- 有可测试的验收条件。
- 没有将未来规划误写成已实现能力。

---

## 八、任务回执要求

开始前先提交：

DESIGN_TASK_ACK.md

说明：

- 是否接受 D01-D08。
- 是否理解设计目标。
- 是否具备所需环境和工具。
- 是否存在依赖或阻塞。
- 预计交付范围。
- 当前不确定事项。

完成后提交：

PHASE0_HANDOVER.md

注意：提交文件不等于任务验收通过。

最终由 ChatGPT 进行独立审查，提出修订意见并决定是否冻结 AgentMesh 第一阶段设计基线。

**本任务的最终目标：交付一套可以指导后续真实开发的、完整且相互一致的 AgentMesh 产品与技术设计文件。**
