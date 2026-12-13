# 证据规范（Evidence Specification）

| 项目 | 内容 |
| --- | --- |
| 文档编号 | D03-C |
| 版本 | v1.0（设计稿） |
| 状态 | Phase 0：设计基线已通过独立验收，PR #1 已合并并核验；正式基线冻结状态收口待最终复核（AM-P0-FREEZE-001）；Phase 1 未启动 |
| 依赖 | protocol-spec.md（D03-A）、task-lifecycle.md（D03-B） |
| 文档性质 | 证据规范设计稿，不含运行代码 |

---

## 1. 目标与原则

**目标**：让每一条交付都可核验，使“我完成了”变成“这是可定位、可核对、与验收标准逐条对应的证据”。

**原则**：

| 原则 | 说明 |
| --- | --- |
| 强制关联 | 每条证据必须绑定 `task_id` 与至少一条验收标准 |
| 可定位 | 证据必须有明确引用（链接 / 路径 / commit / 文档 ID） |
| 可核验 | Reviewer 能依据引用判断验收标准是否满足 |
| 最小充分 | 证据足以支撑结论即可，不堆叠无关材料 |
| 可追溯 | 谁产生、何时产生、由谁核验均记录 |
| 不可篡改 | 证据登记后保留历史；更正须新增版本而非覆盖 |
| 最小敏感 | 不在证据中包含超出必要的敏感信息 |

---

## 2. 证据类型

| 类型 | 编码 | 典型载体 | 适用验收标准 |
| --- | --- | --- | --- |
| 代码提交 | `COMMIT` | GitHub commit / PR 链接 | 代码已实现、分支已合入 |
| 测试报告 | `TEST_REPORT` | 测试输出、CI 报告链接 | 行为符合预期、用例通过 |
| 文档 | `DOCUMENT` | GitHub 文档 / 飞书文档链接 | 文档产出、内容规范 |
| 截图 / 录屏 | `SCREENSHOT` | 图片 / 视频链接 | UI 表现、现场状态 |
| 日志 | `LOG` | 运行日志片段及上下文 | 故障复现、执行过程 |
| 测量结果 | `MEASUREMENT` | 指标数据、基准结果 | 性能、数量类标准 |
| 外部引用 | `EXTERNAL_LINK` | 网页 / 论文 / 来源链接 | 研究结论来源 |
| 人工证明 | `ATTESTATION` | 人工签字 / 确认记录 | 无法自动获取的现场事实 |
| 验收记录 | `REVIEW_RECORD` | Review 消息引用 | 返工 / 关闭的历史链 |

> 类型可在 MINOR 版本扩展；未知类型需记录告警并转人工判断，不得静默忽略。

---

## 3. 证据对象结构

```json
{
  "evidence_id": "ev-2026-0101",
  "task_id": "T-2026-0001",
  "protocol_ver": "1.0",
  "type": "TEST_REPORT",
  "title": "登录限流单元测试报告",
  "ref": "github://org/repo/actions/runs/1234",
  "ref_type": "URL",
  "source": {
    "produced_by": "agent-local-02",
    "recorded_by": "AGENT | HUMAN",
    "produced_at": "2026-12-10T09:30:00+08:00",
    "workspace": "GITHUB"
  },
  "scope": ["AC-1", "AC-2"],
  "integrity": {
    "hash_alg": "sha256",
    "hash": "9f86d081884c7d659a2feaa0c55ad015...",
    "verified_by": null,
    "verified_at": null
  },
  "sensitivity": "INTERNAL",
  "notes": "本地运行，含 12 条用例输出。",
  "supersedes": null,
  "timestamp": "2026-12-10T09:35:00+08:00"
}
```

### 3.1 字段规则

| 字段 | 必填 | 规则 |
| --- | --- | --- |
| `evidence_id` | 是 | 全局唯一 |
| `task_id` | 是 | 必须绑定任务 |
| `type` | 是 | 属于第 2 节类型枚举 |
| `title` | 是 | 人类可读描述 |
| `ref` | 是 | 可定位引用；不得为空占位符 |
| `ref_type` | 是 | `URL` / `PATH` / `DOC_ID` / `COMMIT` |
| `source.produced_by` | 是 | 产生者身份 |
| `source.recorded_by` | 是 | 区分自动与人工登记 |
| `source.produced_at` | 是 | 产生时间 |
| `scope` | 是 | 至少一条 `ac_id`，对应任务验收标准 |
| `integrity` | 否 | 建议对关键证据提供哈希；核验后填写 verified 字段 |
| `sensitivity` | 是 | `PUBLIC` / `INTERNAL` / `CONFIDENTIAL` |
| `supersedes` | 否 | 指向被替代的旧证据 ID（更正用） |

---

## 4. 证据充分性等级

| 等级 | 名称 | 定义 | 是否可用于 ACCEPT |
| --- | --- | --- | --- |
| E0 | 无证据 | 只有文字声明 | ❌ 不允许 |
| E1 | 声明性引用 | 有链接/路径但未核验可达 | ⚠️ 需 Reviewer 核验后决定 |
| E2 | 可验证引用 | Reviewer 可打开并核对内容 | ✅ 允许 |
| E3 | 完整性保护引用 | E2 + 哈希/签名/平台审计记录 | ✅ 推荐用于 R2/R3 任务 |

**规则**：

- SUBMITTED 任务至少包含一条 E1 及以上证据；E0 提交必须被拒绝。
- R2/R3 任务的验收证据推荐达到 E3。
- Reviewer 核验后应在 `integrity.verified_by` / `verified_at` 留痕，将 E1 提升为 E2/E3。

---

## 5. 证据与验收标准映射

每条任务的 `acceptance_criteria` 必须在 REVIEW 中被逐条覆盖：

```text
AC-1 ──证据 ev-0101(TEST_REPORT) ──Review criteria_result=PASS
AC-2 ──证据 ev-0101(TEST_REPORT) ──Review criteria_result=FAIL → REVISION_REQUIRED
AC-3 ──证据 ev-0102(COMMIT)     ──Review criteria_result=PASS
```

映射规则：

1. 一条证据可支撑多条验收标准（`scope` 可含多个 `ac_id`）。
2. 一条验收标准可有多条证据，但至少一条须被 Reviewer 核验。
3. Review 的 `criteria_results` 必须覆盖全部 `ac_id`，不允许遗漏。
4. 无法映射到任何验收标准的证据视为“补充材料”，不影响通过判定。

---

## 6. 禁止做法

| 禁止 | 原因 |
| --- | --- |
| 提交时 `evidence_refs` 为空 | SUBMITTED 必须带证据 |
| 用“我已检查”“应该没问题”充当证据 | 属 E0 声明，不可核验 |
| 自证：`produced_by` 与 `reviewer_id` 相同且无独立核验 | 违反独立验收 |
| 循环引用：证据指向自身或指向尚未存在的对象 | 不可定位 |
| 覆盖式修改旧证据 | 破坏可追溯；须用 `supersedes` 新增 |
| 在证据中写死访问令牌 / 密码 | 敏感信息泄露 |
| 把未来才产生的材料写作已有证据 | 描述为假设，不得伪造 |

---

## 7. 核验流程

```mermaid
flowchart TD
    A[SUBMITTED: 携带 evidence_refs] --> B[进入 VERIFYING]
    B --> C[Reviewer 逐条打开证据引用]
    C --> D{引用可达且内容可核对?}
    D -->|否| E[标记 E1 未核验 → 判 FAIL → REVISION_REQUIRED/REJECT]
    D -->|是| F[核对 scope 对应验收标准]
    F --> G{标准满足?}
    G -->|全部满足| H[写 integrity.verified_by → ACCEPTED]
    G -->|部分不满足| I[逐条 FAIL → REVISION_REQUIRED]
    H --> J[任务关闭并保留验收记录]
    I --> K[生成返工并关联原任务]
```

---

## 8. 保留与归档

- 证据随任务一起归档于 GitHub（ADR-0002）；飞书文档证据须在 GitHub 登记链接与版本快照。
- 终态任务的证据不可删除；更正通过 `supersedes` 新增版本。
- 敏感证据按 `sensitivity` 控制可见性；`CONFIDENTIAL` 类须双权限取严（AgentMesh ∧ 平台，取更严格者），仅授权角色可见，默认不复制正文（DEC-P0-04）。
- 外部链接失效时，Reviewer 应记录失效时间并要求补充快照或替代证据。

---

## 9. 样例：完整提交片段

```json
{
  "message_type": "RESULT",
  "task_id": "T-2026-0001",
  "payload": {
    "deliverable_refs": ["github://org/repo/pull/45"],
    "evidence_refs": ["ev-2026-0101", "ev-2026-0102"],
    "self_check": {
      "criteria_checked": ["AC-1", "AC-2", "AC-3"],
      "claim": "SUBMITTED_FOR_REVIEW"
    },
    "revision_of": null
  }
}
```

> 注意：`self_check.claim` 只能是 `SUBMITTED_FOR_REVIEW`；Executor 不得写 `ACCEPTED`。

---

## 10. 机密证据访问控制（DEC-P0-04，已生效）

`CONFIDENTIAL` 证据的访问须**同时满足 AgentMesh 内部授权与 GitHub / 飞书平台权限，取更严格者**（逻辑"与"，任一不满足即拒绝）。未经授权**不得复制或转存机密正文**；`CONFIDENTIAL` 证据默认只存引用与摘要，复制 / 转存须显式授权并留痕。平台侧权限收紧时，派生副本同步失效（与 `docs/architecture/security-model.md` §4.3 一致）。

## 11. 剩余开放问题

1. 对外部链接是否强制要求快照（防链接失效）？（OI-E01，P1，建议 R2/R3 强制）
2. 哈希校验是必填还是仅推荐？（OI-E03，P1，建议 MVP 推荐、Phase 2 对 R3 强制）
3. 人工证明（ATTESTATION）是否需要第二人复核？（OI-E04，P1）

> 原问题"CONFIDENTIAL 可见性控制"已由 DEC-P0-04 裁决，见 `docs/decisions/PM-DECISIONS-PHASE0.md`。详见 `OPEN_ISSUES.md`。本规范为设计稿，未实现校验器。
