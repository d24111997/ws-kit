---
name: factory-ori-create-tasks
description: >-
  Dùng skill này khi Master đã duyệt danh sách Task và bảo tạo.
  Skill tạo cả danh sách Task trong kho Task cùng lúc.
---

# Skill: `factory-ori-create-tasks`

## When to use

Dùng khi Master đã duyệt danh sách Task đề xuất và bảo tạo.

## References

- [Cách làm việc chung](../../factory-references/factory-workflow.md) — bước chia Task.

## Input

- Danh sách Task đã duyệt: Task tổng, Task thảo luận và các Task con, kèm `assignee`, `approver`, `blocked_by`, chỗ làm việc, `input`, `output` dự kiến và `acceptance_criteria` của từng Task.
- Project đích trong kho Task.

## Output

- Các Task trong kho với mã thật do kho cấp.
- Báo cáo cho Master: mã của từng Task.

## How it works

1. Kiểm danh sách trước lần ghi đầu tiên:
   - Có đúng một Task tổng và một Task thảo luận. Task thảo luận là con của Task tổng.
   - Mỗi stage đúng một Task con của Task tổng.
   - `assignee` đúng một người. `approver` một người hoặc trống.
   - `blocked_by` chỉ tới Task trong danh sách, không trỏ chính nó, không tạo vòng.
   Thiếu mục nào thì dừng và hỏi Master. Không tự thêm Task, không tự đổi người giữ Task.
2. Ghi nội dung từng Task vào kho.
3. Tạo Task tổng trước, rồi Task thảo luận và các Task con theo thứ tự stage, gắn quan hệ cha–con đã khai. Mọi Task tạo ở trạng thái `todo`.
4. Gắn quan hệ chặn bằng mã thật của Task chặn ở phía bị chặn.
5. Chuyển Task tổng và Task thảo luận sang `doing`.
6. Tạo xong thì đọc lại vài Task để kiểm `assignee`, trạng thái, quan hệ cha–con và quan hệ chặn.
7. Báo mã các Task và dừng.
