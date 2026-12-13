# Workspace 双平台设计

| 项目 | 内容 |
| --- | --- |
| 文档编号 | D05-A |
| 版本 | v0.1（Phase 0 设计稿） |
| 状态 | Phase 0：设计基线已通过独立验收，PR #1 已合并并核验；正式基线冻结状态收口待最终复核（AM-P0-FREEZE-001）；Phase 1 未启动 |
| 相关决策 | ADR-0002（GitHub 事实中心）、ADR-0004（GitHub + 飞书双工作空间） |
| 相关文档 | system-design.md、feishu-integration.md、security-model.md |
| 文档性质 | 架构设计稿，不含实现代码；不连接真实飞书 |

---

## 1. 设计目标与原则

1. 提供**统一逻辑工作空间**，让业务层不关心数据落在 GitHub 还是飞书。
2. 明确**数据权威规则**，避免双平台状态漂移。
3. 支持中国大陆用户通过飞书便捷访问与评审中文文档（ADR-0004）。
4. 为未来 Notion / Google Drive 等平台预留扩展点，**不过度设计**。
5. 禁止无控制双向同步与“最后写入覆盖”。

---

## 2. 统一 Workspace 抽象

### 2.1 概念模型

| 概念 | 说明 |
| --- | --- |
| **Workspace Provider** | 一个存储 / 协作平台的适配器，提供统一能力集（读、写、列版本、查权限） |
| **Document Metadata** | 逻辑文档的元数据：ID、标题、类型、所有者、平台、路径、敏感级别 |
| **Document Reference** | 指向具体平台文档的引用：`provider://doc_id?version=...` |
| **Version Tracking** | 记录文档版本号、快照引用、变更时间、变更者 |
| **Access Control** | 文档级访问控制条目，与 D06 角色 / 风险等级联动 |
| **Sync Status** | 该逻辑文档在两平台间的同步状态（未登记 / 已登记 / 已验证 / 冲突 / 失败） |
| **Change History** | 不可篡改的变更历史，权威侧为 GitHub |

### 2.2 逻辑文档对象（设计稿）

```text
LogicalDocument {
  logical_id       : string          // 平台无关的逻辑 ID
  metadata         : DocumentMetadata
  references       : DocumentReference[]   // 可指向 GitHub / 飞书
  authoritative    : enum(GITHUB, FEISHU, EXTERNAL)
  version          : VersionInfo
  access_control   : AccessControlEntry[]
  sync_status      : enum(UNREGISTERED, REGISTERED, VERIFIED,
                          CONFLICT, FAILED, NOT_APPLICABLE)
  change_history   : ChangeEvent[]
}

DocumentReference {
  provider   : enum(GITHUB, FEISHU, NOTION, GDRIVE, LOCAL)
  doc_id     : string
  url        : string
  version_ref: string?      // commit sha / 飞书文档版本标识
  registered_at: datetime
  registered_by: string
}

DocumentMetadata {
  title        : string
  doc_type     : enum(PRD, ADR, PROTOCOL, SCHEMA, TEST_REPORT,
                      EVIDENCE, REVIEW_DOC, KNOWLEDGE, OTHER)
  owner        : string
  sensitivity  : enum(PUBLIC, INTERNAL, CONFIDENTIAL)
  project_ref  : string
  language     : enum(ZH, EN, OTHER)
}
```

### 2.3 Provider 统一能力接口（设计稿）

```text
WorkspaceProvider {
  provider_id(): string
  capabilities(): ProviderCapabilities
  read(ref: DocumentReference) -> DocumentContent
  create(metadata: DocumentMetadata, content) -> DocumentReference
  update(ref: DocumentReference, content, expected_version) -> Receipt
  listVersions(ref: DocumentReference) -> VersionInfo[]
  checkAccess(ref: DocumentReference, identity) -> AccessDecision
  recordChange(event: ChangeEvent) -> Receipt
  getSyncStatus(logical_id: string) -> SyncStatus
}
```

> 接口为设计稿，表达能力边界；具体实现在后续阶段完成。

---

## 3. 双平台架构图

```mermaid
flowchart TB
    subgraph 业务层
        SK[Skills<br/>PM / Executor / Reviewer]
        TK[Task Management]
        EV[Evidence & Review]
        OR[Orchestration]
    end

    subgraph 统一抽象层
        WA[Workspace Adapter<br/>统一逻辑文档接口]
    end

    subgraph Provider 层
        GH[GitHub Provider]
        FS[飞书 Provider]
        NT[Notion Provider<br/>预留]
        GD[Google Drive Provider<br/>预留]
    end

    subgraph 平台侧
        GHR[(GitHub<br/>任务/Issue/PR/Commit<br/>协议/Schema/证据/ADR)]
        FSR[(飞书<br/>中文协作文档/知识库<br/>评审资料)]
    end

    SK --> WA
    TK --> WA
    EV --> WA
    OR --> WA
    WA --> GH
    WA --> FS
    WA -.扩展点.-> NT
    WA -.扩展点.-> GD
    GH --> GHR
    FS --> FSR

    GH -.登记链接/版本.-> WA
    FS -.登记链接/版本.-> WA
```

---

## 4. GitHub Provider

**定位：默认治理事实中心（ADR-0002）。**

| 负责内容 | 说明 |
| --- | --- |
| 项目文件 | README、ROADMAP、CHANGELOG、LICENSE、设计文档 |
| Issue | 任务载体与讨论 |
| PR | 代码与文档变更评审 |
| Commit | 版本与变更记录 |
| 任务状态 | 12 状态的权威记录 |
| 协议与 Schema | versioned 协议文档与 Schema |
| 测试证据 | 测试报告、日志、测量结果引用 |
| 架构决策 | ADR-0001~0004 |
| 验收记录 | Review 结论与关闭记录 |
| 飞书文档索引 | 飞书文档链接与版本登记（不存正文副本） |

GitHub Provider 负责把逻辑文档操作映射为 GitHub 文件 / Issue / PR / Commit 操作；权威写入只在这里发生。

## 5. 飞书 Provider（概览）

**定位：中文协作与知识共享入口（ADR-0004），不是状态权威源。**

| 负责内容 | 说明 |
| --- | --- |
| 飞书云文档 | 中文正式文档与评审资料 |
| 知识库文档 | 项目知识共享 |
| 项目共享资料 | 面向中国大陆成员的便捷访问入口 |
| 评审资料 | 供人类成员阅读与评论 |

- 飞书 Provider 支持：文档读取 / 创建 / 链接登记 / 版本记录 / 附件 / 失败重试。
- **本阶段不连接真实飞书、不获取凭证**；具体方案见 `feishu-integration.md`。
- 飞书上出现的任务状态不作为权威，不得反向覆盖 GitHub。

---

## 6. 数据权威规则

| 数据类别 | 权威位置 | 飞书角色 | 冲突时 |
| --- | --- | --- | --- |
| 任务状态与历史 | GitHub | 只读展示 / 引用 | 以 GitHub 为准 |
| 协议、Schema、ADR | GitHub | 可登记中文译文 | 以 GitHub 为准 |
| 代码、测试报告、证据 | GitHub | 可放评审副本 | 以 GitHub 为准 |
| 验收记录 | GitHub | 可展示 | 不可在飞书改写 |
| 正式中文协作文档 | 飞书（内容权威） | 正文在飞书 | GitHub 登记链接 + 版本快照引用 |
| 会议纪要 / 评审意见 | 飞书或 GitHub，由项目指定 | — | 按登记时的 `authoritative` 字段判定 |
| 项目记忆 | GitHub 主 | 飞书可读镜像 | 不以飞书覆盖任务状态 |

**原则**：

1. 重要飞书文档**必须**在 GitHub 项目索引中登记逻辑 ID、链接、版本与责任人。
2. 需正式归档的飞书文档应保留可追溯版本或快照（链接 + 版本标识 + 抓取时间）。
3. 权威字段 `authoritative` 在逻辑文档创建时确定，后续变更须 PM 批准并记录。

---

## 7. 同步策略（三阶段）

### 7.1 MVP：人工共享与登记

- 人工复制 / 分享链接，在 GitHub 登记 `DocumentReference`。
- 记录版本号与登记时间、登记人。
- 无自动同步；一致性由人工核对。
- 飞书侧仅供阅读与评论，不作为状态源。

### 7.2 后续阶段：单向同步与自动发布

- 方向：GitHub → 飞书（发布正式文档到飞书供中文协作）。
- 触发：文档状态变为“已批准 / 已冻结”时发布。
- 目标为附加发布，不覆盖飞书人工批注；冲突时暂停并人工处理。
- 单向同步仍需版本号与幂等控制。

### 7.3 成熟阶段：受控双向同步

- 引入显式冲突检测与版本恢复。
- 每次同步生成变更事件，带 `expected_version` 乐观锁。
- 冲突时**不自动合并**，冻结该文档并通知双方负责人裁决。
- 支持回滚到历史版本（版本恢复），恢复动作本身也记录审计。

### 7.4 禁止策略

> **禁止默认使用“最后写入覆盖（last-write-wins）”。** 任何静默覆盖都是设计缺陷。

### 7.5 异常场景处理矩阵

| 场景 | 处理 |
| --- | --- |
| 同步冲突 | 暂停同步，标记 `CONFLICT`，通知双方负责人，人工裁决或版本合并 |
| 重复文档 | 通过 `logical_id` 去重；发现重复标记 `DUPLICATE_SUSPECT`，人工确认后合并引用 |
| 文档删除 | 不物理删除权威记录；标记 `DELETED` 并保留历史；派生侧删除需确认 |
| 权限变化 | 重新校验 `AccessControl`；权限收紧时撤销派生访问并记录 |
| 同步失败 | 标记 `FAILED`，记录原因与重试次数；超过阈值转人工交接 |
| 版本不一致 | 以 `authoritative` 判定；派生侧不一致时重新发布或人工核对 |
| 跨平台访问失败 | 提供 L0 路径：导出 / 复制关键内容到权威侧登记，保持可追溯 |

---

## 8. 可扩展性

- 新平台接入只需实现 `WorkspaceProvider`，业务层不改。
- 扩展顺序：GitHub（MVP）→ 飞书（设计验证）→ Notion / Google Drive（按需）。
- 不为未来平台预建复杂能力（如自动语义映射）；保持接口最小可用。
- 新增 Provider 须通过同一套一致性测试（读取、创建、版本、权限、失败处理）。

---

## 9. 与安全的联动

- Workspace Adapter 的每次读写都要经过 D06 身份与权限校验。
- R2/R3 操作（如正式发布、删除）须授权；内部授权 ≠ 平台实际操作权限。
- **双权限取严（DEC-P0-04）**：AgentMesh 授权与 GitHub / 飞书平台权限须同时满足、取更严格者；未经授权不得复制或转存 `CONFIDENTIAL` 正文。跨平台访问失败时的人工产物不得包含未授权的机密正文。
- **飞书 API（DEC-P0-09）**：Provider 接口涉及的具体 API 参数暂不冻结，Phase 2 接入前须核对官方文档并完成沙箱验证。
- 所有写操作进入 Change History，供审计与复盘。

---

## 10. 剩余开放问题

**已裁决**：原问题 5（飞书沙箱验证）已由 DEC-P0-09 转为 Phase 2 技术验证门，不再列为待决；机密正文访问控制由 DEC-P0-04 裁决。

1. 飞书文档正式归档的"快照"粒度：仅链接 + 版本，还是导出内容副本？（OI-W01，P1）
2. `authoritative` 由 PM 在登记时指定，是否允许后续变更（需流程）？（OI-W02，P1）
3. 单向同步的触发状态集合（冻结 / 批准 / ACCEPTED）需 PM 确认。（OI-W03，P1）
4. 重复文档检测是指纹比对还是人工确认？MVP 建议人工确认。（OI-W04，P2）

> 详见 `OPEN_ISSUES.md`。双平台同步能力均未实现，本文件为设计稿。
