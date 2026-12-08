---
feature: {feature-code}
priority: critical | high | medium | low
type: happy-path | negative | edge-case | error-recovery
actor: guest | user | admin | system
status: draft
matrix-ref: VM-ROW-{n}
tags:
  - {feature-code}
  - {group}
  - {type}
---

# `SCN-{FEAT}-{NNN}-{GROUP}`

> Mỗi file một scenario. Xóa hướng dẫn trong `[ ]` sau khi điền.

## Context

- **Môi trường:** Browser / API / Worker / System
- **Precondition:** `{điều kiện trước khi scenario bắt đầu}`

## Scenario

> `{một câu mô tả ngắn}`

**Given** `{trạng thái ban đầu}`
**When** `{một trigger duy nhất}`
**Then** `{kết quả quan sát được ngay}`
**And** `{kết quả tiếp theo, nếu có}`

Nhiều nhánh trong một file: mỗi nhánh là heading `#### Nhánh A — <tên>` đặt trước khối Given/When/Then của nhánh đó. Mỗi nhánh vẫn đủ Given/When/Then.

## Notes

- `{business rule, edge case, lý do scenario quan trọng}`

## Linked

- Matrix: `{đường dẫn tuyệt đối tới validation matrix}`
- Test cases: `{điền sau}`

## Naming

`SCN-{FEAT}-{NNN}-{GROUP}.md`

| Phần | Quy ước | Ví dụ |
|---|---|---|
| Feature | 5 ký tự uppercase | `SCAN` |
| Số | 3 chữ số, liên tục | `001` |
| Group | UPPER_SNAKE_CASE | `PAYMENT` |

## Trạng thái duyệt

> Duyệt theo bộ SCN, không theo từng file lẻ.

```yaml
status: awaiting-approval
approved_by: <người duyệt scenario>
approval_source: direct-session
session: <session thật>
assurance: self-attested
payload_digest: <sha256 của bộ SCN>
at: <ISO8601>
```

Bộ SCN: sort `path` tăng dần. Mỗi file bỏ 4 khoá frontmatter `approved_by`, `approved_at`, `approval_source`, `session`; bỏ đúng block `## Trạng thái duyệt`. Tính `sha256`; ghép `path:sha256`; hash chuỗi ghép. Không hash approval fields.
