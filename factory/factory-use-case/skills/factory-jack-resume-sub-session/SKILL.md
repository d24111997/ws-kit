---
name: factory-jack-resume-sub-session
description: >-
  Khôi phục đúng phiên đã lưu qua Session Gateway bằng `session_id` trong bản ghi phiên của Task.
  Dùng chủ yếu khi Jack resume subagent trong phiên triển khai. Không dùng khi cần phiên mới (dùng `factory-jack-open-sub-session` thay vào đó).
---

# Skill: `factory-jack-resume-sub-session`

## When to use

- Dùng khi cần khôi phục đúng phiên subagent/Task đã lưu trong bản ghi phiên (chủ yếu Jack resume subagent).
- Không dùng khi cần phiên mới (dùng `factory-jack-open-sub-session` thay vào đó).

## Input

- Mã Task của phiên cần khôi phục.
- `session_id` trong bản ghi phiên của Task.
- [Task](../../../factory-entity/task.md) — trường, trạng thái và quan hệ của Task.
- [Phiên](../../../factory-entity/session.md) — phiên giữ `task_id`; một Task có thể có nhiều phiên.
- [Session Gateway](../../ports/session-gateway.md) — định nghĩa cổng do use case sở hữu.

## Output

- Phiên đã khôi phục đúng `session_id` đã lưu.
- Lý do dừng khi chưa có `session_id` trong bản ghi phiên của Task.

## How it works

1. **Xác định việc khôi phục phiên.** Xác nhận việc cần làm là khôi phục đúng phiên đã lưu của Task, không phải mở phiên mới. Sang bước sau khi đã xác định việc khôi phục phiên.
2. **Khôi phục phiên đã lưu.** Lấy `session_id` từ bản ghi phiên của Task. Đưa đúng `session_id` đó qua Session Gateway (thao tác `resume_session`) để khôi phục đúng phiên. Sang bước sau khi đã khôi phục đúng phiên có `session_id` đã lưu.

## Don'ts

- Không tự thay bằng phiên khác, không tự đoán phiên từ title hay log.
- Không trộn `session_id` của Task này sang Task khác.
- Không mở phiên mới thay cho khôi phục khi phiên đã lưu còn dùng được.

## Rules

- Bên gọi giữ `session_id` trong bản ghi phiên của Task.
- `resume_session`: chỉ khôi phục đúng `session_id` được đưa.

## Stop and escalate

- Chưa có `session_id` trong bản ghi phiên của Task khi cần khôi phục phiên: dừng và báo người giao việc. Không tự đoán phiên.
- Thiếu file thì dừng và báo Master.

## Verification

- [ ] Đã lấy `session_id` từ bản ghi phiên của Task và khôi phục đúng phiên có `session_id` đó. Chưa lấy `session_id` từ bản ghi phiên hoặc chưa khôi phục đúng phiên đó thì chưa báo xong.
