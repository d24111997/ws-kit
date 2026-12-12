# Mẫu scenario

> Khuôn file của skill `factory-bard-write-scenario`.

```markdown
---
feature: {feature-code}
priority: critical | high | medium | low
type: happy-path | negative | edge-case | error-recovery
actor: guest | user | admin | system
status: draft
tags:
  - {feature-code}
  - {GROUP}
  - {type}
---

## Context

- **Môi trường:** Browser (Portal) / API / Worker / System
- **Precondition:** [điều kiện trước khi scenario bắt đầu]

## Scenario

> [một câu mô tả ngắn tình huống]

**Given** [trạng thái ban đầu]
**When** [một trigger duy nhất]
**Then** [kết quả quan sát được ngay]
**And** [kết quả tiếp theo, nếu có]

## Notes

- [business rule, edge case, lý do scenario quan trọng]

## Linked

- Test cases: [điền sau]
```

## Điền khuôn

- Xoá hướng dẫn trong `[...]` sau khi điền. Không để lại dấu `[...]`.
- Mỗi file một scenario. Nhiều nhánh trong cùng một hành vi: mỗi nhánh là heading `#### Nhánh A — <tên>` đặt trước khối Given/When/Then của nhánh đó; mỗi nhánh vẫn đủ Given/When/Then.
- `Given` là trạng thái, `When` là trigger, `Then` là kết quả actor quan sát được.